# Campos customizados

Campos criados pelos manifestos em `erpnext_brazil/manifests/`. Os manifestos também criam o [modelo de endereço](address.md#modelo-de-endereco) `Brazil`. A instalação e todo `bench migrate` os aplicam com a política `managed`; veja [provisionamento](provisioning.md).

| DocType            | Campo                             | Tipo                         | Rótulo                            | Posição                                            |
| ------------------ | --------------------------------- | ---------------------------- | --------------------------------- | -------------------------------------------------- |
| Company            | `br_lookup_cnpj`                  | Button                       | Buscar CNPJ                       | após `tax_id`                                      |
| Company            | `br_legal_name`                   | Data                         | Razão Social                      | início da segunda coluna                           |
| Company            | `br_trade_name`                   | Data                         | Nome Fantasia                     | após `br_legal_name`                               |
| Company            | `br_state_registration`           | Data                         | Inscrição Estadual                | após `br_ibge_municipality_code`                   |
| Company            | `br_taxpayer_indicator`           | Select                       | Indicador de Contribuinte do ICMS | segunda coluna de Cadastro Fiscal                  |
| Company            | `br_municipal_registration`       | Data                         | Inscrição Municipal               | após `br_taxpayer_indicator`                       |
| Company            | `br_crt`                          | Select                       | CRT                               | seção Tributação                                   |
| Company            | `br_tax_regime`                   | Select                       | Regime Tributário                 | após `br_crt`                                      |
| Company            | `br_ibge_municipality_code`       | Data (7)                     | Código IBGE do Município          | seção Cadastro Fiscal                              |
| Company            | `br_special_tax_regime`           | Select                       | Regime Especial de Tributação     | segunda coluna de Tributação                       |
| Company            | `br_main_cnae`                    | Link (`BR CNAE`)             | CNAE Principal                    | seção Atividades Econômicas                        |
| Company            | `br_secondary_cnaes`              | Table MultiSelect            | CNAEs Secundários                 | segunda coluna de Atividades Econômicas            |
| Company            | `br_lookup_source`                | Data                         | Origem da Consulta                | após `br_lookup_cnpj`; só leitura                  |
| Company            | `br_lookup_date`                  | Datetime                     | Data da Consulta                  | após `br_lookup_source`; só leitura                |
| Company            | `br_iss_expense_account`          | Link (`Account`)             | Conta de ISS sobre Serviços       | aba Accounts, seção Contas de ISS                  |
| Company            | `br_iss_payable_account`          | Link (`Account`)             | Conta de ISS a Recolher           | após `br_iss_expense_account`                      |
| Address            | `br_address_number`               | Data                         | Número                            | após `address_line1`                               |
| Address            | `br_neighborhood`                 | Data                         | Bairro                            | após `br_address_number`                           |
| Address            | `br_ibge_municipality_code`       | Data (7)                     | Código IBGE do Município          | após `city`                                        |
| Address            | `br_lookup_source`                | Data                         | Origem da Consulta                | após `pincode`; só leitura                         |
| Address            | `br_lookup_date`                  | Datetime                     | Data da Consulta                  | após `br_lookup_source`; só leitura                |
| Item               | `br_section`                      | Section Break                | Brasil                            | aba Tax, após `taxes`                              |
| Item               | `br_national_service`             | Link (`BR National Service`) | Código de Tributação Nacional     | após `br_section`                                  |
| Item               | `br_service_code`                 | Data                         | Código de Serviço (LC 116)        | após `br_national_service`; só leitura             |
| Item               | `br_nbs`                          | Link (`BR NBS`)              | NBS                               | após `br_service_code`                             |
| Item               | `br_municipal_tax_code`           | Data                         | Código de Tributação Municipal    | após `br_nbs`                                      |
| Customer           | `br_legal_name`                   | Data                         | Razão Social                      | após `customer_name`                               |
| Customer           | `br_trade_name`                   | Data                         | Nome Fantasia                     | após `br_legal_name`                               |
| Customer           | `br_state_registration`           | Data                         | Inscrição Estadual                | após `tax_id`                                      |
| Customer           | `br_taxpayer_indicator`           | Select                       | Indicador de Contribuinte do ICMS | após `br_state_registration`                       |
| Customer           | `br_municipal_registration`       | Data                         | Inscrição Municipal               | após `br_taxpayer_indicator`                       |
| Customer           | `br_fiscal_email`                 | Data (Email)                 | E-mail para Documentos Fiscais    | após `br_municipal_registration`                   |
| Customer           | `br_main_cnae`                    | Link (`BR CNAE`)             | CNAE Principal                    | após `br_fiscal_email`                             |
| Customer           | `br_secondary_cnaes`              | Table MultiSelect            | CNAEs Secundários                 | após `br_main_cnae`                                |
| Customer           | `br_establishment_type`           | Select                       | Tipo de Estabelecimento           | após `br_secondary_cnaes`                          |
| Customer           | `br_head_office`                  | Link (`Customer`)            | Matriz                            | após `br_establishment_type`                       |
| Customer           | `br_opening_date`                 | Date                         | Data de Abertura                  | após `br_head_office`                              |
| Customer           | `br_registration_status`          | Select                       | Situação Cadastral                | após `br_opening_date`                             |
| Customer           | `br_registration_status_date`     | Date                         | Data da Situação Cadastral        | após `br_registration_status`                      |
| Customer           | `br_lookup_source`                | Data                         | Origem da Consulta                | após `br_registration_status_date`; só leitura     |
| Customer           | `br_lookup_date`                  | Datetime                     | Data da Consulta                  | após `br_lookup_source`; só leitura                |
| Supplier           | `br_legal_name`                   | Data                         | Razão Social                      | após `supplier_name`                               |
| Supplier           | `br_trade_name`                   | Data                         | Nome Fantasia                     | após `br_legal_name`                               |
| Supplier           | `br_state_registration`           | Data                         | Inscrição Estadual                | após `tax_id`                                      |
| Supplier           | `br_taxpayer_indicator`           | Select                       | Indicador de Contribuinte do ICMS | após `br_state_registration`                       |
| Supplier           | `br_municipal_registration`       | Data                         | Inscrição Municipal               | após `br_taxpayer_indicator`                       |
| Supplier           | `br_fiscal_email`                 | Data (Email)                 | E-mail para Documentos Fiscais    | após `br_municipal_registration`                   |
| Supplier           | `br_simples_nacional_option`      | Select                       | Opção pelo Simples Nacional       | após `br_fiscal_email`                             |
| Supplier           | `br_main_cnae`                    | Link (`BR CNAE`)             | CNAE Principal                    | após `br_simples_nacional_option`                  |
| Supplier           | `br_secondary_cnaes`              | Table MultiSelect            | CNAEs Secundários                 | após `br_main_cnae`                                |
| Supplier           | `br_lookup_source`                | Data                         | Origem da Consulta                | após `br_secondary_cnaes`; só leitura              |
| Supplier           | `br_lookup_date`                  | Datetime                     | Data da Consulta                  | após `br_lookup_source`; só leitura                |
| Sales Invoice      | `br_iss_section`                  | Section Break                | ISS                               | após `total_taxes_and_charges`                     |
| Sales Invoice      | `br_iss_taxation`                 | Select                       | Tributação do ISS                 | após `br_iss_section`                              |
| Sales Invoice      | `br_service_municipality`         | Link (`BR Municipality`)     | Município da Prestação            | após `br_iss_taxation`                             |
| Sales Invoice      | `br_default_service_municipality` | Link (`BR Municipality`)     | Município Padrão da Prestação     | após `br_service_municipality`; oculto             |
| Sales Invoice      | `br_iss_municipality`             | Link (`BR Municipality`)     | ISS Devido em                     | após `br_default_service_municipality`; só leitura |
| Sales Invoice      | `br_iss_suspension`               | Select                       | ISS Suspenso por                  | após `br_iss_municipality`                         |
| Sales Invoice      | `br_iss_suspension_process`       | Data (30)                    | Número do Processo de Suspensão   | após `br_iss_suspension`                           |
| Sales Invoice      | `br_iss_column`                   | Column Break                 | —                                 | após `br_iss_suspension_process`                   |
| Sales Invoice      | `br_iss_withheld`                 | Check                        | ISS Retido pelo Cliente           | após `br_iss_column`                               |
| Sales Invoice      | `br_iss_rate`                     | Percent                      | Alíquota do ISS                   | após `br_iss_withheld`                             |
| Sales Invoice      | `br_iss_rate_from_table`          | Check                        | Alíquota do ISS Vem da Tabela     | após `br_iss_rate`; oculto                         |
| Sales Invoice      | `br_iss_base`                     | Currency                     | Base do ISS (Moeda da Empresa)    | após `br_iss_rate_from_table`; só leitura          |
| Sales Invoice      | `br_iss_amount`                   | Currency                     | Valor do ISS (Moeda da Empresa)   | após `br_iss_base`; só leitura                     |
| Sales Invoice Item | `br_national_service`             | Link (`BR National Service`) | Código de Tributação Nacional     | após `item_tax_template`; vem do Item; só leitura  |

- Em Company, Address e Supplier, os campos aparecem só quando o país é Brazil. A origem e a data da consulta aparecem em qualquer registro que as tenha. O Customer não tem país próprio: seus campos não dependem do país.
- Em Customer e Supplier, o nome fantasia não aparece quando o tipo é Individual; veja [nomes](names.md).
- Opções de CRT: 1 - Simples Nacional; 2 - Simples Nacional - excesso de sublimite de receita bruta; 3 - Regime Normal; 4 - Simples Nacional - Microempreendedor Individual (MEI).
- Opções de regime tributário: Simples Nacional, Lucro Presumido, Lucro Real. O regime é preenchido pelo CRT nos casos do Simples Nacional e obrigatório com o CRT 3; veja [regime tributário](tax-regime.md).
- Opções de regime especial de tributação: Cooperativa, Estimativa, Microempresa Municipal, Notário ou Registrador, Profissional Autônomo, Sociedade de Profissionais.
- Opções de opção pelo Simples Nacional: Não optante, ME/EPP, MEI.
- O indicador de contribuinte usa os códigos `1`, `2` e `9`; veja [Inscrição Estadual](state-registration.md).
- O e-mail para documentos fiscais é validado como endereço de e-mail.
- No Item, os campos aparecem só quando **Maintain Stock** está desmarcado; veja [serviços](services.md).
- Na Sales Invoice, a seção ISS aparece só quando um item tem código de tributação nacional; veja [ISS](iss.md#na-fatura-de-venda).
- Os dados do cartão CNPJ aparecem só com um CNPJ em **Tax ID**; veja [cartão CNPJ](cnpj-registration.md).
- Os CNAEs vêm da tabela do IBGE; veja [CNAE](cnae.md).
- UF, CEP e código IBGE do endereço são validados; veja [endereços](address.md). A data de início de atividade usa o campo nativo `date_of_establishment` da Company.
- CPF, CNPJ e CEP usam os campos nativos `tax_id` e `pincode`.

## Alterações pela interface

| Onde a alteração é feita                  | Efeito                                                                                                                                                                                          |
| ----------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Customize Form                            | Grava um Property Setter, que prevalece sobre o Custom Field. O `bench migrate` não o reverte.                                                                                                  |
| Registro Custom Field (formulário ou API) | Atributos declarados no manifesto (rótulo, tipo, opções, posição, condição de exibição, ...) voltam ao valor do manifesto no próximo `bench migrate`. Atributos não declarados são preservados. |

Para ajustar um campo num site, como torná-lo obrigatório, use o Customize Form. Para mudar o campo em todos os sites, altere o manifesto.
