# Empresa

Com **Country** `Brazil`, a Company tem um formulário mais curto na criação, e o app preenche o que tem um padrão brasileiro. Empresas de outros países mantêm o comportamento do ERPNext.

## Criar uma empresa

1. Preencha **CPF/CNPJ** e clique em **Buscar CNPJ**, ao lado do campo. O CNPJ recebe os separadores enquanto é digitado.
1. Confira os dados encontrados, clique em **Aplicar Selecionados** e ajuste o nome e a abreviação. Veja [consultas cadastrais](lookups.md#buscar-os-dados-de-um-cnpj).
1. Complete o CRT, a Inscrição Municipal e o indicador de contribuinte. A consulta não informa esses dados.
1. Salve. Um diálogo pede o [endereço](address.md#cadastrar-um-endereco), já preenchido com o encontrado pelo CNPJ. **Cancelar** mantém a empresa criada, sem o endereço.

## O que aparece em cada momento

| Grupo                                   | Na criação                                                            | Depois de salva                               |
| --------------------------------------- | --------------------------------------------------------------------- | --------------------------------------------- |
| Identificação                           | CPF/CNPJ, nome, abreviação, razão social, nome fantasia, país e moeda | Igual                                         |
| Geral                                   | Fundação, grupo e empresa controladora                                | Também a lista de feriados e o papel timbrado |
| Cadastro Fiscal                         | Município, inscrições estadual e municipal, indicador de contribuinte | Igual                                         |
| Tributação e Atividades Econômicas      | CRT, regime tributário, regime especial e CNAEs                       | Igual                                         |
| Endereços e Contato                     | Ocultos                                                               | Visíveis, em seções separadas                 |
| Contas, Encerramento, Compras e Estoque | Abas ocultas                                                          | Visíveis                                      |

- **Domínio**, **Detalhes de registro**, **Descrição da Empresa**, **Data de Constituição** e **Fax** ficam ocultos enquanto estão vazios.
- **CNAEs Secundários** mostra só a quantidade. Clique em **Ver** para consultar e editar a lista.
- **Endereços** lista os endereços da empresa, com o principal no início.
- **Moeda de relatório** aparece só quando é diferente da moeda padrão.
- A ordem e a visibilidade dos campos nativos podem ser mudadas em Customize Form: o app mantém a mudança do site.

## O que o app preenche

Só na criação, e só o que ficou vazio, exceto as contas padrão, que o ERPNext escolheria sem critério entre as do mesmo tipo:

| Dado                | Valor                                                                                                         |
| ------------------- | ------------------------------------------------------------------------------------------------------------- |
| Moeda padrão        | `BRL`                                                                                                         |
| Plano de contas     | `Brasileira - Planilha de Contas`, que acompanha o ERPNext                                                    |
| Contas padrão       | As da [tabela abaixo](#contas-padrao)                                                                         |
| Modelos de impostos | [ISS retido, a recolher e retido de terceiros](iss-taxes.md#modelos-prontos), no lugar dos que o ERPNext cria |
| Lista de feriados   | [Feriados nacionais](#feriados-nacionais)                                                                     |

Uma empresa criada com base em outra, ou com empresa controladora, copia o plano dela. Um plano diferente do brasileiro mantém as contas escolhidas pelo ERPNext. As regras valem também para a API e a importação.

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

Todas podem ser trocadas na aba Accounts depois de salvar, e o app não as altera de novo. Confirme a escolha com a contabilidade antes dos primeiros lançamentos.

As contas de baixa e de variação cambial ficam vazias: o ERPNext exige uma conta de despesa para a baixa, e as despesas operacionais do plano brasileiro ficam no grupo de resultado. Defina-as quando precisar.

### Empresas já cadastradas

O app não altera as contas das empresas existentes. Na aba Accounts, confira as contas padrão: o ERPNext pode ter escolhido `Contas Bancárias – Doações`, `Clientes 1`, `Fornecedores 1` (longo prazo) e `Receita de Locação de Bens Móveis e Imóveis`. Troque-as pelas da tabela. `Arredondamentos`, `ISS a Recolher` e `ISS Retido de Terceiros a Recolher` precisam ser criadas no plano de contas. Confira também o [modelo de impostos padrão](iss-taxes.md#empresas-ja-cadastradas).

## Arredondamento

O ERPNext arredonda o total das faturas, dos pedidos e dos orçamentos para um múltiplo do menor valor da moeda, e para reais inteiros quando esse valor está vazio: uma fatura de R$ 965,70 seria cobrada por R$ 966,00.

Na instalação ou na atualização, o app preenche uma vez **Smallest Currency Fraction Value** da moeda `BRL` com 0,01, e os totais em reais mantêm os centavos. Um valor já escolhido no site é mantido, e as outras moedas não mudam. Documentos já enviados ficam como estão.

## Feriados nacionais

A primeira empresa brasileira cria a lista `Feriados Nacionais do Brasil`, com o ano atual e os quatro seguintes; as próximas usam a mesma lista enquanto ela estiver em vigor. Uma lista escolhida na criação é mantida.

A lista tem os feriados nacionais por lei e a Sexta-feira Santa. Carnaval e Corpus Christi, que são pontos facultativos, feriados estaduais e municipais e folgas semanais não são incluídos: acrescente-os à lista. Os feriados vêm da biblioteca [holidays](https://github.com/vacanza/holidays), dependência do ERPNext.

## Detalhes técnicos

Código em `erpnext_brazil/company_setup.py`, `erpnext_brazil/public/js/company.js` e, para o arredondamento, `erpnext_brazil/site_defaults.py`.
