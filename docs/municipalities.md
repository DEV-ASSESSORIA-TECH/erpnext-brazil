# Municípios IBGE

O DocType `BR Municipality` mantém o catálogo oficial usado pelas validações de endereço e Company. O app inclui um snapshot de 5.571 municípios, com código IBGE, nome oficial e UF.

- Nos campos e nas listas, o município aparece com a UF: `Bonito/MS` e `Bonito/PA`.
- A busca aceita nome, com ou sem acentos, `nome/UF` e código. O nome exato vem primeiro, depois os que começam com o texto digitado.
- A tabela é só leitura para todos os papéis, como as outras tabelas oficiais.

## Origem do snapshot

| Metadado           | Valor                                                                                        |
| ------------------ | -------------------------------------------------------------------------------------------- |
| Fonte              | [API de Localidades do IBGE](https://servicodados.ibge.gov.br/api/v1/localidades/municipios) |
| Versão do snapshot | `2026-12-21`                                                                                 |
| Data de referência | `2026-12-21`                                                                                 |
| Arquivo            | `erpnext_brazil/data/ibge_municipalities.json`                                               |

A API não publica um identificador formal de versão. `snapshot_version` identifica a versão dos dados mantida pelo app; a data de referência registra quando o snapshot foi obtido. O app não consulta a API em runtime.

## Carga e atualização

O hook de instalação e migração sincroniza `BR Municipality` com o arquivo empacotado. A carga pode ser repetida: insere códigos ausentes, atualiza os dados divergentes e remove registros que não fazem parte do snapshot. Uma execução sem diferenças não grava alterações.

Para atualizar os dados:

1. Obtenha uma nova referência pela API oficial e atualize o snapshot, mantendo os códigos como texto de 7 dígitos.
1. Atualize `snapshot_version`, `reference_date` e a contagem esperada nos testes.
1. Execute `bench --site <site> migrate` em cada site.

A migração aplica a nova versão do arquivo em todos os sites. O snapshot e a data de referência permanecem no controle de versão do repositório.
