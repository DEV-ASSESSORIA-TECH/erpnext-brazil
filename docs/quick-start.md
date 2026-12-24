# Primeiros passos

Este roteiro vai da instalação à fatura impressa, com uma empresa fictícia do Simples Nacional que presta serviços de suporte. Use um site de teste com o ERPNext em português.

Se os rótulos aparecerem em inglês, veja [como corrigir](troubleshooting.md#rotulos-e-mensagens-em-ingles).

## 1. Instale o app

Siga a [instalação](index.md#instalacao). A saída termina com o plano aplicado, sem violações:

```text
Plan: <n> to create, 0 to update, 0 unchanged, 0 violations.
```

## 2. Crie a empresa

Crie uma **Empresa** com os dados abaixo. Com uma empresa real, **Buscar CNPJ** preenche a maior parte.

| Campo                    | Valor                        |
| ------------------------ | ---------------------------- |
| CPF/CNPJ                 | `HR.ZTE.C01/0001-01`         |
| Empresa e abreviação     | `Horizonte Tecnologia`, `HT` |
| Razão Social             | `Horizonte Tecnologia Ltda`  |
| Data de Fundação         | `10/03/2015`                 |
| Código IBGE do Município | `3550308`                    |
| Inscrição Municipal      | `1234567`                    |
| CRT                      | `1 - Simples Nacional`       |

![Formulário de criação da empresa preenchido](assets/screenshots/company-creation.png){ .br-shot width="700" }

Salve. No diálogo de endereço, digite o CEP `01310100`, clique em **Buscar CEP**, informe o número `1000` e salve.

O app já escolheu o plano de contas brasileiro, as contas padrão, os modelos de ISS e os feriados nacionais. Veja [empresa](company.md).

## 3. Crie o cliente

1. Em **Cliente**, clique em **Adicionar Cliente**, digite o CNPJ `33000167000101` e clique em **Buscar CNPJ**.
1. Troque o nome para `Petrobras` e salve.
1. Confira o endereço encontrado e salve.

![Diálogo Novo Cliente preenchido pela busca do CNPJ](assets/screenshots/customer-creation.png){ .br-shot width="575" }

O CNPJ foi validado e formatado, e os CNAEs e a situação cadastral ficaram gravados. Veja [clientes e fornecedores](customers-suppliers.md).

## 4. Classifique o serviço

Crie o Item `Suporte`, com **Manter estoque** desmarcado. Na aba **Imposto**, busque o código nacional `01.07.01` e escolha o `Anexo III`.

![Códigos de um serviço preenchidos no Item](assets/screenshots/item-service-codes.png){ .br-shot width="438" }

Veja [serviços](services.md).

## 5. Informe os meses anteriores

Em **BR** > **Simples Nacional** > **Meses**, clique em **Preencher Meses Anteriores**. Escolha a empresa, digite `50000` de receita e `15000` de folha em cada mês e salve.

![Diálogo para preencher a receita e a folha dos meses anteriores](assets/screenshots/simples-previous-months.png){ .br-shot width="700" }

Com essa receita, o app chega à alíquota efetiva e ao ISS do mês. Veja [Simples Nacional](simples-nacional.md).

## 6. Fature com ISS retido

1. Crie uma **Fatura de Venda** da `Horizonte Tecnologia` para a `Petrobras`, com 1 `Suporte` de R$ 1.000,00.
1. No modelo de impostos, escolha `ISS Retido pelo Cliente`.
1. Na seção **ISS**, marque **ISS Retido pelo Cliente** e salve.

![Fatura com ISS retido: a linha de imposto acompanha a alíquota calculada](assets/screenshots/invoice-iss-withheld.png){ .br-shot width="700" }

O modelo tinha 5%, e o app o corrigiu para os 3,43% calculados: o cliente retém R$ 34,30 e paga R$ 965,70. Veja [ISS na fatura](iss.md).

## 7. Imprima

Clique em **Submeter** e abra a impressão. O modelo brasileiro já é o padrão.

![Fatura impressa com ISS retido e valor por extenso](assets/screenshots/invoice-print.png){ .br-shot width="600" }

<div class="admonition tip" markdown>
<p class="admonition-title">Agora na sua empresa</p>

- **Simples Nacional:** confirme o [anexo de cada serviço](simples-nacional.md#anexo-do-servico) com o contador e preencha os meses reais.
- **Regime normal:** importe as [alíquotas de ISS](iss-rates.md) e ajuste a taxa dos [modelos de impostos](iss-taxes.md).
- **Quem administra o site:** veja [como os campos são atualizados](provisioning.md).

</div>
