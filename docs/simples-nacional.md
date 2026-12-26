# Simples Nacional

O app soma a receita das faturas, calcula a alíquota efetiva e o ISS de cada mês e avisa quando a empresa se aproxima dos limites. Ele não calcula o valor do DAS nem transmite o PGDAS-D.

As telas ficam em **BR** > **Simples Nacional**.

## Preparar

1. Na [empresa](company.md), informe o CNPJ, o CRT `1 - Simples Nacional` e a **Data de Fundação**.
1. Em cada serviço, escolha o [anexo](#anexo-do-servico).
1. Preencha os [meses anteriores](#preencher-os-meses-anteriores) ao uso do ERPNext.

### Anexo do serviço { #anexo-do-servico }

O campo **Anexo do Simples Nacional** fica no Item, na aba **Imposto**. Confirme o anexo com o contador.

| Valor                      | Quando usar                                      |
| -------------------------- | ------------------------------------------------ |
| `Anexo III`                | Serviços sempre tributados pelo Anexo III        |
| `Anexo IV`                 | Serviços sempre tributados pelo Anexo IV         |
| `Anexo III ou V (Fator R)` | Serviços cujo anexo depende da folha de cada mês |

Produtos, com **Manter estoque** marcado, são sempre do Anexo I. A venda de produtos industrializados pela empresa, do Anexo II, não é calculada.

### Preencher os meses anteriores { #preencher-os-meses-anteriores }

A alíquota de um mês depende da receita de até 13 meses antes. A tela pede os últimos 14, para calcular também o mês anterior.

1. Em **Meses**, clique em **Preencher Meses Anteriores** e escolha a empresa.
1. Digite a receita de cada mês e, se houver serviços sujeitos ao Fator R, a folha. Digite 0 quando não houve.
1. Exclua da lista os meses que não quer informar agora e salve.

![Diálogo para preencher a receita e a folha dos meses anteriores](assets/screenshots/simples-previous-months.png){ .br-shot width="700" }

Nos meses com faturas, a receita já vem preenchida e continua acompanhando as faturas, a menos que você mude o valor. Os meses que ficaram sem folha voltam à lista quando há serviços sujeitos ao Fator R.

## Todo mês { #informar-a-folha-do-mes }

Em **Meses**, clique em **Adicionar** e informe a **Folha Paga**: salários, pró-labore, contribuição previdenciária patronal e FGTS pagos no mês. Ela é usada só no Fator R: sem serviços sujeitos a ele, não é preciso informá-la.

![Mês com o Fator R, a RBT12 e as alíquotas de cada anexo](assets/screenshots/simples-month.png){ .br-shot width="700" }

- Num mês sem folha, marque **Sem Folha no Mês**. A folha vazia conta como não informada, e o Fator R não é calculado.
- Marque **Digitar a Receita** quando as faturas não têm toda a receita do mês. O valor digitado substitui o das faturas.
- Informe cada mês uma vez: ele vale para a matriz e as filiais.

O relatório **Receita e Alíquotas** traz 12 meses de uma vez e diz que receita e que folha faltam. Para a declaração, use o [relatório para o PGDAS-D](pgdas-d.md).

## ISS retido na fatura

Com o CRT 1, quando você marca **ISS Retido pelo Cliente**, o app preenche a alíquota com o [ISS efetivo](simples-nacional-rules.md#iss-retido) do anexo e corrige a linha do [modelo de impostos](iss-taxes.md#ajustar-a-taxa).

- Uma alíquota digitada é mantida. Apague-a para o app calcular de novo.
- Quando falta algum dado, a alíquota fica vazia e o aviso diz o que preencher.
- Serviços de anexos diferentes não têm uma alíquota única: separe as faturas.
- Ao desmarcar a retenção, a linha de imposto volta a zero se ainda tiver a alíquota calculada. Uma taxa alterada à mão continua: retire o modelo de impostos.

## Avisos de limite

O app avisa quando a receita do ano passa de 80% do sublimite, do sublimite, do limite e de mais de 20% de cada um deles. O aviso aparece no mês e chega uma vez por nível, no sino do ERPNext.

![Notificação de receita perto do sublimite](assets/screenshots/simples-limit-notification.png){ .br-shot width="355" }

Nenhuma venda é bloqueada, e o CRT não muda sozinho: com a receita acima do sublimite, confirme com o contador quando passar a empresa para o CRT 2. Veja [os valores e os efeitos](simples-nacional-rules.md#sublimite-e-limite).

## Detalhes técnicos

O que conta como receita e quem vê cada dado está nas [regras do Simples Nacional](simples-nacional-rules.md). O cálculo está em `brazil_compliance/simples_months.py`, as tabelas em `brazil_compliance/simples_tables.py` e os avisos, num job diário, em `brazil_compliance/simples_alerts.py`. Para usar os valores em outro app, veja [integrações](integrations.md#aliquotas-do-simples-nacional).
