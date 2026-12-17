"""Nome único das chaves que aparecem com nomes diferentes em cada fonte.

O SAEB chama a escola de `ID_ESCOLA` e o município de `ID_MUNICIPIO`; o
Censo chama de `CO_ENTIDADE` e `CO_MUNICIPIO`. É o mesmo código (INEP de 8
dígitos, IBGE de 7). O `BaseTratamento` aplica este mapa antes do snake_case,
então da saída do tratamento em diante a escola é sempre `id_escola` e o
município, `id_municipio`, em qualquer fonte e ano.

Antes do tratamento (loaders e filtros), valem os nomes dos microdados.
"""

CHAVES_PADRAO: dict[str, str] = {
    "CO_ENTIDADE": "ID_ESCOLA",
    "CO_MUNICIPIO": "ID_MUNICIPIO",
}
