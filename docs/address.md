# Endereços

Validação e formatação dos endereços no Brasil e o modelo de endereço brasileiro. Código em `erpnext_brazil/validators/address.py`.

## Quando valida

A validação roda no evento `validate` do Address quando **Country** é `Brazil`, também pela API REST e pela importação de dados. Campos vazios não são validados.

| Campo                    | Identificador               | Regra                                                                                                                                               | Digitado     | Gravado     |
| ------------------------ | --------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------- | ------------ | ----------- |
| State                    | `state` (nativo)            | Sigla ou nome de uma das 27 UFs, com ou sem acento, em qualquer caixa. Grava a sigla.                                                               | `são paulo`  | `SP`        |
| Postal Code              | `pincode` (nativo)          | CEP com 8 dígitos. Pontos, hífens e espaços são ignorados. Grava `00000-000`.                                                                       | `01.310-100` | `01310-100` |
| Código IBGE do Município | `br_ibge_municipality_code` | Código de 7 dígitos existente no catálogo; com a UF preenchida, deve pertencer a ela. Se City também estiver preenchida, deve corresponder ao nome. | `355.030-8`  | `3550308`   |

O código IBGE da Company também precisa existir no catálogo, sem conferência de UF ou cidade: a Company não tem esses campos. Campos vazios continuam permitidos. A origem e atualização do catálogo estão em [Municípios IBGE](municipalities.md).

| Mensagem                                                                | Causa                                                   |
| ----------------------------------------------------------------------- | ------------------------------------------------------- |
| "`<valor>` não é uma UF brasileira"                                     | Nem sigla nem nome de UF.                               |
| "`<valor>` não é um CEP válido: o CEP tem 8 dígitos"                    | CEP com mais ou menos de 8 dígitos, ou com letras.      |
| "`<valor>` não é um código IBGE de município válido"                    | Sem 7 dígitos, ou os 2 primeiros não são de nenhuma UF. |
| "O código IBGE de município `<código>` não existe no catálogo"          | Código com formato válido que não consta no snapshot.   |
| "O código IBGE de município `<código>` pertence a `<UF>`, não a `<UF>`" | O código é de outra UF.                                 |
| "A cidade `<valor>` não corresponde ao município IBGE `<município>`"    | O nome da cidade não corresponde ao código informado.   |

O telefone segue as regras de [telefones](phone.md). O botão **Buscar CEP** preenche o endereço a partir do CEP; veja [consultas cadastrais](lookups.md).

## Modelo de endereço

A instalação cria o Address Template `Brazil`, usado para exibir e imprimir endereços no Brasil:

```text
Avenida Paulista, 1000 - Conjunto 12
Bela Vista
São Paulo - SP
CEP 01310-100

Phone: +55 11 3000-0000
Email: contato@exemplo.com.br
```

Logradouro (`address_line1`), número (`br_address_number`) e complemento (`address_line2`) ficam na primeira linha; depois vêm bairro, cidade e UF, CEP, telefone e e-mail. Linhas sem valor são omitidas.

O modelo é criado com a política `default` do [provisionamento](provisioning.md): um site que já tem um Address Template `Brazil` mantém o seu, e alterações feitas no site não são revertidas pelo `bench migrate`.
