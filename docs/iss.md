# ISS

Regras do ISS que afetam o cadastro e como representá-las com os recursos nativos do ERPNext. O app não calcula o ISS nem emite NFS-e.

As regras do Simples Nacional seguem a Resolução CGSN 140/2018 com a redação dada pela Resolução CGSN 190/2026, que produz efeitos a partir de 01/01/2027. Alíquotas, retenção e obrigações acessórias também dependem da lei de cada município.

## Regras gerais

Lei Complementar 116/2003:

- O ISS incide sobre os serviços da lista anexa à lei (art. 1º). O item da lista fica em `br_service_code` no Item; veja [serviços](services.md).
- A base de cálculo é o preço do serviço (art. 7º).
- A alíquota é definida pelo município, entre 2% (art. 8º-A) e 5% (art. 8º, II). Os subitens 7.02, 7.05 e 16.01 podem ficar abaixo de 2%.
- O imposto é devido no município do estabelecimento prestador, exceto nos serviços listados nos incisos do art. 3º, em que é devido no local da prestação ou, no fornecimento de mão de obra, no do tomador. A tabela de [serviços](services.md#local-em-que-o-iss-e-devido) traz o local de cada código.
- O município pode atribuir ao tomador a responsabilidade pelo imposto (art. 6º). O tomador retém o ISS, recolhe ao município e paga ao prestador o valor líquido.

## Por regime

O regime da empresa está no campo CRT (`br_crt`) da Company.

| CRT                                         | Como o ISS é pago                                                                                                                                                                                                                      |
| ------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1 - Simples Nacional                        | Dentro do DAS, como parte da alíquota efetiva dos Anexos III, IV ou V. O percentual efetivo do ISS é limitado a 5%; o excedente vai para os tributos federais e o IBS (Resolução CGSN 140, art. 25, III). Não há guia de ISS por nota. |
| 2 - Simples Nacional - excesso de sublimite | Acima de R$ 3.600.000,00 de receita bruta acumulada no ano, o ISS, o ICMS e o IBS saem do Simples e seguem as normas gerais, como no regime normal (Resolução CGSN 140, arts. 9º e 12).                                                |
| 3 - Regime Normal                           | Alíquota do município sobre o preço do serviço, em guia própria do município.                                                                                                                                                          |
| 4 - MEI                                     | Valor fixo mensal no DAS, conforme o Anexo XIII da Resolução CGSN 140 (art. 101). A nota de serviço é a NFS-e de padrão nacional (art. 106-A).                                                                                         |

## Retenção no Simples Nacional

Resolução CGSN 140, art. 27:

- A alíquota retida é o percentual efetivo de ISS dos Anexos III, IV ou V para a faixa de receita bruta do mês da prestação. O prestador informa essa alíquota no documento fiscal.
- No mês de início de atividade e no seguinte, a alíquota é 2%.
- Sem alíquota informada no documento, o tomador retém 5%.
- Se a alíquota informada for menor que a devida, o prestador recolhe a diferença em guia do município.
- Empresa que paga o ISS em valor fixo mensal não sofre retenção, salvo quando o ISS for devido a outro município.
- O valor retido é definitivo. A receita que sofreu retenção não paga ISS no DAS: ela é segregada na apuração do PGDAS-D.
- Isenção ou redução municipal para o Simples Nacional é informada no documento fiscal, com a lei que a concede (§ 1º).

## Configuração no ERPNext

O ISS é representado com Sales Taxes and Charges Template, Purchase Taxes and Charges Template e Item Tax Template. Os nomes e a posição das contas no plano de contas são decisão da contabilidade. Os exemplos usam três contas:

| Conta                              | Natureza                 |
| ---------------------------------- | ------------------------ |
| ISS sobre serviços                 | Dedução da receita bruta |
| ISS a recolher                     | Passivo                  |
| ISS retido de terceiros a recolher | Passivo                  |

### Vendas

Linhas de imposto com tipo `On Net Total`. O ERPNext aceita taxa negativa em vendas: a linha diminui o total da fatura e lança a débito na conta da linha.

| Situação                       | Linhas do Sales Taxes and Charges Template                                                    | Total da fatura  |
| ------------------------------ | --------------------------------------------------------------------------------------------- | ---------------- |
| Simples Nacional, sem retenção | Nenhuma. O ISS está no DAS, apurado no PGDAS-D e lançado fora da fatura.                      | Preço do serviço |
| Simples Nacional, com retenção | ISS sobre serviços, taxa negativa igual à alíquota efetiva                                    | Valor líquido    |
| Regime normal, sem retenção    | ISS a recolher, taxa igual à alíquota do município; ISS sobre serviços, a mesma taxa negativa | Preço do serviço |
| Regime normal, com retenção    | ISS sobre serviços, taxa negativa igual à alíquota do município                               | Valor líquido    |

Com retenção, o cliente fica devendo o valor líquido e a receita fica com o preço cheio. No regime normal sem retenção, as duas linhas se anulam no total e registram a dedução e a obrigação de recolher.

A alíquota efetiva do Simples muda com a faixa de receita bruta: a taxa do template é atualizada quando a faixa muda.

Serviços com alíquotas diferentes usam um Item Tax Template por alíquota, com as mesmas contas do template de vendas. Para escolher o template pelo cliente, use Tax Category no Customer e Tax Rule.

### Compras

Quando a empresa é tomadora e a lei do município manda reter, o Purchase Taxes and Charges Template tem uma linha `Deduct`, tipo `On Net Total`, na conta ISS retido de terceiros a recolher, com a alíquota informada na NFS-e do prestador. O total da fatura de compra fica com o valor líquido a pagar ao fornecedor, e o valor retido é recolhido em guia do município.

## Reforma tributária

A Emenda Constitucional 132/2023 substitui o ISS pelo IBS. As alíquotas do ISS são reduzidas para 90% em 2029, 80% em 2030, 70% em 2031 e 60% em 2032, e o ISS é extinto em 2033.
