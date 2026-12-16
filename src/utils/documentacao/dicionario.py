"""Leitura dos dicionários de dados (planilhas) dos microdados do INEP.

Cada fonte/ano tem um layout diferente: o SAEB 2019 tem uma aba por tabela
com o cabeçalho "Variável | Tipo | Tamanho | Descrição | Código de
Preenchimento"; o Censo 2019 tem abas "Tabela de <X>" com "N | Nome da
Variável | Descrição | Tipo | Tam. | Categoria | Coleta por ano | Notas".
O parser procura o cabeçalho pelo nome das colunas, em vez de usar posições
fixas, e devolve um formato único (uma linha por variável).

Os nomes de variáveis no dicionário às vezes trazem a chamada de nota de
rodapé colada (ex.: `ID_ESCOLA2` = `ID_ESCOLA` + nota 2) ou grafia diferente
da do CSV (ex.: `TX_RESP_Q003a` x `TX_RESP_Q003A`). Quando o CSV da tabela é
encontrado em `DADOS/`, o nome é casado com o cabeçalho real.
"""

import math
import re
from pathlib import Path

import pandas as pd

from src.utils.documentacao._texto import normalizar
from src.utils.documentacao.documentos import listar_documentos
from src.utils.paths import Fonte, dados_path

COLUNAS = [
    "tabela",
    "secao",
    "variavel",
    "descricao",
    "tipo",
    "tamanho",
    "categorias",
    "coleta_anos",
    "notas",
    "nome_dicionario",
    "nota_rodape",
    "no_arquivo",
]


# ---------------------------------------------------------------- localização


def localizar_dicionarios(fonte: Fonte | str, ano: int) -> list[Path]:
    """Planilhas de dicionário da fonte/ano (prefere .xlsx a .ods de mesmo nome)."""
    docs = listar_documentos(fonte, ano)
    docs = docs[
        (docs.categoria == "dicionario") & docs.extensao.isin([".xlsx", ".xls", ".ods"])
    ]
    caminhos = [Path(c) for c in docs.caminho]
    xlsx = {c.with_suffix("").name for c in caminhos if c.suffix != ".ods"}
    caminhos = [
        c
        for c in caminhos
        if not (c.suffix == ".ods" and c.with_suffix("").name in xlsx)
    ]
    # Dicionário principal primeiro; tabelas auxiliares depois.
    return sorted(caminhos, key=lambda c: ("auxiliar" in normalizar(c.name), c.name))


def _arquivo_dicionario(
    fonte: Fonte | str, ano: int, arquivo: str | Path | None
) -> Path:
    if arquivo is not None:
        return Path(arquivo)
    dicionarios = localizar_dicionarios(fonte, ano)
    if not dicionarios:
        raise FileNotFoundError(f"Nenhum dicionário encontrado para {fonte} {ano}.")
    return dicionarios[0]


def abas_dicionario(
    fonte: Fonte | str, ano: int, arquivo: str | Path | None = None
) -> list[str]:
    """Nomes das abas do dicionário principal (ou de `arquivo`)."""
    return list(pd.ExcelFile(_arquivo_dicionario(fonte, ano, arquivo)).sheet_names)


def _resolver_aba(abas: list[str], tabela: str) -> str:
    """Acha a aba pelo nome, sem acento/caixa/espaços (ex.: 'gestor' -> 'Tabela de Gestor')."""

    def chave(s: str) -> str:
        return re.sub(r"[\s_]+", "", normalizar(s))

    alvo = chave(tabela)
    exatas = [a for a in abas if chave(a) == alvo]
    if exatas:
        return exatas[0]
    parciais = [a for a in abas if alvo in chave(a)]
    if len(parciais) == 1:
        return parciais[0]
    raise ValueError(f"Aba '{tabela}' não encontrada ou ambígua. Abas: {abas}")


# ---------------------------------------------------------------- CSV de dados


def _chave_tabela(nome: str) -> str:
    """'Tabela de Matrícula' -> 'MATRICULA'; 'TS_ ESCOLA' -> 'TS_ESCOLA'."""
    s = normalizar(nome)
    s = re.sub(r"^tabela\s*de\s*", "", s)
    return re.sub(r"\s+", "", s).upper()


def _cabecalho_csv(fonte: Fonte | str, ano: int, aba: str) -> list[str] | None:
    """Colunas do CSV em `DADOS/` correspondente à aba, se houver um."""
    try:
        pasta = dados_path(fonte, ano)
    except FileNotFoundError:
        return None
    chave = _chave_tabela(aba)
    arquivos = sorted(
        p for p in pasta.iterdir() if p.suffix.lower() in {".csv", ".txt"}
    )
    exatos = [p for p in arquivos if p.stem.upper() == chave]
    prefixos = [p for p in arquivos if p.stem.upper().startswith(chave)]
    candidatos = exatos or prefixos
    if not candidatos:
        return None
    with open(candidatos[0], encoding="latin-1") as f:
        primeira = f.readline().strip()
    sep = max("|;,", key=primeira.count)
    return [c.strip().strip('"') for c in primeira.split(sep)]


