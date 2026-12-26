# Cálculo do ISS na fatura

Como o app define os campos da seção **ISS** ao salvar a fatura, também pela API e pela importação de dados. O uso está em [ISS na fatura](iss.md); a legislação, em [regras do ISS](iss-rules.md).

## Município e alíquota

- **ISS Devido em** segue o [local em que o ISS é devido](service-tables.md#local-em-que-o-iss-e-devido) de cada serviço.
- O **Município da Prestação** vem do endereço de entrega ou, sem ele, do de cobrança, nos serviços devidos no local da prestação.
- A alíquota é a da tabela de [alíquotas](iss-rates.md) na data da fatura. A base é o total líquido dos serviços, na moeda da empresa.
- O município da empresa é o do endereço da empresa na fatura, que pode ser de uma filial, ou o código IBGE da Company.
- No Simples Nacional com CRT 1 ou 4 e sem retenção, a alíquota e o valor ficam zerados: o ISS é pago no DAS. Com CRT 1 e retenção, a alíquota é o ISS efetivo do [Simples Nacional](simples-nacional.md#iss-retido-na-fatura). Com CRT 2, o ISS está fora do DAS e usa a alíquota do município, como no regime normal.
- Com regime especial de tributação, a alíquota e o valor ficam zerados: o cálculo segue a regra do município.
- Serviços do grupo 99 são sempre `Não Incidência`.
- Com a exigibilidade suspensa, o valor é calculado, e os impostos da fatura não são conferidos.
- Uma devolução repete o ISS da fatura original: tributação, municípios, retenção, suspensão, alíquota e códigos dos serviços. Mudanças posteriores na empresa, no item ou nas alíquotas não a alteram, e os impostos dela não são conferidos.
- Uma fatura duplicada calcula de novo o município e a alíquota.
- Faturas de abertura não têm ISS.

## Conferência dos impostos

Preencha **Conta de ISS sobre Serviços** e **Conta de ISS a Recolher** na Company para o app comparar os impostos da fatura com o ISS calculado. Uma empresa nova com o plano de contas brasileiro já recebe as duas; veja [contas padrão](company-defaults.md#contas-padrao). Sem as contas, ou sem o CRT, nada é comparado. O app não cria linhas de imposto e só altera a taxa de uma: a do ISS retido no Simples Nacional. Veja como [configurar os impostos](iss-taxes.md).

## Retenção recusada

A fatura não é salva com **ISS Retido pelo Cliente** nos casos em que a NFS-e não aceita retenção: tributação diferente de `Tributável`, empresa MEI e empresa com regime especial de tributação.

## Detalhes técnicos

Código em `brazil_compliance/validators/iss.py`.
