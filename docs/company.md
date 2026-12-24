# Empresa

Uma empresa com **País** `Brasil` tem um formulário mais curto e já nasce com moeda, plano de contas, impostos e feriados brasileiros.

## Criar

1. Digite o **CPF/CNPJ** e clique em **Buscar CNPJ**.
1. Confira os dados encontrados e clique em **Aplicar Selecionados**.
1. Ajuste o nome e a abreviação. Complete a **Data de Fundação**, o **CRT**, a **Inscrição Municipal** e o **Indicador de Contribuinte do ICMS**.
1. Salve e confirme o [endereço](address.md).

![Dados encontrados para um CNPJ, com a seleção do que aplicar](assets/screenshots/company-cnpj-lookup.png){ .br-shot width="700" }

![Formulário de criação da empresa preenchido](assets/screenshots/company-creation.png){ .br-shot width="700" }

O **CRT** e a **Data de Fundação** decidem os cálculos do Simples Nacional: confirme os dois com o contador. Veja [regime tributário](tax-regime.md).

## O que o app preenche { #o-que-o-app-preenche }

Só na criação:

| Dado                | Valor                                                                        |
| ------------------- | ---------------------------------------------------------------------------- |
| Moeda               | `BRL`                                                                        |
| Plano de contas     | `Brasileira - Planilha de Contas`                                            |
| Contas padrão       | [Contas do plano brasileiro](company-defaults.md#contas-padrao)              |
| Modelos de impostos | [ISS retido, a recolher e retido de terceiros](iss-taxes.md#modelos-prontos) |
| Lista de feriados   | [Feriados nacionais](company-defaults.md#feriados-nacionais) de cinco anos   |

Confirme as contas com a contabilidade antes dos primeiros lançamentos. Elas ficam na aba **Contas**, que aparece depois de salvar, e o app não as altera de novo.

## Empresa que já existia

O app não troca as contas nem cria os modelos de ISS. Confira as [contas padrão](company-defaults.md#empresas-ja-cadastradas) e os [impostos padrão](iss-taxes.md#empresas-ja-cadastradas).

## Detalhes técnicos

- Domínio, Detalhes de registro, Descrição da Empresa, Data de Constituição e Fax ficam ocultos enquanto estão vazios. **Moeda de relatório** aparece só quando difere da moeda padrão.
- A ordem e a visibilidade dos campos nativos podem ser mudadas em **Personalizar Formulário**: o app mantém a mudança do site.
- Código em `erpnext_brazil/company_setup.py` e `erpnext_brazil/public/js/company.js`.
