# Impressão da fatura de venda

O app traz o modelo de impressão **Fatura de Venda (Brasil)** (`BR Sales Invoice`) e o define como padrão da Sales Invoice. É um documento comercial: não substitui a NF-e nem a NFS-e, e avisa isso no rodapé.

## O que aparece

| Parte     | Conteúdo                                                                                                                  |
| --------- | ------------------------------------------------------------------------------------------------------------------------- |
| Empresa   | Logotipo, [razão social](names.md#razao-social), nome fantasia, CNPJ, Inscrição Estadual e Municipal e endereço da fatura |
| Cliente   | Razão social ou nome, CPF ou CNPJ, inscrições, endereço da fatura e pedido de compra                                      |
| Itens     | Nome, descrição, quantidade, preço unitário e valor                                                                       |
| Totais    | Desconto, impostos, total e valor por extenso em reais; o valor devido, quando a fatura já foi paga em parte              |
| ISS       | Município, tributação, alíquota, valor, retenção e código de tributação nacional, quando a fatura tem [ISS](iss.md)       |
| Condições | Parcelas, quando há mais de uma, e os termos da fatura                                                                    |

- Sem retenção, as linhas de ISS se anulam e não aparecem nos totais: o cliente vê o ISS só na seção própria. Com retenção, a linha aparece e diminui o total.
- O total mantém os centavos: veja [arredondamento](company.md#arredondamento).
- Um imposto já incluído no preço do item é identificado como incluído.
- O valor devido sai na moeda da conta do cliente, que pode ser diferente da moeda da fatura.
- Uma devolução sai como nota de crédito, com o número da fatura original.
- As inscrições e a razão social são as do cadastro no momento da impressão; os endereços são os gravados na fatura.

## Idioma

A impressão usa o idioma da fatura, que vem do campo **Print Language** do Customer. Se sair em inglês, corrija o campo no cliente ou escolha o idioma na tela de impressão.

## Cabeçalho e logotipo

O cabeçalho vem do cadastro da empresa. Envie o logotipo em **Company Logo**, na Company. O modelo não usa o Letter Head escolhido na impressão, para não repetir os dados da empresa.

## Trocar o modelo

O app só troca o padrão do ERPNext, `Sales Invoice Classic`, uma vez por site. Se você já escolheu outro modelo, ele é mantido. Para mudar depois, use **Personalizar Formulário** da Sales Invoice, em **Default Print Format**.

Para alterar textos ou a disposição, duplique o modelo: as mudanças no original são desfeitas na atualização do app.

## Detalhes técnicos

Modelo em `erpnext_brazil/brazil/print_format/br_sales_invoice/`; modelo padrão e valor por extenso em `erpnext_brazil/printing.py`.
