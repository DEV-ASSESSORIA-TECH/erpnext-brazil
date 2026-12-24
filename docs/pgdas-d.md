# Relatório para o PGDAS-D

O relatório **Receita para o PGDAS-D** separa a receita de um mês do jeito que a declaração pede. Ele não calcula o DAS nem se conecta ao portal do Simples Nacional.

## Preencher a declaração

1. Confira se os serviços têm [anexo](simples-nacional.md#anexo-do-servico) e se a [folha](simples-nacional.md#informar-a-folha-do-mes) dos 12 meses está preenchida, quando há serviços sujeitos ao Fator R.
1. Abra **BR** > **Simples Nacional** > **Receita para o PGDAS-D** e escolha a empresa e o mês. O botão com o mesmo nome no registro do mês já abre com os dois preenchidos.
1. Copie os valores para o PGDAS-D, por estabelecimento. O menu do relatório exporta para planilha.

![Receita do mês separada por mercado, ISS, município e administração pública](assets/screenshots/pgdas-d-report.png){ .br-shot width="700" }

| Coluna                | O que separa                                                                                                                   |
| --------------------- | ------------------------------------------------------------------------------------------------------------------------------ |
| Anexo                 | Anexo I para produtos; o do Item para serviços, com o Fator R já aplicado                                                      |
| Mercado               | Interno ou externo; as [duas receitas têm RBT12 separadas](simples-nacional-rules.md#rbt12)                                    |
| ISS                   | No DAS, retido pelo cliente, suspenso ou a tributação da fatura, como `Imunidade`                                              |
| ISS Devido em         | Município do ISS, com a UF                                                                                                     |
| Administração Pública | Receita de clientes marcados como [administração pública](#administracao-publica)                                              |
| Receita               | Valor líquido dos itens, com as devoluções descontadas; veja [o que conta](simples-nacional-rules.md#o-que-conta-como-receita) |
| Estabelecimento       | Empresa que emitiu a fatura                                                                                                    |

O relatório mostra só a receita das faturas. Ele avisa quando:

- a receita do mês foi digitada e é outra;
- devoluções maiores que a receita de um mês mudam o valor deste;
- há serviços sem anexo, que aparecem como **Sem anexo**;
- falta a folha ou a receita de algum mês para calcular o Fator R: o anexo aparece como `Anexo III ou V (Fator R)`;
- há itens sem estoque e sem código de tributação nacional, que aparecem como **Sem código nacional**.

Substituição tributária, tributação monofásica e outros casos que o PGDAS-D separa para produtos não aparecem: separe esses valores à parte.

## Administração pública { #administracao-publica }

Marque **Administração Pública** no cliente, em **Outros Dados Fiscais**, para órgãos públicos, autarquias e fundações públicas. Empresas estatais não entram.

A receita dessas vendas é separada porque, a partir de 2027, tem regra própria para a CBS e o IBS; veja [vendas à administração pública](simples-nacional-rules.md#vendas-a-administracao-publica).
