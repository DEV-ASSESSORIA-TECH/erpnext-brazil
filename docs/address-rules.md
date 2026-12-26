# Regras de endereço

O que o app confere num endereço do Brasil e como ele é impresso. O cadastro está em [endereços](address.md).

## Quando valida

A validação roda ao salvar o Address quando **País** é `Brasil`, também pela API REST e pela importação de dados, onde o valor de `country` é `Brazil`. Campos vazios não são validados. Sem o código IBGE, o app o preenche pelo nome do município na UF, se ele constar no catálogo.

| Campo                    | Identificador               | Regra                                                                                                                                                   | Digitado     | Gravado     |
| ------------------------ | --------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------ | ----------- |
| Estado                   | `state` (nativo)            | Sigla ou nome de uma das 27 UFs, com ou sem acento, em qualquer caixa. Grava a sigla.                                                                   | `são paulo`  | `SP`        |
| CEP                      | `pincode` (nativo)          | CEP com 8 dígitos. Pontos, hífens e espaços são ignorados. Grava `00000-000`.                                                                           | `01.310-100` | `01310-100` |
| Código IBGE do Município | `br_ibge_municipality_code` | Código de 7 dígitos existente no catálogo; com a UF preenchida, deve pertencer a ela. Se a cidade também estiver preenchida, deve corresponder ao nome. | `355.030-8`  | `3550308`   |

O código IBGE da Company também precisa existir no catálogo, sem conferência de UF ou cidade: a Company não tem esses campos. Campos vazios continuam permitidos. A origem e atualização do catálogo estão em [Municípios IBGE](municipalities.md).

| Mensagem                                                                | Causa                                                   |
| ----------------------------------------------------------------------- | ------------------------------------------------------- |
| "`<valor>` não é uma UF brasileira"                                     | Nem sigla nem nome de UF.                               |
| "`<valor>` não é um CEP válido: o CEP tem 8 dígitos"                    | CEP com mais ou menos de 8 dígitos, ou com letras.      |
| "`<valor>` não é um código IBGE de município válido"                    | Sem 7 dígitos, ou os 2 primeiros não são de nenhuma UF. |
| "O código IBGE de município `<código>` não existe no catálogo"          | Código com formato válido que não consta no snapshot.   |
| "O código IBGE de município `<código>` pertence a `<UF>`, não a `<UF>`" | O código é de outra UF.                                 |
| "A cidade `<valor>` não corresponde ao município IBGE `<município>`"    | O nome da cidade não corresponde ao código informado.   |

## Modelo de endereço

A instalação cria o Address Template `Brazil`, usado para exibir e imprimir endereços no Brasil:

```text
Avenida Paulista, 1000 - Conjunto 12
Bela Vista
São Paulo - SP
CEP 01310-100

Telefone: +55 11 3000-0000
E-mail: contato@exemplo.com.br
```

Logradouro (`address_line1`), número (`br_address_number`) e complemento (`address_line2`) ficam na primeira linha; depois vêm bairro, cidade e UF, CEP, telefone e e-mail. Linhas sem valor são omitidas.

O setup wizard do ERPNext cria um Address Template `Brazil` genérico, sem número nem bairro. O app o substitui uma vez, na instalação ou na atualização. Um modelo alterado no site é mantido, e o `bench migrate` não reverte as mudanças.

## Detalhes técnicos

A validação roda no evento `validate`. Código em `brazil_compliance/validators/address.py`, `brazil_compliance/addresses.py` e, para o diálogo, `brazil_compliance/public/js/address_quick_entry.js`. O modelo está em `brazil_compliance/manifests/address_template.json`; a substituição do genérico, em `brazil_compliance/site_defaults.py`.
