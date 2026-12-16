# Regime tributário

Como a Company informa o regime tributário, a situação no Simples Nacional e o regime especial de tributação municipal. Código em `erpnext_brazil/validators/company.py` e `erpnext_brazil/simples_nacional.py`.

## CRT e regime tributário

O CRT (`br_crt`) define o regime. A validação roda no evento `validate` da Company quando **Country** é `Brazil`.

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

Com o CRT 2, a receita acumulada no ano passou do sublimite: o ISS sai do Simples e segue as normas gerais do município. Veja [ISS por regime](iss.md#por-regime).

Integrações leem a situação em Python, sem chamada pela API REST. A função não verifica permissões: quem chama já deve ter acesso à Company.

```python
from erpnext_brazil.simples_nacional import get_simples_nacional_situation

situation = get_simples_nacional_situation("Minha Empresa")
# SimplesNacionalSituation(option='ME/EPP', federal_taxes_in_simples=True, iss_in_simples=True)
```

A função retorna `None` quando a Company não tem CRT.

O Supplier informa a própria opção no campo **Opção pelo Simples Nacional** (`br_simples_nacional_option`), com os mesmos valores. Ela é declarada pelo fornecedor e não é validada.

## Regime especial de tributação

O campo **Regime Especial de Tributação** (`br_special_tax_regime`) registra o regime especial do ISS concedido pelo município: Cooperativa, Estimativa, Microempresa Municipal, Notário ou Registrador, Profissional Autônomo ou Sociedade de Profissionais. Vazio significa nenhum regime especial.

## Início de atividade

A data de início de atividade é o campo nativo **Date of Establishment** (`date_of_establishment`) da Company. No mês de início de atividade e no seguinte, a retenção de ISS no Simples Nacional usa a alíquota de 2%; veja [retenção no Simples Nacional](iss.md#retencao-no-simples-nacional).
