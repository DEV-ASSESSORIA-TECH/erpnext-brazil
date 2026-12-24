# Configurar os impostos do ISS

O app calcula o ISS da fatura, mas não cria linhas de imposto: os lançamentos contábeis vêm dos modelos de impostos nativos, configurados como descrito aqui. Quem paga e quem retém em cada regime está nas [regras do ISS](iss-rules.md).

O ISS é representado com Sales Taxes and Charges Template, Purchase Taxes and Charges Template e Item Tax Template. Os nomes e a posição das contas no plano de contas são decisão da contabilidade.

## Contas

Os exemplos usam três contas:

| Conta                              | Natureza                 |
| ---------------------------------- | ------------------------ |
| ISS sobre serviços                 | Dedução da receita bruta |
| ISS a recolher                     | Passivo                  |
| ISS retido de terceiros a recolher | Passivo                  |

## Vendas

Linhas de imposto com tipo `On Net Total`. O ERPNext aceita taxa negativa em vendas: a linha diminui o total da fatura e lança a débito na conta da linha.

| Situação                       | Linhas do Sales Taxes and Charges Template                                                    | Total da fatura  |
| ------------------------------ | --------------------------------------------------------------------------------------------- | ---------------- |
| Simples Nacional, sem retenção | Nenhuma. O ISS está no DAS, apurado no PGDAS-D e lançado fora da fatura.                      | Preço do serviço |
| Simples Nacional, com retenção | ISS sobre serviços, taxa negativa igual à alíquota efetiva                                    | Valor líquido    |
| Regime normal, sem retenção    | ISS a recolher, taxa igual à alíquota do município; ISS sobre serviços, a mesma taxa negativa | Preço do serviço |
| Regime normal, com retenção    | ISS sobre serviços, taxa negativa igual à alíquota do município                               | Valor líquido    |

Com retenção, o cliente fica devendo o valor líquido e a receita fica com o preço cheio. No regime normal sem retenção, as duas linhas se anulam no total e registram a dedução e a obrigação de recolher.

A alíquota efetiva do Simples muda todo mês. Crie o template com qualquer taxa negativa, como `-2`: ao salvar a fatura, o app põe na linha a **Alíquota do ISS**. Ele faz isso quando a **Conta de ISS sobre Serviços** da Company está em uma única linha `On Net Total` e todos os itens da fatura têm código de tributação nacional; nos demais casos, ajuste a taxa à mão.

Serviços com alíquotas diferentes usam um Item Tax Template por alíquota, com as mesmas contas do template de vendas. Para escolher o template pelo cliente, use Tax Category no Customer e Tax Rule.

## Compras

Quando a empresa é tomadora e a lei do município manda reter, o Purchase Taxes and Charges Template tem uma linha `Deduct`, tipo `On Net Total`, na conta ISS retido de terceiros a recolher, com a alíquota informada na NFS-e do prestador. O total da fatura de compra fica com o valor líquido a pagar ao fornecedor, e o valor retido é recolhido em guia do município.

## Conferir

Com as contas de ISS informadas na Company, o app avisa quando os impostos da fatura não batem com o ISS calculado; veja [conferência dos impostos](iss.md#conferencia-dos-impostos).
