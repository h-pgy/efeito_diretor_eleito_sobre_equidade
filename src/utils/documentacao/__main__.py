"""CLI para consultar a documentação dos microdados.

Exemplos:
    python -m src.utils.documentacao docs saeb 2019
    python -m src.utils.documentacao abas censo_escolar 2019
    python -m src.utils.documentacao dicionario saeb 2019 TS_DIRETOR
    python -m src.utils.documentacao dicionario saeb 2019 TS_DIRETOR --var TX_RESP_Q001
    python -m src.utils.documentacao buscar censo_escolar 2019 "acesso ao cargo"
    python -m src.utils.documentacao pdf "<caminho.pdf>" --buscar "mascar"
    python -m src.utils.documentacao pdf "<caminho.pdf>" --paginas 3-5
"""

import argparse
import sys

import pandas as pd

from src.utils.documentacao import (
    abas_dicionario,
    buscar_pdf,
    buscar_variavel,
    ler_dicionario,
    ler_pdf,
    listar_documentos,
)


def _mostrar_variaveis(df: pd.DataFrame) -> None:
    """Um bloco por variável: legível no terminal, mesmo com textos longos."""
    if df.empty:
        print("(nenhuma variável)")
        return
    for _, r in df.iterrows():
        print(
            f"## {r.variavel}  [{r.tabela}]"
            + (f"  seção: {r.secao}" if r.secao else "")
        )
        print(f"   {r.descricao}")
        extras = [f"tipo={r.tipo}", f"tam={r.tamanho}"]
        if r.nome_dicionario != r.variavel:
            extras.append(f"no dicionário: {r.nome_dicionario}")
        if r.nota_rodape:
            extras.append(f"nota de rodapé {r.nota_rodape}")
        if r.no_arquivo is False:
            extras.append("AUSENTE NO CSV")
        if r.coleta_anos:
            extras.append(f"coletada em: {r.coleta_anos}")
        print("   " + ", ".join(extras))
        if r.categorias:
            for c in r.categorias.split(" | "):
                print(f"     - {c}")
        if r.notas:
            print(f"   notas: {r.notas}")
    rodape = df.attrs.get("rodape")
    if rodape:
        print("\n# Notas de rodapé da aba")
        for n in rodape:
            print(f"   {n}")


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(prog="python -m src.utils.documentacao")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("docs", help="lista os documentos (fora de DADOS/)")
    s.add_argument("fonte"), s.add_argument("ano", type=int)
    s.add_argument(
        "--categoria", help="filtra: dicionario, metodologia, questionario..."
    )

    s = sub.add_parser("abas", help="abas do dicionário principal")
    s.add_argument("fonte"), s.add_argument("ano", type=int)

    s = sub.add_parser("dicionario", help="dicionário de uma tabela")
    s.add_argument("fonte"), s.add_argument("ano", type=int), s.add_argument("tabela")
    s.add_argument("--var", nargs="+", help="só essas variáveis")
    s.add_argument("--resumo", action="store_true", help="só nome e descrição")

    s = sub.add_parser(
        "buscar", help="busca termo (regex) em nome/descrição/categorias"
    )
    s.add_argument("fonte"), s.add_argument("ano", type=int), s.add_argument("termo")
    s.add_argument("--tabela")

    s = sub.add_parser("pdf", help="texto de um PDF da documentação")
    s.add_argument("caminho")
    s.add_argument("--paginas", help="ex.: 3-5 ou 7")
    s.add_argument("--buscar", help="termo (regex) a procurar, com contexto")

    a = p.parse_args(argv)
    pd.set_option("display.width", 200)
    pd.set_option("display.max_colwidth", 120)
    pd.set_option("display.max_rows", None)

    if a.cmd == "docs":
        df = listar_documentos(a.fonte, a.ano)
        if a.categoria:
            df = df[df.categoria == a.categoria]
        for cat, g in df.groupby("categoria"):
            print(f"# {cat}")
            for c in g.caminho:
                print(f"   {c}")
    elif a.cmd == "abas":
        print("\n".join(abas_dicionario(a.fonte, a.ano)))
    elif a.cmd == "dicionario":
        df = ler_dicionario(a.fonte, a.ano, a.tabela)
        if a.var:
            df = df[df.variavel.isin(a.var) | df.nome_dicionario.isin(a.var)]
        if a.resumo:
            print(df[["variavel", "descricao"]].to_string(index=False))
        else:
            _mostrar_variaveis(df)
    elif a.cmd == "buscar":
        _mostrar_variaveis(buscar_variavel(a.fonte, a.ano, a.termo, a.tabela))
    elif a.cmd == "pdf":
        if a.buscar:
            for _, r in buscar_pdf(a.caminho, a.buscar).iterrows():
                print(f"--- p. {r.pagina}, linha {r.linha}\n{r.trecho}")
        else:
            ini, _, fim = (a.paginas or "").partition("-")
            print(
                ler_pdf(
                    a.caminho,
                    int(ini) if ini else None,
                    int(fim or ini) if ini else None,
                )
            )


if __name__ == "__main__":
    sys.exit(main())
