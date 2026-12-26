# Inscrição Estadual

Company, Customer e Supplier podem registrar a Inscrição Estadual (`br_state_registration`) e o indicador de contribuinte do ICMS (`br_taxpayer_indicator`). A validação roda ao salvar, também pela API e pela importação de dados.

## Inscrição Estadual

- O campo é opcional. Vazio ou só com espaços, não é validado.
- A validação se aplica somente a registros brasileiros: Company e Supplier usam o país do cadastro; Customer usa o país do [endereço do Customer](tax-id.md#endereco-do-customer).
- A UF vem do endereço padrão da Company ou, sem endereço, do seu código IBGE do município; do [endereço do Customer](tax-id.md#endereco-do-customer) ou do endereço principal do Supplier, com o endereço padrão vinculado na falta dele. Na criação pela API, usa os campos de endereço enviados com o Supplier.
- Customer e Supplier sem endereço, ou com endereço sem UF, são salvos com um aviso, sem validar a inscrição. Ela é validada quando o cadastro é salvo com um endereço, o que o [diálogo de endereço](address.md#cadastrar-um-endereco) faz ao definir o principal. Uma Company com inscrição e sem UF é recusada: informe o código IBGE do município.
- Com uma UF que não é brasileira, o salvamento falha.
- Um valor válido é gravado formatado conforme a UF; um inválido impede o salvamento.
- A Inscrição Estadual não é tornada obrigatória pelo indicador de contribuinte.

## Indicador de contribuinte

O campo é opcional e aceita:

| Valor                 | Código nos documentos fiscais |
| --------------------- | ----------------------------- |
| `Contribuinte`        | `1`                           |
| `Contribuinte isento` | `2`                           |
| `Não contribuinte`    | `9`                           |

A API também aceita o código, gravado como o valor correspondente. Na importação de dados, use os valores da tabela ou, com uma planilha de códigos, relacione cada código ao seu valor no mapeamento que o Frappe pede antes de importar. Integrações obtêm o código por uma [função Python](integrations.md#codigo-do-indicador-de-contribuinte).

O indicador não exige nem proíbe o preenchimento da Inscrição Estadual. A Inscrição Estadual da Company pode vir da [consulta de CNPJ](lookups.md#buscar-os-dados-de-um-cnpj). O app não consulta cadastros estaduais nem emite documentos fiscais.

## Detalhes técnicos

A validação roda no evento `validate`. A conferência e o formato usam `ie.validar(uf, valor)` e `ie.formata(uf, valor)` da biblioteca `erpbrasil.base`, na faixa de versões de [compatibilidade](compatibility.md). Código em `brazil_compliance/validators/state_registration.py`.
