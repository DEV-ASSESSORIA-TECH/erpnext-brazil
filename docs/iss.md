# ISS na fatura de venda

O app define na Sales Invoice o município, a alíquota e o valor do ISS e confere os impostos da fatura. Ele não emite NFS-e.

<div class="admonition tip" markdown>
<p class="admonition-title">Antes da primeira fatura</p>

1. Informe o CRT da empresa; veja [regime tributário](tax-regime.md).
1. Escolha o código de tributação nacional de cada serviço; veja [serviços](services.md).
1. No regime normal ou com o CRT 2, tenha a [alíquota](iss-rates.md) dos serviços no município.
1. Confira os modelos de impostos do regime, que uma empresa nova já tem; veja [configurar os impostos](iss-taxes.md).

</div>

## Campos { #na-fatura-de-venda }

Quando a empresa é do Brasil e um item tem **Código de Tributação Nacional**, a Sales Invoice mostra a seção **ISS**, depois dos impostos. O app a preenche e confere ao salvar, também pela API e pela importação de dados.

| Campo                   | Como é preenchido                                                                                                                                        |
| ----------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Tributação do ISS       | `Tributável`, `Imunidade`, `Exportação de Serviço` ou `Não Incidência`. Padrão: `Tributável`                                                             |
| Município da Prestação  | Nos serviços em que o ISS é devido no local da prestação, o do endereço de entrega ou de cobrança do cliente; nos demais, o da empresa. Pode ser trocado |
| ISS Devido em           | Calculado pelo [local em que o ISS é devido](services.md#local-em-que-o-iss-e-devido)                                                                    |
| ISS Suspenso por        | Decisão judicial ou processo administrativo, com o número do processo                                                                                    |
| ISS Retido pelo Cliente | Marcado por você, conforme a lei do município                                                                                                            |
| Alíquota do ISS         | A da tabela de [alíquotas](iss-rates.md) na data da fatura; no Simples Nacional com retenção, o [ISS efetivo](simples-nacional.md#iss-retido-na-fatura)  |
| Base e Valor do ISS     | Total líquido dos serviços e a alíquota sobre ele, na moeda da empresa                                                                                   |

## Como é calculado

- O município da empresa é o do endereço da empresa na fatura, que pode ser de uma filial, ou o código IBGE da Company.
- No Simples Nacional com CRT 1 ou 4 e sem retenção, a alíquota e o valor ficam zerados: o ISS é pago no DAS. Com CRT 1 e retenção, a alíquota é o ISS efetivo do [Simples Nacional](simples-nacional.md#iss-retido-na-fatura). Com CRT 2, o ISS está fora do DAS e usa a alíquota do município, como no regime normal.
- Com regime especial de tributação, a alíquota e o valor ficam zerados: o cálculo segue a regra do município.
- Serviços do grupo 99 são sempre `Não Incidência`.
- Com a exigibilidade suspensa, o valor é calculado, e os impostos da fatura não são conferidos.
- Uma devolução repete o ISS da fatura original: tributação, municípios, retenção, suspensão, alíquota e códigos dos serviços. Mudanças posteriores na empresa, no item ou nas alíquotas não a alteram, e os impostos dela não são conferidos.
- Uma fatura duplicada calcula de novo o município e a alíquota.
- Faturas de abertura não têm ISS.

## Avisos

Estes casos avisam e não impedem o salvamento:

- Falta a alíquota do serviço no município. Uma alíquota digitada na fatura é mantida enquanto o município e o serviço não mudarem.
- Não se sabe em que município o ISS é devido.
- Falta a alíquota efetiva no Simples Nacional com retenção. O aviso diz por que ela não foi calculada.
- A fatura tem serviços com códigos nacionais diferentes. Uma NFS-e tem só um código: separe as faturas. O ISS não é calculado.
- Os impostos da fatura não batem com o ISS calculado.

## Conferência dos impostos

Preencha **Conta de ISS sobre Serviços** e **Conta de ISS a Recolher** na Company para o app comparar os impostos da fatura com o ISS calculado. Uma empresa nova com o plano de contas brasileiro já recebe as duas; veja [contas padrão](company.md#contas-padrao). Sem as contas, ou sem o CRT, nada é comparado. O app não cria linhas de imposto e só altera a taxa de uma: a do ISS retido no Simples Nacional. Veja como [configurar os impostos](iss-taxes.md).

## Retenção recusada

A fatura não é salva com **ISS Retido pelo Cliente** nos casos em que a NFS-e não aceita retenção: tributação diferente de `Tributável`, empresa MEI e empresa com regime especial de tributação.
