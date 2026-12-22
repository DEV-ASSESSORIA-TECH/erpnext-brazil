# Inscrição Estadual

Company, Customer e Supplier podem registrar a Inscrição Estadual (`br_state_registration`) e o indicador de contribuinte do ICMS (`br_taxpayer_indicator`). A validação roda no evento `validate`, inclusive ao salvar pela API e pela importação. Código em `erpnext_brazil/validators/state_registration.py`.

## Inscrição Estadual

- O campo é opcional. Vazio ou composto apenas por espaços não chama a biblioteca de validação.
- A validação se aplica somente a registros brasileiros: Company e Supplier usam o país do cadastro; Customer usa o país do [endereço do Customer](tax-id.md#endereco-do-customer).
- A UF vem do endereço padrão da Company, do [endereço do Customer](tax-id.md#endereco-do-customer) ou do endereço principal do Supplier, com o endereço padrão vinculado na falta dele. No cadastro rápido do Supplier, usa os campos de endereço do formulário.
- Uma Inscrição Estadual preenchida exige uma UF brasileira reconhecida. Sem UF ou com UF desconhecida, o salvamento falha antes de chamar a biblioteca.
- A validação e a formatação usam `ie.validar(uf, valor)` e `ie.formata(uf, valor)` de `erpbrasil.base>=2.5.1,<2.6.0`. Um valor válido é gravado formatado conforme a UF.
- A Inscrição Estadual não é tornada obrigatória pelo indicador de contribuinte.

## Indicador de contribuinte

O campo é opcional e aceita:

| Código | Significado          |
| ------ | -------------------- |
| `1`    | Contribuinte do ICMS |
| `2`    | Contribuinte isento  |
| `9`    | Não contribuinte     |

O código não exige nem proíbe o preenchimento da Inscrição Estadual. O app não consulta cadastros estaduais nem emite documentos fiscais.
