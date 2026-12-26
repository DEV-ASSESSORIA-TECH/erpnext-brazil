# Nome comum, razão social e nome fantasia

Company, Customer e Supplier seguem a mesma regra: o nome nativo é o do dia a dia, e os nomes do CNPJ ficam em campos próprios.

| Nome                 | Campo                                                       | Exemplo                        |
| -------------------- | ----------------------------------------------------------- | ------------------------------ |
| Nome comum (apelido) | `company_name`, `customer_name` ou `supplier_name` (nativo) | `Padaria do Zé`                |
| Razão social         | `br_legal_name`                                             | `José da Silva Alimentos Ltda` |
| Nome fantasia        | `br_trade_name`                                             | `Padaria Pão Quente`           |

O app grava a razão social e o nome fantasia como digitados. Os dois são opcionais, podem repetir entre cadastros (matriz, filiais e franquias) e entram na busca global do Frappe.

## Nome comum

Ao buscar o CNPJ num cadastro novo, o app sugere o nome fantasia. Sem ele, ou quando ele só descreve a unidade, como `DIRECAO GERAL` ou `MATRIZ`, sugere a razão social. O nome pode ser trocado antes de salvar.

## Razão social

- Com CNPJ preenchido e razão social vazia, o app avisa ao salvar e não bloqueia. O aviso não aparece em cadastros de outro país.
- Em pessoas físicas, preencha a razão social com o nome completo quando o nome nativo for um apelido. O app não avisa nesse caso.

## Nome fantasia

- Em Customer e Supplier, o campo não aparece quando o tipo é Pessoa Física.
- O campo nativo Alias não é usado porque exige um valor único por registro.

## Faturas, impressão e integrações

A [impressão da fatura de venda](invoice-print.md) do app usa a razão social. As faturas do ERPNext e os modelos de impressão nativos usam o nome nativo, isto é, o nome comum. Para mostrar a razão social num modelo de impressão ou numa integração fiscal, use `get_legal_name`; veja os exemplos em [integrações](integrations.md#razao-social).

## Detalhes técnicos

Código em `brazil_compliance/legal_name.py` e `brazil_compliance/validators/legal_name.py`.
