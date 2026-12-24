# Endereços

Cadastro, validação e formatação dos endereços no Brasil e o modelo de endereço brasileiro.

## Cadastrar um endereço

O endereço é cadastrado em um diálogo, sem sair da página:

- depois de criar uma Company no Brasil, um Customer ou um Supplier;
- no botão **Endereço** da lista de endereços do cadastro;
- no botão **Editar** de cada endereço da lista.

O CEP vem primeiro. **Buscar CEP** preenche logradouro, bairro, município e UF no próprio diálogo e substitui o que havia neles; número e complemento ficam como estão. Confira e salve. **Cancelar** não cria o endereço e mantém o cadastro.

- O primeiro endereço vem marcado como preferencial de cobrança e de entrega, e vira o principal do cadastro.
- Ao marcar outro endereço como preferencial de cobrança, ele passa a ser o principal.
- O título é o nome do cadastro.
- Tornar um endereço o principal de um Customer ou Supplier valida o CPF ou CNPJ e a Inscrição Estadual dele. Se forem inválidos, o endereço fica salvo, mas não vira o principal: corrija o cadastro e use **Set as Primary** no menu do endereço.

O menu de cada endereço da lista é o nativo do Frappe: nele, **Editar** abre o formulário completo.

## Quando valida

Sem o código IBGE, o app o preenche pelo nome do município na UF, se ele constar no catálogo.

A validação roda ao salvar o Address quando **Country** é `Brazil`, também pela API REST e pela importação de dados. Campos vazios não são validados.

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

O setup wizard do ERPNext cria um Address Template `Brazil` genérico, sem número nem bairro. O app o substitui uma vez, na instalação ou na atualização. Um modelo alterado no site é mantido, e o `bench migrate` não reverte as mudanças.

## Detalhes técnicos

A validação roda no evento `validate`. Código em `erpnext_brazil/validators/address.py`, `erpnext_brazil/addresses.py` e, para o diálogo, `erpnext_brazil/public/js/address_quick_entry.js`. O modelo está em `erpnext_brazil/manifests/address_template.json`; a substituição do genérico, em `erpnext_brazil/site_defaults.py`.
