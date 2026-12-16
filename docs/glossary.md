# Glossário

Termos brasileiros e o identificador usado no código. Use sempre o identificador da tabela. Registre o termo aqui antes de usá-lo no código.

Campos adicionados a DocTypes do Frappe ou do ERPNext levam o prefixo `br_` antes do identificador (`br_municipal_registration`). Campos nativos são usados sem prefixo.

| Termo                          | Identificador            | Significado                                                    |
| ------------------------------ | ------------------------ | -------------------------------------------------------------- |
| CPF                            | `tax_id` (nativo)        | Cadastro de Pessoas Físicas                                    |
| CNPJ                           | `tax_id` (nativo)        | Cadastro Nacional da Pessoa Jurídica, numérico ou alfanumérico |
| CEP                            | `pincode` (nativo)       | Código de Endereçamento Postal                                 |
| Inscrição Estadual             | `state_registration`     | Cadastro do contribuinte no estado                             |
| Inscrição Municipal            | `municipal_registration` | Cadastro do contribuinte no município                          |
| CRT                            | `crt`                    | Código de Regime Tributário                                    |
| Regime tributário              | `tax_regime`             | Simples Nacional, Lucro Presumido, Lucro Real                  |
| Simples Nacional               | `simples_nacional`       | Regime tributário simplificado                                 |
| Código IBGE do município       | `ibge_municipality_code` | Código de 7 dígitos do município                               |
| Número                         | `address_number`         | Número do endereço                                             |
| Bairro                         | `neighborhood`           | Bairro do endereço                                             |
| Código de serviço (LC 116)     | `service_code`           | Item da lista de serviços da Lei Complementar 116              |
| Código de tributação municipal | `municipal_tax_code`     | Código do serviço definido pelo município                      |
| ISS                            | `iss`                    | Imposto Sobre Serviços                                         |
| NFS-e                          | `nfse`                   | Nota Fiscal de Serviço eletrônica                              |