# ---------------------------------------------------------------- parser


def _celula(valor: object) -> str:
    if valor is None or (isinstance(valor, float) and math.isnan(valor)):
        return ""
    if isinstance(valor, float) and valor.is_integer():
        valor = int(valor)
    return str(valor).strip()


def _achar_cabecalho(bruto: pd.DataFrame) -> tuple[int, dict[str, int], list[int]]:
    """Linha do cabeçalho, mapa papel -> coluna e colunas de 'coleta por ano'."""
    for i in range(min(len(bruto), 40)):
        textos = [normalizar(v) for v in bruto.iloc[i]]
        if not any(t in {"variavel", "nome da variavel"} for t in textos):
            continue
        papeis: dict[str, int] = {}
        for j, t in enumerate(textos):
            if t in {"variavel", "nome da variavel"}:
                papeis.setdefault("variavel", j)
            elif t.startswith("descricao"):
                papeis.setdefault("descricao", j)
            elif t == "tipo":
                papeis.setdefault("tipo", j)
            elif t.startswith("tam"):
                papeis.setdefault("tamanho", j)
            elif t.startswith(("codigo de preenchimento", "categoria")):
                papeis.setdefault("categorias", j)
            elif t.startswith("coleta por ano"):
                papeis.setdefault("coleta", j)
            elif t.startswith("notas"):
                papeis.setdefault("notas", j)
        anos: list[int] = []
        if "coleta" in papeis and i + 1 < len(bruto):
            prox = bruto.iloc[i + 1]
            anos = [
                j
                for j in range(len(prox))
                if re.fullmatch(r"\d{2,4}", _celula(prox.iloc[j]))
            ]
        return i, papeis, anos
    raise ValueError("Cabeçalho do dicionário não encontrado (sem coluna 'Variável').")


def _parse_aba(bruto: pd.DataFrame, aba: str) -> tuple[pd.DataFrame, list[str]]:
    i_cab, papeis, cols_anos = _achar_cabecalho(bruto)
    c_var = papeis["variavel"]
    c_tipo = papeis.get("tipo")
    fixas = {
        c_var,
        c_tipo,
        papeis.get("descricao"),
        papeis.get("tamanho"),
        papeis.get("notas"),
    }
    fixas |= set(cols_anos)
    if "coleta" in papeis:
        fixas.add(papeis["coleta"])
    # Colunas de categoria: da coluna de categorias em diante, menos as fixas.
    ini_cat = papeis.get("categorias", max(c for c in fixas if c is not None) + 1)
    cols_cat = [j for j in range(ini_cat, bruto.shape[1]) if j not in fixas]
    rotulo_anos = (
        {j: _celula(bruto.iloc[i_cab + 1, j]) for j in cols_anos} if cols_anos else {}
    )

    registros: list[dict] = []
    pendentes_secao: list[str] = []  # linhas de uma célula só: seção ou rodapé
    secao = ""
    atual: dict | None = None

    def get(linha: pd.Series, papel: str) -> str:
        j = papeis.get(papel)
        return _celula(linha.iloc[j]) if j is not None else ""

    for i in range(i_cab + 1, len(bruto)):
        linha = bruto.iloc[i]
        cel = [_celula(v) for v in linha]
        preenchidas = [c for c in cel if c]
        if not preenchidas:
            continue
        if any(normalizar(c).startswith("descricao (texto") for c in preenchidas):
            continue  # sub-cabeçalho dos questionários (SAEB)
        if cols_anos and all(re.fullmatch(r"\d{2,4}", c) for c in preenchidas):
            continue  # linha com os anos da "coleta por ano" (Censo)

        nome = cel[c_var]
        tipo = cel[c_tipo] if c_tipo is not None else ""
        if nome and tipo:
            # Linhas de uma célula só entre variáveis são títulos de seção.
            if pendentes_secao:
                secao = pendentes_secao[-1]
                pendentes_secao = []
            atual = {
                "tabela": aba,
                "secao": secao,
                "variavel": nome,
                "descricao": get(linha, "descricao"),
                "tipo": tipo,
                "tamanho": get(linha, "tamanho"),
                "categorias": [],
                "coleta_anos": ",".join(
                    rotulo_anos[j] for j in cols_anos if normalizar(cel[j]) == "s"
                ),
                "notas": get(linha, "notas"),
            }
            registros.append(atual)
        elif len(preenchidas) == 1 and not any(cel[j] for j in cols_cat):
            pendentes_secao.append(preenchidas[0])
            continue
        elif atual is None:
            continue

        partes = [cel[j] for j in cols_cat if cel[j]]
        if partes:
            atual["categorias"].append(" ".join(partes).replace("\n", " | "))

    # O que sobrou depois da última variável são notas de rodapé.
    rodape = pendentes_secao
    for r in registros:
        r["categorias"] = " | ".join(r["categorias"])
    return pd.DataFrame(registros), rodape


