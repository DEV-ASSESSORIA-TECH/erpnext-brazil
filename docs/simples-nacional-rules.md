# Regras do Simples Nacional

O que o app aplica, conforme a Resolução CGSN 140/2018 com as alterações até a Resolução CGSN 198/2026. A redação que vale a partir de 01/01/2027 muda a RBT12 e as tabelas; o app usa a regra da data de cada mês. A aplicação a cada empresa é decisão do contador.

## O que conta como receita { #o-que-conta-como-receita }

| Situação                                                             | Como entra                                                                  |
| -------------------------------------------------------------------- | --------------------------------------------------------------------------- |
| Fatura de venda enviada                                              | Valor líquido dos itens, no mês da data da fatura                           |
| Rascunho, cancelada, de abertura, venda de ativo imobilizado         | Não entra                                                                   |
| Venda entre estabelecimentos da mesma raiz de CNPJ                   | Não entra, quando a fatura é de cliente interno                             |
| Devolução de item com **Manter estoque** desmarcado, como um serviço | Reduz o mês da fatura original                                              |
| Devolução de item de estoque                                         | Reduz o mês da devolução; o que passar da receita do mês reduz os seguintes |
| Devolução a partir de 2027 de venda feita até 2026                   | Reduz o mês da fatura original                                              |
| Serviço com tributação do ISS `Exportação de Serviço`                | Exportação                                                                  |
| Produto com endereço de entrega, ou de cobrança, em outro país       | Exportação                                                                  |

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

Os relatórios somam todos os estabelecimentos da raiz de CNPJ: o usuário precisa de acesso a todas essas empresas. Os avisos de limite chegam aos usuários com o papel Accounts Manager e acesso a todas elas. O Fator R aparece para quem lê o mês, e com ele e a receita é possível estimar a folha total.

## RBT12

A RBT12 é a receita bruta acumulada em 12 meses e decide a faixa de um mês, com uma RBT12 para o mercado interno e outra para a exportação.

| Mês                         | Receita somada                                                                                     |
| --------------------------- | -------------------------------------------------------------------------------------------------- |
| Até dezembro de 2026        | Os 12 meses anteriores. Para dezembro de 2026: de dezembro de 2025 a novembro de 2026              |
| A partir de janeiro de 2027 | Os 12 meses anteriores ao mês anterior. Para março de 2027: de fevereiro de 2026 a janeiro de 2027 |

No início de atividade, a receita é proporcional a 12 meses:

| Mês de atividade | Até 2026                        | A partir de 2027                       |
| ---------------- | ------------------------------- | -------------------------------------- |
| 1º               | Receita do próprio mês × 12     | Primeira faixa                         |
| 2º               | Média dos meses anteriores × 12 | Primeira faixa                         |
| 3º ao 12º        | Média dos meses anteriores × 12 | Média até o mês antes do anterior × 12 |
| 13º              | RBT12                           | Média até o mês antes do anterior × 12 |
| 14º em diante    | RBT12                           | RBT12                                  |

O início de atividade é a **Data de Fundação** (`date_of_establishment`) mais antiga entre as empresas da mesma raiz de CNPJ. Sem ela, a empresa é tratada como em atividade há mais de 13 meses.

## Alíquota efetiva

`(RBT12 × alíquota nominal − parcela a deduzir) ÷ RBT12`

Exemplo, no Anexo III: com RBT12 de R$ 600.000,00, a faixa é a 3ª, com 13,5% e R$ 17.640,00 a deduzir, e a alíquota efetiva é 10,56%. A parte do ISS, de 32,5%, dá 3,43%.

- **ISS máximo:** o ISS efetivo é limitado a 5% até 2028, 4,5% em 2029, 4% em 2030, 3,5% em 2031 e 3% em 2032. O excedente vai para os outros tributos, na proporção deles.
- **6ª faixa:** ICMS, ISS e, a partir de 2027, IBS seguem a 5ª faixa, porque saem do Simples acima do sublimite.

## Fator R

É a folha dividida pela receita dos mesmos meses da RBT12, somando mercado interno e exportação. Com 28% ou mais, os serviços sujeitos a ele ficam no Anexo III; abaixo disso, no V.

| Situação                                      | Fator R |
| --------------------------------------------- | ------- |
| Folha maior que zero e receita zero           | 28%     |
| Folha zero                                    | 1%      |
| Dois primeiros meses de atividade, desde 2027 | 28%     |

## ISS retido { #iss-retido }

Na retenção pelo cliente, a alíquota informada é a parte do ISS na alíquota efetiva, calculada com os 12 meses anteriores ao mês anterior ao da prestação, também até 2026. No mês de início de atividade e, a partir de 2027, no seguinte, é 2%. Quem retém e os demais casos estão nas [regras do ISS](iss-rules.md#retencao-no-simples-nacional).

## Sublimite e limite

Valem para a receita de janeiro a dezembro, com um limite para o mercado interno e outro, igual, para a exportação.

| Valor no ano               | O que acontece quando passa                              |
| -------------------------- | -------------------------------------------------------- |
| Sublimite: R$ 3.600.000,00 | O ISS, o ICMS e, a partir de 2027, o IBS saem do Simples |
| Limite: R$ 4.800.000,00    | A empresa sai do Simples                                 |

Até 20% acima, o efeito começa em janeiro do ano seguinte; mais que isso, no mês seguinte. No ano de início de atividade, os valores são R$ 300.000,00 e R$ 400.000,00 por mês de atividade, e o excesso de mais de 20% vale desde o início.

## Vendas à administração pública

A partir de 2027, o art. 25-A manda separar no PGDAS-D a receita de vendas à administração pública direta, autarquias e fundações públicas. Compras presenciais dispensadas de licitação não entram: o app não as identifica, então desconte-as da linha marcada.

## Tabelas

`BR Simples Nacional Table` tem, para cada anexo e vigência, as seis faixas com a alíquota nominal, a parcela a deduzir e a parte de cada tributo. São 35 tabelas: os cinco anexos em 2018–2026, 2027–2028, 2029, 2030, 2031, 2032 e 2033.

Elas são somente leitura. A instalação e todo `bench migrate` as igualam ao arquivo `brazil_compliance/data/simples_nacional_tables.json`. Uma mudança na lei exige uma versão nova do app.

## Fontes

- [Resolução CGSN 140/2018](https://normasinternet2.receita.fazenda.gov.br/#/consulta/externa/92278)
- [Resolução CGSN 190/2026](https://normasinternet2.receita.fazenda.gov.br/#/consulta/externa/152832), RBT12 e Fator R a partir de 2027
- [Resolução CGSN 196/2026](https://normasinternet2.receita.fazenda.gov.br/#/consulta/externa/154694), tabelas a partir de 2027
- [Resolução CGSN 198/2026](https://www.in.gov.br/web/dou/-/resolucao-cgsn-n-198-de-16-de-novembro-de-2026-746245817), limite do MEI a partir de 2027
- [Lei Complementar 123/2006](https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp123.htm)
