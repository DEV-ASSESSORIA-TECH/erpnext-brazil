# Inscrição Estadual

Company, Customer e Supplier podem registrar a Inscrição Estadual (`br_state_registration`) e o indicador de contribuinte do ICMS (`br_taxpayer_indicator`). A validação roda no evento `validate`, inclusive ao salvar pela API e pela importação. Código em `erpnext_brazil/validators/state_registration.py`.

## Inscrição Estadual

- O campo é opcional. Vazio ou composto apenas por espaços não chama a biblioteca de validação.
- A validação se aplica somente a registros brasileiros: Company e Supplier usam o país do cadastro; Customer usa o país do [endereço do Customer](tax-id.md#endereco-do-customer).
- A UF vem do endereço padrão da Company ou, sem endereço, do seu código IBGE do município; do [endereço do Customer](tax-id.md#endereco-do-customer) ou do endereço principal do Supplier, com o endereço padrão vinculado na falta dele. Na criação pela API, usa os campos de endereço enviados com o Supplier.
- Customer e Supplier sem endereço, ou com endereço sem UF, são salvos com um aviso, sem validar a inscrição. Ela é validada quando o cadastro é salvo com um endereço, o que o [diálogo de endereço](address.md#cadastrar-um-endereco) faz ao definir o principal. A Company sem UF é recusada: informe o código IBGE do município.
- Uma Inscrição Estadual preenchida exige uma UF brasileira reconhecida. Sem UF ou com UF desconhecida, o salvamento falha antes de chamar a biblioteca.
- A validação e a formatação usam `ie.validar(uf, valor)` e `ie.formata(uf, valor)` de `erpbrasil.base>=2.5.1,<2.6.0`. Um valor válido é gravado formatado conforme a UF.
- A Inscrição Estadual não é tornada obrigatória pelo indicador de contribuinte.

## Indicador de contribuinte

O campo é opcional e aceita:

| Valor                 | Código nos documentos fiscais |
| --------------------- | ----------------------------- |
| `Contribuinte`        | `1`                           |
| `Contribuinte isento` | `2`                           |
| `Não contribuinte`    | `9`                           |

A API também aceita o código, gravado como o valor correspondente. Na importação de dados, use os valores da tabela ou, com uma planilha de códigos, relacione cada código ao seu valor no mapeamento que o Frappe pede antes de importar. Integrações obtêm o código com `get_taxpayer_indicator_code`:

```python
from erpnext_brazil.validators.state_registration import get_taxpayer_indicator_code

get_taxpayer_indicator_code(customer.br_taxpayer_indicator)  # "9"
```

O indicador não exige nem proíbe o preenchimento da Inscrição Estadual. A Inscrição Estadual da Company pode vir da [consulta de CNPJ](lookups.md#buscar-os-dados-de-um-cnpj). O app não consulta cadastros estaduais nem emite documentos fiscais.
