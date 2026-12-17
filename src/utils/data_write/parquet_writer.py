"""Grava blocos de DataFrame num único Parquet, com schema consistente."""

import shutil
from collections.abc import Iterable
from pathlib import Path

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq


def _unificar_tipos(tipos: list[pa.DataType]) -> pa.DataType:
    """Tipo comum de uma coluna entre os blocos.

    Blocos só com nulos não contam. Inteiro e float viram float. Tipos que não
    se conciliam (ex.: número num bloco, texto em outro) viram texto. Coluna
    toda nula vira float, como o pandas faria.
    """
    reais = list(dict.fromkeys(t for t in tipos if t != pa.null()))
    if not reais:
        return pa.float64()
    if len(reais) == 1:
        return reais[0]
    try:
        schemas = [pa.schema([("x", t)]) for t in reais]
        return pa.unify_schemas(schemas, promote_options="permissive").field("x").type
    except (pa.ArrowTypeError, pa.ArrowInvalid):
        return pa.large_string()


def escrever_parquet_em_blocos(blocos: Iterable[pd.DataFrame], destino: str | Path) -> None:
    """Grava `blocos` em `destino` sem precisar da tabela inteira na memória.

    Lido em blocos, o pandas infere o tipo de cada bloco separadamente (ex.:
    uma coluna inteira vira float no bloco em que aparece NA). Por isso cada
    bloco é gravado primeiro numa parte temporária; no fim, os tipos são
    unificados entre as partes e tudo é regravado em `destino` com um schema só.
    """
    destino = Path(destino)
    pasta_partes = destino.with_name(destino.name + ".partes")
    shutil.rmtree(pasta_partes, ignore_errors=True)
    pasta_partes.mkdir(parents=True)
    try:
        partes: list[Path] = []
        tipos: dict[str, list[pa.DataType]] = {}
        for i, bloco in enumerate(blocos):
            tabela = pa.Table.from_pandas(bloco, preserve_index=False)
            parte = pasta_partes / f"{i:06d}.parquet"
            pq.write_table(tabela, parte)
            partes.append(parte)
            for campo, coluna in zip(tabela.schema, tabela.columns, strict=True):
                tipo = pa.null() if coluna.null_count == len(coluna) else campo.type
                tipos.setdefault(campo.name, []).append(tipo)
        if not partes:
            raise ValueError(f"Nenhum bloco para gravar em {destino}")

        schema = pa.schema([(nome, _unificar_tipos(ts)) for nome, ts in tipos.items()])
        with pq.ParquetWriter(destino, schema) as escritor:
            for parte in partes:
                escritor.write_table(pq.read_table(parte).cast(schema))
    finally:
        shutil.rmtree(pasta_partes, ignore_errors=True)
