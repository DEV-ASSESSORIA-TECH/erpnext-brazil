# CPF e CNPJ

Validação e formatação do campo nativo `tax_id` em Company, Customer e Supplier.

## Quando valida

| DocType  | Condição                                                                                                 |
| -------- | -------------------------------------------------------------------------------------------------------- |
| Company  | `country` é Brazil                                                                                       |
| Supplier | `country` é Brazil                                                                                       |
| Customer | o `country` do [endereço do Customer](#endereco-do-customer) é Brazil. Sem endereço, não valida e avisa. |

Um `tax_id` vazio nunca é validado. A validação roda ao salvar o Company, Customer ou Supplier: mudar o país do endereço não revalida o Customer.

## Endereço do Customer

O Customer não tem país próprio. O país, e a UF usada na [Inscrição Estadual](state-registration.md), vêm do primeiro endereço encontrado nesta ordem:

1. **Endereço Principal do Cliente** (`customer_primary_address`).
1. Os campos de endereço enviados com o cadastro, pela API.
1. Um endereço ativo vinculado ao Customer: o marcado como principal; sem ele, um no Brasil; sem ele, o mais antigo.
1. O país escolhido no [diálogo de criação](customers-suppliers.md), que não é gravado e não informa a UF.

Sem nenhum deles, o Customer é salvo sem validação. Se tiver **CPF/CNPJ** ou Inscrição Estadual, aparece o aviso "Cadastre um endereço para validar o CPF ou CNPJ e a Inscrição Estadual deste cliente". Na criação pela tela, o aviso só aparece se o diálogo do endereço for fechado sem salvar.

## Regras

- CPF: 11 dígitos, com dígitos verificadores corretos. Sequências repetidas (`111.111.111-11`) são inválidas.
- CNPJ: 12 caracteres em `0-9A-Z` e 2 dígitos verificadores numéricos. Aceita o CNPJ numérico e o alfanumérico. Letras minúsculas são convertidas para maiúsculas.
- Valor inválido: erro "{valor} não é um CPF ou CNPJ válido".
- Valor válido: gravado formatado, `000.000.000-00` ou `00.000.000/0000-00`.

| Digitado         | Gravado              |
| ---------------- | -------------------- |
| `52998224725`    | `529.982.247-25`     |
| `11222333000181` | `11.222.333/0001-81` |
| `12abc34501de35` | `12.ABC.345/01DE-35` |

## Detalhes técnicos

- A validação roda no evento `validate`.
- Os dígitos verificadores usam o módulo 11. No CNPJ, cada caractere vale seu código ASCII menos 48: algarismos valem 0 a 9, letras valem 17 a 42.
- Código em `brazil_compliance/validators/tax_id.py` e, para o endereço do Customer, `brazil_compliance/validators/customer.py`.
