# Impressão da fatura de venda

O app traz o modelo de impressão **Fatura de Venda (Brasil)** (`BR Sales Invoice`) e o define como padrão da Fatura de Venda. É um documento comercial: não substitui a NF-e nem a NFS-e, e avisa isso no rodapé.

![Fatura impressa com ISS retido e valor por extenso](assets/screenshots/invoice-print.png){ .br-shot width="600" }

## Preparar

1. Envie o **Logotipo da Empresa** no cadastro da [empresa](company.md).
1. Confira o **Idioma de Impressão** do cliente: a fatura impressa segue o idioma dele. Se sair em inglês, corrija o cadastro ou escolha o idioma na tela de impressão.

O cabeçalho vem do cadastro da empresa. O modelo não usa o papel timbrado escolhido na impressão, para não repetir os dados.

## O que muda na impressão

- Sem retenção, as linhas de ISS se anulam e não aparecem nos totais: o cliente vê o ISS só na seção própria. Com retenção, a linha aparece e diminui o total.
- O total mantém os centavos: veja [arredondamento](company-defaults.md#arredondamento).
- Um imposto já incluído no preço do item é identificado como incluído.
- O valor devido sai na moeda da conta do cliente, que pode ser diferente da moeda da fatura.
- Uma devolução sai como nota de crédito, com o número da fatura original.
- As inscrições e a razão social são as do cadastro no momento da impressão; os endereços são os gravados na fatura.

## Trocar o modelo

O app só troca o padrão do ERPNext, `Sales Invoice Classic`, uma vez por site. Se você já escolheu outro modelo, ele é mantido. Para mudar depois, use **Personalizar Formulário** da Fatura de Venda, em **Formato de Impressão Padrão**.

Para alterar textos ou a disposição, duplique o modelo: as mudanças no original são desfeitas na atualização do app.

## Detalhes técnicos

Modelo em `brazil_compliance/brazil/print_format/br_sales_invoice/`; modelo padrão e valor por extenso em `brazil_compliance/printing.py`.