def _chave_frouxa(nome: str) -> str:
    """Chave para casar grafias: sem caixa, sem "_", sem zeros à esquerda (Q51 ~ Q051)."""
    return re.sub(r"(?<!\d)0+(?=\d)", "", nome.upper().replace("_", ""))


def _casar_com_csv(df: pd.DataFrame, cabecalho: list[str] | None) -> pd.DataFrame:
    """Põe em `variavel` o nome como está no CSV e guarda o do dicionário.

    O dicionário diverge do CSV de três jeitos conhecidos: chamada de rodapé
    colada ao nome (`ID_ESCOLA2`), caixa (`Q003a` x `Q003A`) e grafia
    (`BLOCO_1` x `BLOCO1`, `Q51` x `Q051`). Variáveis sem par no CSV ficam
    com `no_arquivo=False` (em geral, descontinuadas ou não divulgadas).
    """
    df["nome_dicionario"] = df["variavel"]
    df["nota_rodape"] = ""
    if cabecalho is None:
        df["no_arquivo"] = pd.NA
        return df
    exatos = set(cabecalho)
    frouxos: dict[str, str] = {}
    for c in cabecalho:
        frouxos.setdefault(_chave_frouxa(c), c)

    def casar(nome: str) -> str | None:
        if nome in exatos:
            return nome
        return frouxos.get(_chave_frouxa(nome))

    nomes, notas, presentes = [], [], []
    for nome in df["nome_dicionario"]:
        achado, nota = casar(nome), ""
        m = re.fullmatch(r"(.+?)(\d)", nome)
        if achado is None and m and casar(m.group(1)):
            achado, nota = casar(m.group(1)), m.group(2)
        nomes.append(achado or nome)
        notas.append(nota)
        presentes.append(achado is not None)
    df["variavel"], df["nota_rodape"], df["no_arquivo"] = nomes, notas, presentes
    return df


def ler_dicionario(
    fonte: Fonte | str,
    ano: int,
    tabela: str,
    arquivo: str | Path | None = None,
) -> pd.DataFrame:
    """Dicionário de uma tabela, uma linha por variável.

    Args:
        fonte: `Fonte.SAEB`, `Fonte.CENSO` ou o valor ("saeb", "censo_escolar").
        ano: ano dos microdados.
        tabela: nome da aba, sem precisar de acento/caixa exatos
            (ex.: "TS_DIRETOR", "gestor", "Tabela de Escola").
        arquivo: planilha a usar; por padrão, o dicionário principal da fonte/ano.

    Colunas: `tabela`, `secao`, `variavel`, `descricao`, `tipo`, `tamanho`,
    `categorias` (opções separadas por " | "), `coleta_anos` (Censo: anos em
    que a variável foi coletada), `notas` (Censo: diferenças entre anos),
    `nota_rodape` (número da nota colada ao nome, se havia), `no_arquivo`
    (a variável existe no CSV de dados? NA se o CSV não foi encontrado).
    As notas de rodapé da aba ficam em `df.attrs["rodape"]`.
    """
    caminho = _arquivo_dicionario(fonte, ano, arquivo)
    aba = _resolver_aba(abas_dicionario(fonte, ano, caminho), tabela)
    bruto = pd.read_excel(caminho, sheet_name=aba, header=None, dtype=object)
    df, rodape = _parse_aba(bruto, aba)
    df = _casar_com_csv(df, _cabecalho_csv(fonte, ano, aba))
    df = df.reindex(columns=COLUNAS)
    df.attrs["rodape"] = rodape
    df.attrs["arquivo"] = str(caminho)
    return df


def buscar_variavel(
    fonte: Fonte | str,
    ano: int,
    termo: str,
    tabela: str | None = None,
    arquivo: str | Path | None = None,
) -> pd.DataFrame:
    """Variáveis cujo nome, descrição ou categorias contêm `termo`.

    A busca ignora acento e caixa e aceita regex (ex.: "elei|indica").
    Sem `tabela`, procura em todas as abas que têm cabeçalho de dicionário.
    """
    caminho = _arquivo_dicionario(fonte, ano, arquivo)
    abas = [tabela] if tabela else abas_dicionario(fonte, ano, caminho)
    padrao = re.compile(normalizar(termo))
    achados = []
    for aba in abas:
        try:
            df = ler_dicionario(fonte, ano, aba, caminho)
        except ValueError:
            continue  # aba de índice ou sem cabeçalho de variáveis
        texto = (
            df.variavel
            + " "
            + df.nome_dicionario
            + " "
            + df.descricao
            + " "
            + df.categorias
        ).map(normalizar)
        achados.append(df[texto.str.contains(padrao)])
    if not achados:
        return pd.DataFrame(columns=COLUNAS)
    return pd.concat(achados, ignore_index=True)
