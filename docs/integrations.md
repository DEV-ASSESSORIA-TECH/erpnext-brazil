# Integrações

Como modelos de impressão, integrações fiscais e outros apps leem os dados do app, e como outro app entra no menu **BR**.

| Dado                                                                        | Forma de leitura                                                           |
| --------------------------------------------------------------------------- | -------------------------------------------------------------------------- |
| Campos do app nos cadastros e na fatura                                     | API REST do Frappe, pelos nomes em [campos customizados](custom-fields.md) |
| [Razão social](#razao-social)                                               | Python e modelo de impressão                                               |
| [Situação no Simples Nacional](#situacao-no-simples-nacional)               | Python                                                                     |
| [Código do indicador de contribuinte](#codigo-do-indicador-de-contribuinte) | Python                                                                     |
| [Alíquota de ISS](#aliquota-de-iss)                                         | Python                                                                     |
| [Alíquotas do Simples Nacional](#aliquotas-do-simples-nacional)             | Python                                                                     |
| [Dados do cartão CNPJ](#dados-do-cartao-cnpj)                               | API REST do Frappe                                                         |
| [Consultas de CEP e CNPJ](#consultas-de-cep-e-cnpj)                         | API REST do app                                                            |
| [Itens no menu BR](#itens-no-menu-br)                                       | Hook do Frappe                                                             |

<div class="admonition warning" markdown>
<p class="admonition-title">Permissões</p>

As funções Python não verificam permissões: quem as chama verifica. As chamadas REST usam as permissões do usuário da API.

</div>

As validações também rodam ao gravar pela API e pela importação de dados: o valor gravado pode voltar formatado, como em [CPF e CNPJ](tax-id.md#regras) e [endereços](address-rules.md#quando-valida).

## Razão social

`get_legal_name` devolve a razão social ou, quando `br_legal_name` está vazio, o nome nativo. O valor é o do cadastro no momento da leitura: mudar a razão social muda a reimpressão de faturas antigas.

Num modelo de impressão Jinja:

```jinja
{{ get_legal_name("Company", doc.company) }}
{{ get_legal_name("Customer", doc.customer) }}
```

Em Python:

```python
from brazil_compliance.legal_name import get_legal_name

get_legal_name("Supplier", invoice.supplier)
```

`get_amount_in_words(valor, "BRL")` também está disponível no Jinja e devolve o valor em reais por extenso, quando a impressão é em português.

## Situação no Simples Nacional

Informa a opção e se os tributos federais e o ISS são pagos no DAS, conforme a [tabela por CRT](tax-regime.md#situacao-no-simples-nacional). Retorna `None` quando a Company não tem CRT.

```python
from brazil_compliance.simples_nacional import get_simples_nacional_situation

situation = get_simples_nacional_situation("Minha Empresa")
# SimplesNacionalSituation(option='ME/EPP', federal_taxes_in_simples=True, iss_in_simples=True)
```

## Código do indicador de contribuinte

Converte o valor gravado no [código dos documentos fiscais](state-registration.md#indicador-de-contribuinte).

```python
from brazil_compliance.validators.state_registration import get_taxpayer_indicator_code

get_taxpayer_indicator_code(customer.br_taxpayer_indicator)  # "9"
```

## Alíquota de ISS

Devolve a [alíquota que vale](iss-rates.md#qual-aliquota-vale) na data, ou `None` quando não há. O município é o código IBGE; o serviço, o código nacional sem pontos.

```python
from brazil_compliance.iss_rates import get_iss_rate

get_iss_rate("3550308", "010101", "2026-12-23")
```

## Alíquotas do Simples Nacional

`get_calculation` devolve a RBT12 e o Fator R do mês da data, ou `None` antes do início de atividade. `get_rate` devolve as alíquotas efetivas de um anexo, em porcentagem.

```python
from brazil_compliance.simples_months import get_calculation

calculation = get_calculation("Minha Empresa", "2027-03-10")
calculation.rbt12  # {'domestic': 600000.0, 'export': 0.0}
annex = calculation.resolve_annex(item.br_simples_annex)  # "III", "IV", "V" ou None
rate = calculation.get_rate(annex)
rate.rate, rate.iss  # (10.56, 3.432)
rate.taxes  # a parte de cada tributo
```

Confira antes `calculation.missing_revenue` e `calculation.missing_payroll`, os meses sem receita ou folha informada: com eles, o Fator R é `None`, e sem a receita a RBT12 está incompleta.

Para um anexo, uma RBT12 e uma data quaisquer, use `get_effective_rate("III", 600000, "2027-03-10")`, de `brazil_compliance.simples_tables`.

## Dados do cartão CNPJ

Os campos fazem parte do Customer na API REST do Frappe:

```text
GET /api/resource/Customer?fields=["name","tax_id","br_establishment_type","br_head_office","br_opening_date","br_registration_status","br_registration_status_date","br_lookup_date"]
```

Para listar as filiais de uma matriz, acrescente `filters=[["br_head_office","=","<nome da matriz>"]]`. Um campo sem valor vem como `null` ou vazio.

**Data da Consulta** (`br_lookup_date`) é a da última consulta aplicada ao cadastro. Ela só é a data da situação quando a linha **Situação Cadastral** foi aplicada nessa consulta e não foi alterada depois à mão.

## Consultas de CEP e CNPJ

As duas chamadas devolvem o que os [provedores](lookups.md#provedores) informam e seguem os mesmos limites de uso dos botões.

`POST /api/method/brazil_compliance.lookups.cep.lookup_cep` com `cep` devolve `values` (os campos encontrados), `source` e `date`, sem gravar nada. Exige permissão de criar ou alterar Address.

`POST /api/method/brazil_compliance.lookups.cnpj.lookup_cnpj` com `cnpj` e `doctype` (`Company`, `Customer` ou `Supplier`) devolve também `status`, `active`, `simples` e `mei` (`null` quando não informados) e `address`, com os campos de um Address. Exige permissão de criar ou alterar o DocType.

## Itens no menu BR

Um app instalado no mesmo site coloca as suas telas no menu **BR** pelo `hooks.py`:

```python
brazil_menu_items = [
    {
        "label": "My Section",
        "icon": "file-text",
        "items": [
            {"label": "My DocType", "link_to": "My DocType", "icon": "receipt-text"},
            {"label": "My Report", "link_type": "Report", "link_to": "My Report"},
        ],
    }
]
```

- Cada seção tem `label`, `icon` e `items`. Seções com o mesmo `label`, de um ou mais apps, viram uma só. Elas ficam antes das seções deste app, na ordem de instalação.
- Cada item aceita os campos de `Sidebar Item`, do Frappe. Sem `link_type`, ele abre um DocType. O ícone é um nome do [Lucide](https://lucide.dev/icons/).
- Só aparece o que o usuário tem permissão de abrir. Os textos são traduzidos pelo app que os declara.
- O menu é atualizado quando um app é instalado ou desinstalado e no `bench migrate`. Rode o `bench migrate` depois de mudar o hook.

Se todas as telas de um módulo ficam no menu BR, declare também `code_only_modules = {"My Module": ["Brazil"]}`: sem isso, o Frappe cria um menu separado para o módulo.
