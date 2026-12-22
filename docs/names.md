# Razão social e nome fantasia

Onde cada nome fica em Company, Customer e Supplier. O app grava os nomes como digitados: não os valida nem os torna obrigatórios.

| DocType  | Razão social             | Nome fantasia   |
| -------- | ------------------------ | --------------- |
| Company  | `br_legal_name`          | `br_trade_name` |
| Customer | `customer_name` (nativo) | `br_trade_name` |
| Supplier | `supplier_name` (nativo) | `br_trade_name` |

## Razão social

- Em Customer e Supplier, preencha o nome nativo com a razão social, como consta no CNPJ. É ele que as faturas copiam. Em pessoas físicas, use o nome completo.
- Na Company, `company_name` identifica o registro e não aceita repetição. Matriz e filiais têm a mesma razão social, por isso ela fica em `br_legal_name`. Integrações leem `br_legal_name` e, com o campo vazio, usam `company_name`.

## Nome fantasia

- O campo é opcional e aceita repetição: matriz, filiais e franquias podem ter o mesmo nome fantasia.
- O campo nativo Alias de Customer e Supplier não é usado para o nome fantasia porque exige um valor único por registro.
- Em Customer e Supplier, o campo não aparece quando o tipo é Individual.
- Os nomes entram na busca global do Frappe.
