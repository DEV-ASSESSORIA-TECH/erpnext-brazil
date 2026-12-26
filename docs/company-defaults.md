# Padrões da empresa nova

O que o app escolhe para uma empresa brasileira, e por quê. O passo a passo está em [empresa](company.md).

O app só preenche o que ficou vazio. A exceção são as contas padrão, que o ERPNext escolheria sem critério entre as do mesmo tipo. As regras valem também para a API e a importação.

Uma empresa criada com base em outra, ou com empresa controladora, copia o plano dela. Com um plano diferente do brasileiro, valem as contas escolhidas pelo ERPNext.

## Contas padrão

| Campo                       | Conta                                                |
| --------------------------- | ---------------------------------------------------- |
| Contas a receber            | `Clientes`                                           |
| Contas a pagar              | `Fornecedores`                                       |
| Conta bancária              | `Bancos`                                             |
| Conta caixa                 | `Caixa`, que passa ao tipo Cash                      |
| Conta de receita            | `Receita da Prestação de Serviços – Mercado Interno` |
| Conta de despesa            | `Custos dos Produtos Vendidos em Geral`              |
| Conta de despesa de serviço | `Custo dos Serviços Prestados em Geral`              |
| Conta de arredondamento     | `Arredondamentos`, criada pelo app                   |
| Conta de ISS sobre Serviços | `(-) ISS 1`, que passa ao tipo Tax                   |
| Conta de ISS a Recolher     | `ISS a Recolher`, criada pelo app                    |

As contas de baixa e de variação cambial ficam vazias: o ERPNext exige uma conta de despesa para a baixa, e as despesas operacionais do plano brasileiro ficam no grupo de resultado. Defina-as quando precisar.

### Empresas já cadastradas

O app não altera as contas das empresas existentes. Na aba **Contas**, confira as contas padrão: o ERPNext pode ter escolhido `Contas Bancárias – Doações`, `Clientes 1`, `Fornecedores 1` (longo prazo) e `Receita de Locação de Bens Móveis e Imóveis`. Troque-as pelas da tabela. `Arredondamentos`, `ISS a Recolher` e `ISS Retido de Terceiros a Recolher` precisam ser criadas no plano de contas. Confira também o [modelo de impostos padrão](iss-taxes.md#empresas-ja-cadastradas).

## Arredondamento

O ERPNext arredonda o total das faturas, dos pedidos e dos orçamentos para um múltiplo do menor valor da moeda, e para reais inteiros quando esse valor está vazio: uma fatura de R$ 965,70 seria cobrada por R$ 966,00.

Na instalação ou na atualização, o app preenche uma vez **Menor valor de fração monetária** (`smallest_currency_fraction_value`) da moeda `BRL` com 0,01, e os totais em reais mantêm os centavos. Um valor já escolhido no site é mantido, e as outras moedas não mudam. Documentos já enviados ficam como estão.

## Feriados nacionais

A primeira empresa brasileira cria a lista `Feriados Nacionais do Brasil`, com o ano atual e os quatro seguintes; as próximas usam a mesma lista enquanto ela estiver em vigor. Uma lista escolhida na criação é mantida.

A lista tem os feriados nacionais por lei e a Sexta-feira Santa. Carnaval e Corpus Christi, que são pontos facultativos, feriados estaduais e municipais e folgas semanais não são incluídos: acrescente-os à lista. Os feriados vêm da biblioteca [holidays](https://github.com/vacanza/holidays), dependência do ERPNext.

## Detalhes técnicos

Código em `brazil_compliance/company_setup.py` e, para o arredondamento, `brazil_compliance/site_defaults.py`.
