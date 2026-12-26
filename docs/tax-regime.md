# Regime tributário

Como a Company informa o regime tributário, a situação no Simples Nacional e o regime especial de tributação municipal.

## CRT e regime tributário

O CRT (`br_crt`) define o regime. A validação roda ao salvar a Company quando **País** é `Brasil` (`Brazil` na API).

| CRT                                         | Regime Tributário (`br_tax_regime`)                                   |
| ------------------------------------------- | --------------------------------------------------------------------- |
| 1 - Simples Nacional                        | Preenchido com `Simples Nacional` ao salvar; o campo fica só leitura. |
| 2 - Simples Nacional - excesso de sublimite | Preenchido com `Simples Nacional` ao salvar; o campo fica só leitura. |
| 4 - MEI                                     | Preenchido com `Simples Nacional` ao salvar; o campo fica só leitura. |
| 3 - Regime Normal                           | Obrigatório: `Lucro Presumido` ou `Lucro Real`.                       |

Com CRT 3 e regime vazio ou `Simples Nacional`, o salvamento falha com "Com o CRT `<CRT>`, o regime tributário deve ser Lucro Presumido ou Lucro Real". Sem CRT, o regime não é validado.

## Situação no Simples Nacional

A situação deriva do CRT; não há campo a preencher.

| CRT | Opção pelo Simples Nacional | Tributos federais no DAS | ISS no DAS |
| --- | --------------------------- | ------------------------ | ---------- |
| 1   | `ME/EPP`                    | Sim                      | Sim        |
| 2   | `ME/EPP`                    | Sim                      | Não        |
| 3   | `Não optante`               | Não                      | Não        |
| 4   | `MEI`                       | Sim                      | Sim        |

Com o CRT 2, a receita acumulada no ano passou do sublimite: o ISS sai do Simples e segue as normas gerais do município. Veja [ISS por regime](iss-rules.md#por-regime).

Com o CRT 1, o app calcula as alíquotas e acompanha os limites; veja [Simples Nacional](simples-nacional.md).

Integrações leem a situação em Python; veja [integrações](integrations.md#situacao-no-simples-nacional).

O Supplier informa a própria opção no campo **Opção pelo Simples Nacional** (`br_simples_nacional_option`), com os mesmos valores. Ela é declarada pelo fornecedor e não é validada.

## Regime especial de tributação

O campo **Regime Especial de Tributação** (`br_special_tax_regime`) registra o regime especial do ISS concedido pelo município: Cooperativa, Estimativa, Microempresa Municipal, Notário ou Registrador, Profissional Autônomo ou Sociedade de Profissionais. Vazio significa nenhum regime especial.

## Início de atividade

A data de início de atividade é o campo nativo **Data de Fundação** (`date_of_establishment`) da Company. Ela define a RBT12 e os limites do primeiro ano no [Simples Nacional](simples-nacional-rules.md#rbt12). No mês de início de atividade e, a partir de 2027, também no seguinte, a retenção de ISS no Simples Nacional usa a alíquota de 2%; veja [retenção no Simples Nacional](iss-rules.md#retencao-no-simples-nacional).

## Detalhes técnicos

A validação roda no evento `validate` da Company. Código em `brazil_compliance/validators/company.py` e `brazil_compliance/simples_nacional.py`.
