# Configurar os impostos do ISS

O app calcula o ISS da fatura, mas não cria linhas de imposto: os lançamentos contábeis vêm dos modelos de impostos nativos, configurados como descrito aqui. Quem paga e quem retém em cada regime está nas [regras do ISS](iss-rules.md).

O ISS é representado com Sales Taxes and Charges Template, Purchase Taxes and Charges Template e Item Tax Template.

## Modelos prontos

Uma empresa nova com o plano de contas brasileiro já recebe três modelos, no lugar dos que o ERPNext cria para o Brasil:

| Modelo                    | Uso    | Quando escolher                                    | Linhas                                            |
| ------------------------- | ------ | -------------------------------------------------- | ------------------------------------------------- |
| `ISS Retido pelo Cliente` | Venda  | O cliente retém o ISS, em qualquer regime          | `(-) ISS 1`, -5%                                  |
| `ISS a Recolher`          | Venda  | Regime normal, sem retenção                        | `ISS a Recolher`, 5%, e `(-) ISS 1`, -5%          |
| `ISS Retido de Terceiros` | Compra | A empresa toma o serviço e o município manda reter | `ISS Retido de Terceiros a Recolher`, 5%, dedução |

- **No Simples Nacional sem retenção, não escolha nenhum:** o ISS está no DAS. Por isso nenhum modelo é padrão, e a fatura nova começa sem impostos.
- **5% é o máximo da lei, não a alíquota do seu município.** No Simples Nacional com retenção, o app corrige a linha. No regime normal, ajuste a taxa no modelo; a fatura avisa quando ela difere da **Alíquota do ISS**.
- Os modelos podem ser alterados, desativados ou marcados como padrão, e o app não os muda de novo. Confirme as contas com a contabilidade.

O ERPNext criaria `Brazil ICMS 19%`, como padrão em vendas e compras, e outros quatro modelos. Eles somam ao preço impostos que já estão dentro dele: um serviço de R$ 950,00 virava uma fatura de R$ 1.130,50. O app remove esses modelos e as contas deles na criação da empresa. Se o ERPNext os criar depois, na importação de um plano de contas ou na mudança do país, eles ficam sem a marca de padrão.

### Empresas já cadastradas

Ao ser instalado, o app desmarca **Default** nos modelos `Brazil …` das empresas brasileiras que ainda não têm lançamentos contábeis. Sem isso, o ICMS da empresa padrão entraria também nas faturas das outras, que não poderiam ser salvas.

As empresas com lançamentos não mudam, e a atualização do app não desmarca nada. Nesses casos:

1. Em Sales Taxes and Charges Template e em Purchase Taxes and Charges Template, desmarque **Default** no `Brazil ICMS 19%`.
1. Remova a linha de ICMS dos rascunhos já salvos.

Os modelos de ISS também não são criados nas empresas já cadastradas: crie os que o regime pedir, como descrito abaixo.

## Contas

Os exemplos usam três contas:

| Conta                              | Natureza                 |
| ---------------------------------- | ------------------------ |
| ISS sobre serviços                 | Dedução da receita bruta |
| ISS a recolher                     | Passivo                  |
| ISS retido de terceiros a recolher | Passivo                  |

Numa empresa nova são `(-) ISS 1`, `ISS a Recolher` e `ISS Retido de Terceiros a Recolher`. Os nomes e a posição das contas são decisão da contabilidade.

## Vendas

Linhas de imposto com tipo `On Net Total`. O ERPNext aceita taxa negativa em vendas: a linha diminui o total da fatura e lança a débito na conta da linha.

| Situação                       | Linhas do Sales Taxes and Charges Template                                                    | Total da fatura  |
| ------------------------------ | --------------------------------------------------------------------------------------------- | ---------------- |
| Simples Nacional, sem retenção | Nenhuma. O ISS está no DAS, apurado no PGDAS-D e lançado fora da fatura.                      | Preço do serviço |
| Simples Nacional, com retenção | ISS sobre serviços, taxa negativa igual à alíquota efetiva                                    | Valor líquido    |
| Regime normal, sem retenção    | ISS a recolher, taxa igual à alíquota do município; ISS sobre serviços, a mesma taxa negativa | Preço do serviço |
| Regime normal, com retenção    | ISS sobre serviços, taxa negativa igual à alíquota do município                               | Valor líquido    |

Com retenção, o cliente fica devendo o valor líquido e a receita fica com o preço cheio. No regime normal sem retenção, as duas linhas se anulam no total e registram a dedução e a obrigação de recolher.

A alíquota efetiva do Simples muda todo mês. O template pode ter qualquer taxa negativa: ao salvar a fatura, o app põe na linha a **Alíquota do ISS**. Ele faz isso quando a **Conta de ISS sobre Serviços** da Company está em uma única linha `On Net Total` e todos os itens da fatura têm código de tributação nacional; nos demais casos, ajuste a taxa à mão.

Serviços com alíquotas diferentes usam um Item Tax Template por alíquota, com as mesmas contas do template de vendas. Para escolher o template pelo cliente, use Tax Category no Customer e Tax Rule.

## Compras

Quando a empresa é tomadora e a lei do município manda reter, o Purchase Taxes and Charges Template tem uma linha `Deduct`, tipo `On Net Total`, na conta ISS retido de terceiros a recolher, com a alíquota informada na NFS-e do prestador. O total da fatura de compra fica com o valor líquido a pagar ao fornecedor, e o valor retido é recolhido em guia do município.

## Conferir

Com as contas de ISS informadas na Company, o app avisa quando os impostos da fatura não batem com o ISS calculado; veja [conferência dos impostos](iss.md#conferencia-dos-impostos).
