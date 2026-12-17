"""Conversão de um nome de coluna para snake_case minúsculo."""

import re
import unicodedata

# Fronteira de camelCase: minúscula ou dígito seguida de maiúscula ("proficienciaMT").
_CAMEL = re.compile(r"(?<=[a-z0-9])(?=[A-Z][a-z])|(?<=[a-z])(?=[A-Z])")
# Sigla seguida de palavra: "HTMLParser" -> "HTML_Parser".
_SIGLA = re.compile(r"(?<=[A-Z])(?=[A-Z][a-z])")
_NAO_ALFANUMERICO = re.compile(r"[^0-9a-zA-Z]+")


def snake_case(nome: str) -> str:
    """Devolve `nome` em snake_case minúsculo, sem acento.

    Pensado para os microdados do INEP, que já vêm em MAIÚSCULO_COM_UNDERLINE:
    nesse caso só baixa a caixa. Também trata camelCase, espaços, hífens e
    acentos, para colunas criadas à mão.

    Sufixos de item colados ao número ficam juntos: `TX_RESP_Q009A` vira
    `tx_resp_q009a`, não `tx_resp_q009_a`.

    Exemplos:
        snake_case("ID_ESCOLA")          # "id_escola"
        snake_case("TX_RESP_Q009A")      # "tx_resp_q009a"
        snake_case("proficienciaMT")     # "proficiencia_mt"
        snake_case("Forma de acesso")    # "forma_de_acesso"
        snake_case("Educação-Básica")    # "educacao_basica"
    """
    sem_acento = unicodedata.normalize("NFKD", str(nome)).encode("ascii", "ignore").decode("ascii")
    separado = _SIGLA.sub("_", _CAMEL.sub("_", sem_acento))
    return _NAO_ALFANUMERICO.sub("_", separado).strip("_").lower()
