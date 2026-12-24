# Simples Nacional

O app acumula a receita das faturas de venda, calcula a alíquota efetiva e o ISS de cada mês e avisa quando a receita se aproxima dos limites. Ele não calcula o valor do DAS nem transmite o PGDAS-D.

<div class="admonition tip" markdown>
<p class="admonition-title">Preparar a empresa</p>

1. Na Company, informe o CNPJ, o CRT `1 - Simples Nacional` e a **Date of Establishment**.
1. Em cada Item de serviço, escolha o **Anexo do Simples Nacional**; veja [anexo do serviço](#anexo-do-servico).
1. Preencha os [meses anteriores](#preencher-os-meses-anteriores) ao uso do ERPNext.

</div>

As telas ficam no item **BR** da barra do ERPNext, na seção **Simples Nacional**.

## Anexo do serviço { #anexo-do-servico }

O campo **Anexo do Simples Nacional** (`br_simples_annex`) fica na aba **Tax** do Item, abaixo do código de tributação nacional. Confirme o anexo com o contador.

| Valor                      | Quando usar                                      |
| -------------------------- | ------------------------------------------------ |
| `Anexo III`                | Serviços sempre tributados pelo Anexo III        |
| `Anexo IV`                 | Serviços sempre tributados pelo Anexo IV         |
| `Anexo III ou V (Fator R)` | Serviços cujo anexo depende da folha de cada mês |

Itens com **Maintain Stock** são sempre do Anexo I e não têm o campo. A venda de produtos industrializados pela empresa, do Anexo II, não é calculada.

## Preencher os meses anteriores { #preencher-os-meses-anteriores }

A alíquota de um mês depende da receita de até 13 meses antes. Para informar todos de uma vez:

1. Em **BR** > **Simples Nacional** > **Meses**, clique em **Preencher Meses Anteriores** e escolha a empresa.
1. Digite a receita de cada mês e, se houver serviços sujeitos ao Fator R, a folha. Digite 0 quando não houve: uma receita vazia é recusada, e uma folha vazia conta como não informada. Exclua da lista os meses que não quer informar agora.
1. Salve. Os meses já preenchidos não aparecem de novo; os que ficaram sem folha voltam quando há serviços sujeitos ao Fator R.

O mesmo botão no registro de um mês e no relatório **Receita e Alíquotas** mostra os meses que eles usam, mesmo os mais antigos.

Nos meses com faturas de venda, a receita já vem preenchida e continua acompanhando as faturas; ela só passa a ser digitada se você mudar o valor.

## Informar a folha do mês

Todo mês, clique em **Adicionar** e informe a **Folha Paga**: salários, pró-labore, contribuição previdenciária patronal e FGTS pagos no mês. Ela é usada só no Fator R: uma empresa sem serviços sujeitos a ele não precisa informá-la.

- Num mês sem folha, marque **Sem Folha no Mês**. Sem a marca, a folha vazia conta como não informada, e o Fator R não é calculado.
- Cada mês é informado uma vez por raiz de CNPJ e vale para a matriz e as filiais cadastradas como Company.
- Marque **Digitar a Receita** quando as faturas não têm toda a receita do mês. O valor digitado substitui o das faturas.

## Ver a situação do mês

O registro do mês mostra os avisos de limite, os meses que faltam preencher, a RBT12, o Fator R, a receita no ano, quanto falta para o sublimite e, para cada anexo, a faixa, a alíquota nominal, a alíquota efetiva e o ISS efetivo. **Receita mês a mês** abre os valores usados na conta.

O relatório **Receita e Alíquotas** mostra os mesmos números para os 12 meses que terminam no mês escolhido, num anexo, e diz que receita e que folha faltam informar. As colunas de exportação aparecem quando há exportações. A receita separada para a declaração está em [relatório para o PGDAS-D](pgdas-d.md).

## ISS retido na fatura

Quando a empresa tem CRT 1 e a fatura tem **ISS Retido pelo Cliente**, o app preenche a **Alíquota do ISS** com o [ISS efetivo](simples-nacional-rules.md#iss-retido) do anexo dos serviços e atualiza a linha de imposto que veio do modelo; veja [configurar os impostos](iss-taxes.md#vendas).

- Uma alíquota digitada é mantida. Apague-a para o app calcular de novo.
- Quando a alíquota deixa de valer, como ao desmarcar a retenção, a linha de imposto que a seguia volta a zero.
- Quando falta algum dado, a alíquota fica vazia e o aviso diz o que preencher, como a receita de um mês.
- Serviços de anexos diferentes na mesma fatura não têm uma alíquota única: separe as faturas.

## Avisos de limite

O app avisa quando a receita do ano passa de 80% do sublimite, do sublimite, do limite e de mais de 20% de cada um deles; veja [os valores e os efeitos](simples-nacional-rules.md#sublimite-e-limite). O aviso aparece no registro do mês e chega uma vez por nível, no sino do ERPNext, aos usuários com o papel **Accounts Manager** e acesso a todas as empresas da raiz de CNPJ. Nenhuma venda é bloqueada.

O CRT não muda sozinho: com a receita acima do sublimite, confirme com o contador quando passar a empresa para o CRT 2.

## O que conta como receita { #o-que-conta-como-receita }

| Situação                                                       | Como entra                                                                  |
| -------------------------------------------------------------- | --------------------------------------------------------------------------- |
| Fatura de venda enviada                                        | Valor líquido dos itens, no mês da data da fatura                           |
| Rascunho, cancelada, de abertura, venda de ativo imobilizado   | Não entra                                                                   |
| Venda entre estabelecimentos da mesma raiz de CNPJ             | Não entra, quando a fatura é de cliente interno                             |
| Devolução de serviço                                           | Reduz o mês da fatura original                                              |
| Devolução de produto                                           | Reduz o mês da devolução; o que passar da receita do mês reduz os seguintes |
| Devolução a partir de 2027 de venda feita até 2026             | Reduz o mês da fatura original                                              |
| Serviço com tributação do ISS `Exportação de Serviço`          | Exportação                                                                  |
| Produto com endereço de entrega, ou de cobrança, em outro país | Exportação                                                                  |

<div class="admonition warning" markdown>
<p class="admonition-title">Valores fora dos itens</p>

Frete ou outro valor cobrado do cliente numa linha de impostos não entra na receita, e um imposto marcado como incluído no preço é descontado dela. Nesses casos, digite a receita do mês.

</div>

Todas as empresas da raiz de CNPJ precisam ter o real (BRL) como moeda. A receita segue o regime de competência. Empresas que optaram pelo regime de caixa podem digitar a receita de cada mês.

## Permissões

| Papel                   | Meses                | Folha       | Relatórios |
| ----------------------- | -------------------- | ----------- | ---------- |
| Accounts Manager        | Cria, altera, exclui | Vê e altera | Vê         |
| Accounts User e Auditor | Vê                   | Não vê      | Vê         |

Os relatórios somam todos os estabelecimentos da raiz de CNPJ: o usuário precisa de acesso a todas essas empresas. O Fator R aparece para quem lê o mês, e com ele e a receita é possível estimar a folha total.

## Detalhes técnicos

O cálculo está em `erpnext_brazil/simples_months.py`, as tabelas em `erpnext_brazil/simples_tables.py` e os avisos, num job diário, em `erpnext_brazil/simples_alerts.py`. Para usar os valores em outro app, veja [integrações](integrations.md#aliquotas-do-simples-nacional).
