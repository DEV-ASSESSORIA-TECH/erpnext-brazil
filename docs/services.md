# Serviços

Classifique cada serviço uma vez, no Item, com os códigos oficiais da NFS-e. A fatura usa essa classificação para calcular o ISS.

## Classificar um serviço { #no-item }

1. Abra o Item com **Manter estoque** desmarcado e vá à aba **Imposto**, na seção **Brasil**.
1. Em **Código de Tributação Nacional**, busque pelo código (`01.07`) ou por parte da descrição. O **Código de Serviço (LC 116)** é preenchido.
1. No Simples Nacional, escolha o [anexo](simples-nacional.md#anexo-do-servico).
1. Escolha a **NBS**. As primeiras da lista são as relacionadas ao serviço.
1. Digite o **Código de Tributação Municipal**, definido pela prefeitura.
1. Salve.

![Códigos de um serviço preenchidos no Item](assets/screenshots/item-service-codes.png){ .br-shot width="438" }

Todos os campos são opcionais. Sem o código nacional, a fatura não calcula o ISS.

## Regras

- **LC 116:** segue sempre o código nacional, e limpar o código nacional o limpa. Um valor digitado num Item que ainda não tem código nacional é mantido até que um seja escolhido.
- **NBS:** qualquer uma é aceita. A relação com a LC 116 só ordena a busca, porque vem de uma tabela que o portal da NFS-e publica sem regra de validação.
- **Local do ISS:** o código nacional define [onde o ISS é devido](service-tables.md#local-em-que-o-iss-e-devido){ #local-em-que-o-iss-e-devido }.
- **Variantes:** o ERPNext copia do modelo só os campos listados em **Configurações da Variante de Item**. Inclua os campos ali para que as variantes os recebam.
- **API e importação:** use o código sem pontos, como `010101` no código nacional e `115021000` na NBS. Um código que não existe na [tabela](service-tables.md) é recusado.

## Detalhes técnicos

Os identificadores estão em [campos customizados](custom-fields.md). Código em `brazil_compliance/services.py`.
