# Alíquotas de ISS

A fatura usa a alíquota do serviço no município, vigente na data da emissão. O app não traz alíquotas, porque elas mudam com a lei de cada município: importe o arquivo oficial ou cadastre à mão.

No Simples Nacional com CRT 1, você não precisa delas; veja [ISS retido na fatura](simples-nacional.md#iss-retido-na-fatura).

## Importar do portal da NFS-e

1. Em **BR** > **ISS** > **Alíquota de ISS**, clique em **Importar do Portal da NFS-e**.
1. Baixe o ZIP na [página de alíquotas do portal](https://www.gov.br/nfse/pt-br/biblioteca/aliquotas), extraia e envie o CSV do estado.
1. Confira os municípios. O app sugere os das suas empresas e os dos seus clientes naquele estado.
1. Clique em **Importar**. O registro que abre mostra o que entrou e o que foi recusado.

![Municípios sugeridos na importação das alíquotas](assets/screenshots/iss-rate-import-municipalities.png){ .br-shot width="575" }

<div class="admonition warning" markdown>
<p class="admonition-title">Nem todo município está no arquivo</p>

Na edição de 03/09/2026 faltam 230 municípios, entre eles São Paulo, Rio de Janeiro, Belo Horizonte, Brasília, Fortaleza e Recife. Cadastre à mão as alíquotas dos serviços que você presta neles. O Distrito Federal não tem arquivo.

</div>

Até 20 municípios, a importação termina na hora. Com mais, ela roda em segundo plano, e você pode sair da página. Se a fila perder uma importação, abra o registro e clique em **Tentar de Novo**.

## Cadastrar à mão

Na lista **Alíquota de ISS**, clique em **Adicionar**. Deixe **Válido Até** vazio enquanto a alíquota valer.

![Diálogo de cadastro de uma alíquota](assets/screenshots/iss-rate-creation.png){ .br-shot width="575" }

Quando a alíquota mudar, encerre a antiga antes de criar a nova: duas alíquotas manuais do mesmo município e serviço não podem ter períodos sobrepostos.

## Regras

### Qual alíquota vale

Entre as que valem na data:

1. a manual prevalece sobre a importada;
1. entre importadas com períodos sobrepostos, prevalece a de início mais recente.

Editar uma alíquota importada a torna manual.

### Limites

A alíquota fica entre 2% e 5%. Os itens 07.02, 07.05 e 16.01 da LC 116 podem ficar abaixo de 2%.

### Linhas recusadas

- São recusadas as linhas sem alíquota, com alíquota fora dos limites, com data inválida, com o fim antes do início, com código fora da [lista nacional](service-tables.md) ou com início repetido para o mesmo serviço.
- O registro da importação guarda o detalhe das 1.000 primeiras.
- Se todas as linhas de um município forem recusadas, ele aparece à parte e mantém as alíquotas que tinha.
- Os períodos encerrados também são importados, para faturas com data anterior.

### Importar de novo

Uma nova importação substitui só as alíquotas importadas dos municípios escolhidos que têm linhas aceitas no arquivo. As manuais e as dos outros municípios ficam como estão.

### Arquivo

O arquivo enviado pelo diálogo é sempre privado. Um arquivo da biblioteca mantém a visibilidade que já tem. O maior tem 23,4 MB; o limite de envio do Frappe é 25 MB, a menos que **Max File Size** tenha sido reduzido nas configurações do sistema.

### Permissões

System Manager e Accounts Manager importam e editam. Accounts User e Auditor consultam. A fatura usa a alíquota mesmo que o usuário não tenha acesso à tabela.

## Detalhes técnicos

A tabela é o DocType `BR ISS Rate`. Integrações obtêm a alíquota vigente por uma [função Python](integrations.md#aliquota-de-iss). Código em `brazil_compliance/iss_rates.py`.
