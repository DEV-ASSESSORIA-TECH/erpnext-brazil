# Alíquotas de ISS

A tabela **Alíquota de ISS** (`BR ISS Rate`) guarda a alíquota de cada serviço em cada município, com a validade. A [fatura de venda](iss.md#na-fatura-de-venda) usa a alíquota vigente na data da emissão.

O app não traz alíquotas: elas mudam com a lei de cada município. Você importa o arquivo oficial ou cadastra à mão.

## Importar do portal da NFS-e

A importação começa em um diálogo, aberto por **Importar do Portal da NFS-e**, na lista **Alíquota de ISS**, ou por **Adicionar**, na lista **Importação de Alíquotas de ISS**:

1. Abra a [página de alíquotas do portal](https://www.gov.br/nfse/pt-br/biblioteca/aliquotas), cujo link está no diálogo, baixe o arquivo ZIP e extraia.
1. Escolha o CSV do estado, do seu dispositivo ou da biblioteca, e clique em **Enviar Arquivo**. O app confere o formato e identifica a UF.
1. Confira os municípios. O app sugere os das suas empresas e os dos endereços dos seus clientes naquele estado. Para trazer o estado inteiro, marque **Todos os Municípios do Arquivo**.
1. Clique em **Importar**. O registro da importação abre com o resultado.

O arquivo enviado pelo diálogo é sempre privado. Um arquivo da biblioteca mantém a visibilidade que já tem.

Até 20 municípios, a importação termina na hora. Com mais, ela roda em segundo plano: você pode sair da página, que se atualiza sozinha quando a importação terminar.

Cada importação fica registrada em **Importação de Alíquotas de ISS**, com o arquivo, os municípios e o resultado. Se a fila perder uma delas, abra o registro e clique em **Tentar de Novo**; enquanto ela estiver rodando, o app recusa.

O resultado traz as linhas importadas, as recusadas por motivo e os municípios escolhidos que não estão no arquivo. O detalhe das recusadas vem em páginas de 10 linhas e guarda as 1.000 primeiras.

São recusadas as linhas sem alíquota, com alíquota fora dos limites, com data inválida, com o fim antes do início, com código fora da [lista nacional](services.md#tabelas) ou com início repetido para o mesmo serviço.

Se todas as linhas de um município forem recusadas, ele aparece à parte e mantém as alíquotas que tinha.

Os períodos encerrados também são importados, para faturas com data anterior.

<div class="admonition warning" markdown>
<p class="admonition-title">Nem todo município está no arquivo</p>

Na edição de 03/09/2026 faltam 230 municípios, entre eles São Paulo, Rio de Janeiro, Belo Horizonte, Brasília, Fortaleza e Recife. Cadastre à mão as alíquotas dos serviços que você presta neles. O Distrito Federal não tem arquivo.

</div>

### Importar de novo

Uma nova importação substitui só as alíquotas importadas dos municípios escolhidos que têm linhas aceitas no arquivo. As manuais, as de outros municípios e as dos municípios sem linhas aceitas ficam como estão.

O maior arquivo tem 23,4 MB. O limite de envio do Frappe é 25 MB, a menos que **Max File Size** tenha sido reduzido em System Settings.

## Cadastrar à mão

Na lista **Alíquota de ISS**, clique em **Adicionar**. No diálogo, informe o município, o código de tributação nacional, a alíquota e o início da validade. Deixe **Válido Até** vazio enquanto ela valer.

- A alíquota fica entre 2% e 5%. Os itens 07.02, 07.05 e 16.01 da LC 116 podem ficar abaixo de 2%.
- Duas alíquotas manuais do mesmo município e serviço não podem ter períodos sobrepostos: encerre a antiga antes de criar a nova.
- Editar uma alíquota importada a torna manual.

## Qual alíquota vale

Entre as que valem na data:

1. a manual prevalece sobre a importada;
1. entre importadas com períodos sobrepostos, prevalece a de início mais recente.

Integrações obtêm a alíquota vigente por uma [função Python](integrations.md#aliquota-de-iss).

## Permissões

System Manager e Accounts Manager importam e editam. Accounts User e Auditor consultam. A fatura usa a alíquota mesmo que o usuário não tenha acesso à tabela.
