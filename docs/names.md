# Nome comum, razão social e nome fantasia

Company, Customer e Supplier seguem a mesma regra: o nome nativo é o do dia a dia, e os nomes do CNPJ ficam em campos próprios.

| Nome                 | Campo                                                       | Exemplo                        |
| -------------------- | ----------------------------------------------------------- | ------------------------------ |
| Nome comum (apelido) | `company_name`, `customer_name` ou `supplier_name` (nativo) | `Padaria do Zé`                |
| Razão social         | `br_legal_name`                                             | `José da Silva Alimentos Ltda` |
| Nome fantasia        | `br_trade_name`                                             | `Padaria Pão Quente`           |

O app grava a razão social e o nome fantasia como digitados. Os dois são opcionais, podem repetir entre cadastros (matriz, filiais e franquias) e entram na busca global do Frappe.

## Razão social

- Com CNPJ preenchido e razão social vazia, o app avisa ao salvar e não bloqueia. O aviso não aparece em cadastros de outro país.
- Em pessoas físicas, preencha a razão social com o nome completo quando o nome nativo for um apelido. O app não avisa nesse caso.

## Nome fantasia

- Em Customer e Supplier, o campo não aparece quando o tipo é Individual.
- O campo nativo Alias não é usado porque exige um valor único por registro.

## Faturas, impressão e integrações

As faturas do ERPNext copiam o nome nativo, isto é, o nome comum. Modelos de impressão e integrações fiscais obtêm a razão social com `get_legal_name`, que devolve o nome nativo quando `br_legal_name` está vazio. Os modelos de impressão nativos não a usam.

Num modelo de impressão Jinja:

```jinja
{{ get_legal_name("Company", doc.company) }}
{{ get_legal_name("Customer", doc.customer) }}
```

Em Python:

```python
from erpnext_brazil.legal_name import get_legal_name

get_legal_name("Supplier", invoice.supplier)
```

O valor é o do cadastro no momento da leitura: mudar a razão social muda a reimpressão de faturas antigas. A função não verifica permissões; quem a chama verifica. Código em `erpnext_brazil/legal_name.py` e `erpnext_brazil/validators/legal_name.py`.
