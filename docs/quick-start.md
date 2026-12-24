# Primeiros passos

Este guia cadastra uma empresa, um cliente e um serviço com os campos e as validações do app. Use um site de teste com o ERPNext configurado.

Os nomes de telas e campos nativos aparecem como no Frappe em inglês. Os campos do app aparecem em português quando o idioma do usuário é `pt-BR`; veja [rótulos e mensagens em inglês](troubleshooting.md#rotulos-e-mensagens-em-ingles).

## 1. Instale o app

Siga a [instalação](index.md#instalacao). A saída termina com o plano aplicado, sem violações:

```text
Plan: <n> to create, 0 to update, 0 unchanged, 0 violations.
```

## 2. Cadastre a empresa

Crie uma Company, ou abra a existente, com **Country** `Brazil`. O app escolhe a moeda, o plano de contas, as contas padrão e os feriados da empresa nova; veja [empresa](company.md).

| Campo                    | Exemplo                |
| ------------------------ | ---------------------- |
| Razão Social             | `Empresa Teste Ltda`   |
| Nome Fantasia            | `Empresa Teste`        |
| CPF/CNPJ                 | `11222333000181`       |
| Inscrição Municipal      | `1234567`              |
| CRT                      | `1 - Simples Nacional` |
| Código IBGE do Município | `3550308`              |

Ao salvar, o CNPJ é gravado formatado (`11.222.333/0001-81`) e o **Regime Tributário** é preenchido com `Simples Nacional`, conforme o CRT; veja [regime tributário](tax-regime.md). Um CNPJ com dígito verificador errado impede o salvamento com a mensagem "`<valor>` não é um CPF ou CNPJ válido". As regras estão em [CPF e CNPJ](tax-id.md).

## 3. Cadastre um cliente

1. Crie um Customer. No diálogo, escolha o tipo pessoa física (**Individual**) e o país `Brazil`, digite o CPF `52998224725` e o nome `Cliente Teste`. Salve.
1. No diálogo de endereço, digite o CEP `01310100` e clique em **Buscar CEP**. O logradouro, o bairro, o município e a UF são preenchidos. Complete o número e salve.

O CPF é gravado como `529.982.247-25` e o CEP como `01310-100`. O Customer é validado pelo país do seu endereço: com endereço fora do Brasil, o `tax_id` não é validado. Veja [clientes e fornecedores](customers-suppliers.md), [endereços](address.md) e [endereço do Customer](tax-id.md#endereco-do-customer).

## 4. Cadastre um serviço

Abra um Item com **Maintain Stock** desmarcado. Na aba **Tax**, a seção **Brasil** tem:

| Campo                          | Exemplo                                                     |
| ------------------------------ | ----------------------------------------------------------- |
| Código de Tributação Nacional  | busque `01.07` e escolha `01.07.01`                         |
| Anexo do Simples Nacional      | `Anexo III`                                                 |
| Código de Serviço (LC 116)     | `01.07`, preenchido pelo app                                |
| NBS                            | escolha uma das primeiras da lista, relacionadas ao serviço |
| Código de Tributação Municipal | `010701`                                                    |

O código de tributação municipal é definido por cada município. Todos os campos são opcionais. Com o código nacional, a fatura de venda calcula o ISS; veja [serviços](services.md) e [ISS na fatura](iss.md).

## 5. Prepare o Simples Nacional

Só para empresas do Simples Nacional:

1. No item **BR** da barra do ERPNext, abra **Simples Nacional** > **Meses** e clique em **Preencher Meses Anteriores**.
1. Digite a receita e a folha dos meses anteriores ao ERPNext e salve.

O registro de cada mês mostra a alíquota efetiva, e a fatura com ISS retido recebe a alíquota sozinha. Veja [Simples Nacional](simples-nacional.md).

## 6. Confira o site

```bash
bench --site <site> execute erpnext_brazil.provisioning.plan
```

```text
Plan: 0 to create, 0 to update, <n> unchanged, 0 violations.
```

Um site igual aos manifestos não tem nada a criar nem atualizar. Atualizações do app aplicam os campos no `bench migrate`; veja [provisionamento](provisioning.md).

<div class="admonition tip" markdown>
<p class="admonition-title">Continue daqui</p>

Para faturar serviços, [configure os impostos do ISS](iss-taxes.md) conforme o regime da empresa e veja como funciona o [ISS na fatura](iss.md).

</div>
