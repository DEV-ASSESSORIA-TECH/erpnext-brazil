# Empresa

Uma empresa com **País** `Brasil` tem um formulário mais curto e já nasce com moeda, plano de contas, impostos e feriados brasileiros.

## Criar

### 1. Busque os dados pelo CNPJ

Digite o **CPF/CNPJ** e clique em **Buscar CNPJ**. Confira o que foi encontrado, desmarque o que não quiser e clique em **Aplicar Selecionados**.

![Dados encontrados para um CNPJ, com a seleção do que aplicar](assets/screenshots/company-cnpj-lookup.png){ .br-shot width="700" }

### 2. Complete e salve { #o-que-aparece-em-cada-momento }

Ajuste o nome e a abreviação. Complete o que a busca não traz: o **CRT**, a **Inscrição Municipal** e, se vazios, a **Data de Fundação** e o **Indicador de Contribuinte do ICMS**.

![Formulário de criação da empresa preenchido](assets/screenshots/company-creation.png){ .br-shot width="700" }

Salve e confirme o [endereço](address.md).

O **CRT** e a **Data de Fundação** decidem os cálculos do Simples Nacional: confirme os dois com o contador. Veja [regime tributário](tax-regime.md).

## O que o app preenche { #o-que-o-app-preenche }

Só na criação, e sem trocar a moeda, o plano de contas ou a lista de feriados que você escolher:

| Dado                | Valor                                                                        |
| ------------------- | ---------------------------------------------------------------------------- |
| Moeda               | `BRL`                                                                        |
| Plano de contas     | `Brasileira - Planilha de Contas`                                            |
| Contas padrão       | [Contas do plano brasileiro](company-defaults.md#contas-padrao)              |
| Modelos de impostos | [ISS retido, a recolher e retido de terceiros](iss-taxes.md#modelos-prontos) |
| Lista de feriados   | [Feriados nacionais](company-defaults.md#feriados-nacionais) de cinco anos   |

As contas padrão e os modelos de impostos dependem do plano brasileiro. Com [outro plano](company-defaults.md), confira as contas e crie os modelos que faltarem.

Confirme as contas com a contabilidade antes dos primeiros lançamentos. Elas ficam na aba **Contas**, que aparece depois de salvar, e o app não as altera de novo.

## Empresa que já existia { #empresas-ja-cadastradas }

O app não troca as contas nem cria os modelos de ISS. Confira as [contas padrão](company-defaults.md#empresas-ja-cadastradas) e os [impostos padrão](iss-taxes.md#empresas-ja-cadastradas).

## Detalhes técnicos

- Domínio, Detalhes de registro, Descrição da Empresa, Data de Constituição e Fax ficam ocultos enquanto estão vazios. **Moeda de relatório** aparece só quando difere da moeda padrão.
- A ordem e a visibilidade dos campos nativos podem ser mudadas em **Personalizar Formulário**: o app mantém a mudança do site.
- Código em `brazil_compliance/company_setup.py` e `brazil_compliance/public/js/company.js`.
