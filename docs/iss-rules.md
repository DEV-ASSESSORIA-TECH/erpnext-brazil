# Regras do ISS

O que a legislação define sobre o ISS e afeta o cadastro e a fatura. O que o app calcula está em [ISS na fatura](iss.md); os lançamentos, em [configurar os impostos](iss-taxes.md).

As regras do Simples Nacional seguem a Resolução CGSN 140/2018. O que muda a partir de 01/01/2027, pela Resolução CGSN 190/2026, está indicado em cada regra. Alíquotas, retenção e obrigações acessórias também dependem da lei de cada município.

## Regras gerais

Lei Complementar 116/2003:

- O ISS incide sobre os serviços da lista anexa à lei (art. 1º). O item da lista fica em `br_service_code` no Item; veja [serviços](services.md).
- A base de cálculo é o preço do serviço (art. 7º).
- A alíquota é definida pelo município, entre 2% (art. 8º-A) e 5% (art. 8º, II). Os subitens 7.02, 7.05 e 16.01 podem ficar abaixo de 2%.
- O imposto é devido no município do estabelecimento prestador, exceto nos serviços listados nos incisos do art. 3º, em que é devido no local da prestação ou, no fornecimento de mão de obra, no do tomador. A tabela de [serviços](service-tables.md#local-em-que-o-iss-e-devido) traz o local de cada código.
- O município pode atribuir ao tomador a responsabilidade pelo imposto (art. 6º). O tomador retém o ISS, recolhe ao município e paga ao prestador o valor líquido.

## Por regime

O regime da empresa está no campo CRT (`br_crt`) da Company.

| CRT                                         | Como o ISS é pago                                                                                                                                                                                                                                                     |
| ------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1 - Simples Nacional                        | Dentro do DAS, como parte da alíquota efetiva dos Anexos III, IV ou V. O percentual efetivo do ISS é limitado a 5%; o excedente vai para os tributos federais e, a partir de 2027, também para o IBS (Resolução CGSN 140, art. 25, III). Não há guia de ISS por nota. |
| 2 - Simples Nacional - excesso de sublimite | Acima de R$ 3.600.000,00 de receita bruta acumulada no ano, o ISS, o ICMS e, a partir de 2027, o IBS saem do Simples e seguem as normas gerais, como no regime normal (Resolução CGSN 140, arts. 9º e 12).                                                            |
| 3 - Regime Normal                           | Alíquota do município sobre o preço do serviço, em guia própria do município.                                                                                                                                                                                         |
| 4 - MEI                                     | Valor fixo mensal no DAS, conforme o Anexo XIII da Resolução CGSN 140 (art. 101). A nota de serviço é a NFS-e de padrão nacional (art. 106-A).                                                                                                                        |

## Retenção no Simples Nacional

Resolução CGSN 140, art. 27; o cálculo do app está em [regras do Simples Nacional](simples-nacional-rules.md#iss-retido):

- A alíquota retida é o percentual efetivo de ISS dos Anexos III, IV ou V para a faixa de receita bruta do mês da prestação. O prestador informa essa alíquota no documento fiscal.
- No mês de início de atividade e, a partir de 2027, no seguinte, a alíquota é 2%.
- Sem alíquota informada no documento, o tomador retém 5%.
- Se a alíquota informada for menor que a devida, o prestador recolhe a diferença em guia do município.
- Empresa que paga o ISS em valor fixo mensal não sofre retenção, salvo quando o ISS for devido a outro município.
- O valor retido é definitivo. A receita que sofreu retenção não paga ISS no DAS: ela é segregada na apuração do PGDAS-D.
- Isenção ou redução municipal para o Simples Nacional é informada no documento fiscal, com a lei que a concede (§ 1º).

## Reforma tributária

A Emenda Constitucional 132/2023 substitui o ISS pelo IBS. As alíquotas do ISS são reduzidas para 90% em 2029, 80% em 2030, 70% em 2031 e 60% em 2032, e o ISS é extinto em 2033.
