# CPF e CNPJ

Validação e formatação do campo nativo `tax_id` em Company, Customer e Supplier, no evento `validate`. Código em `erpnext_brazil/validators/tax_id.py`.

## Quando valida

| DocType | Condição |
|---|---|
| Company | `country` é Brazil |
| Supplier | `country` é Brazil |
| Customer | o `tax_id` tem o formato de CPF (11 dígitos) ou CNPJ (12 caracteres alfanuméricos e 2 dígitos), ignorando `.`, `/`, `-` e espaços. Customer não tem campo de país. |

Um `tax_id` vazio nunca é validado.

## Regras

- CPF: 11 dígitos, dígitos verificadores pelo módulo 11. Sequências repetidas (`111.111.111-11`) são inválidas.
- CNPJ: 12 caracteres em `0-9A-Z` e 2 dígitos verificadores numéricos, pelo módulo 11. Cada caractere vale seu código ASCII menos 48: algarismos valem 0 a 9, letras valem 17 a 42. Aceita o CNPJ numérico e o alfanumérico. Letras minúsculas são convertidas para maiúsculas.
- Valor inválido: erro "{valor} não é um CPF ou CNPJ válido".
- Valor válido: gravado formatado, `000.000.000-00` ou `00.000.000/0000-00`.

| Digitado | Gravado |
|---|---|
| `52998224725` | `529.982.247-25` |
| `11222333000181` | `11.222.333/0001-81` |
| `12abc34501de35` | `12.ABC.345/01DE-35` |
