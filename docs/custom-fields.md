# Campos customizados

Campos que o app acrescenta aos DocTypes do ERPNext, para consulta em integrações, relatórios e importação de dados. CPF, CNPJ e CEP usam os campos nativos `tax_id` e `pincode`.

[Company](#company) · [Customer](#customer) · [Supplier](#supplier) · [Address](#address) · [Item](#item) · [Sales Invoice](#sales-invoice) · [Sales Invoice Item](#sales-invoice-item)

Valem para todos os cadastros que os têm:

- A origem e a data da consulta aparecem em qualquer registro que as tenha, de qualquer país.
- O indicador de contribuinte grava o nome da opção, e não o código fiscal; veja [Inscrição Estadual](state-registration.md#indicador-de-contribuinte).
- O e-mail para documentos fiscais é validado como endereço de e-mail.
- Os CNAEs vêm da tabela do IBGE; veja [CNAE](cnae.md).
- As seções e colunas que só organizam os formulários de Company, Customer e Supplier não estão listadas.

## Company

| Campo                       | Tipo              | Rótulo                            | Posição                             |
| --------------------------- | ----------------- | --------------------------------- | ----------------------------------- |
| `br_lookup_cnpj`            | Button            | Buscar CNPJ                       | após `tax_id`                       |
| `br_legal_name`             | Data              | Razão Social                      | início da segunda coluna            |
| `br_trade_name`             | Data              | Nome Fantasia                     | após `br_legal_name`                |
| `br_state_registration`     | Data              | Inscrição Estadual                | após `br_ibge_municipality_code`    |
| `br_taxpayer_indicator`     | Select            | Indicador de Contribuinte do ICMS | segunda coluna de Cadastro Fiscal   |
| `br_municipal_registration` | Data              | Inscrição Municipal               | após `br_taxpayer_indicator`        |
| `br_crt`                    | Select            | CRT                               | seção Tributação                    |
| `br_tax_regime`             | Select            | Regime Tributário                 | após `br_crt`                       |
| `br_ibge_municipality_code` | Data (7)          | Código IBGE do Município          | seção Cadastro Fiscal               |
| `br_special_tax_regime`     | Select            | Regime Especial de Tributação     | segunda coluna de Tributação        |
| `br_main_cnae`              | Link (`BR CNAE`)  | CNAE Principal                    | seção Atividades Econômicas         |
| `br_secondary_cnaes`        | Table MultiSelect | CNAEs Secundários                 | segunda coluna de Atividades        |
| `br_lookup_source`          | Data              | Origem da Consulta                | após `br_lookup_cnpj`; só leitura   |
| `br_lookup_date`            | Datetime          | Data da Consulta                  | após `br_lookup_source`; só leitura |
| `br_iss_expense_account`    | Link (`Account`)  | Conta de ISS sobre Serviços       | aba Contas, seção Contas de ISS     |
| `br_iss_payable_account`    | Link (`Account`)  | Conta de ISS a Recolher           | após `br_iss_expense_account`       |

- Os campos aparecem só quando **País** é `Brasil` (`Brazil` na API).
- Opções de CRT: 1 - Simples Nacional; 2 - Simples Nacional - excesso de sublimite de receita bruta; 3 - Regime Normal; 4 - Simples Nacional - Microempreendedor Individual (MEI).
- Opções de regime tributário: Simples Nacional, Lucro Presumido, Lucro Real. Veja quando cada uma vale em [regime tributário](tax-regime.md).
- Opções de regime especial de tributação: Cooperativa, Estimativa, Microempresa Municipal, Notário ou Registrador, Profissional Autônomo, Sociedade de Profissionais.
- A data de início de atividade usa o campo nativo `date_of_establishment`.

## Customer

| Campo                         | Tipo              | Rótulo                            | Posição                                |
| ----------------------------- | ----------------- | --------------------------------- | -------------------------------------- |
| `br_legal_name`               | Data              | Razão Social                      | após `customer_name`                   |
| `br_trade_name`               | Data              | Nome Fantasia                     | após `br_legal_name`                   |
| `br_state_registration`       | Data              | Inscrição Estadual                | após `tax_id`                          |
| `br_taxpayer_indicator`       | Select            | Indicador de Contribuinte do ICMS | após `br_state_registration`           |
| `br_municipal_registration`   | Data              | Inscrição Municipal               | seção Outros Dados Fiscais, recolhida  |
| `br_fiscal_email`             | Data (Email)      | E-mail para Documentos Fiscais    | após `tax_withholding_category`        |
| `br_main_cnae`                | Link (`BR CNAE`)  | CNAE Principal                    | após `br_municipal_registration`       |
| `br_secondary_cnaes`          | Table MultiSelect | CNAEs Secundários                 | após `br_main_cnae`                    |
| `br_establishment_type`       | Select            | Tipo de Estabelecimento           | segunda coluna de Outros Dados Fiscais |
| `br_head_office`              | Link (`Customer`) | Matriz                            | após `br_establishment_type`           |
| `br_opening_date`             | Date              | Data de Abertura                  | após `br_head_office`                  |
| `br_registration_status`      | Select            | Situação Cadastral                | após `br_opening_date`                 |
| `br_registration_status_date` | Date              | Data da Situação Cadastral        | após `br_registration_status`          |
| `br_public_administration`    | Check             | Administração Pública             | após `br_registration_status_date`     |
| `br_lookup_source`            | Data              | Origem da Consulta                | após `br_secondary_cnaes`; só leitura  |
| `br_lookup_date`              | Datetime          | Data da Consulta                  | após `br_lookup_source`; só leitura    |

- O Customer não tem país próprio: seus campos não dependem do país.
- O nome fantasia não aparece quando o tipo é Pessoa Física; veja [nomes](names.md).
- **Administração Pública** separa a receita no [relatório para o PGDAS-D](pgdas-d.md#administracao-publica).
- Os dados do cartão CNPJ aparecem só com um CNPJ em **CPF/CNPJ**; veja [cartão CNPJ](cnpj-registration.md).

## Supplier

| Campo                        | Tipo              | Rótulo                            | Posição                                |
| ---------------------------- | ----------------- | --------------------------------- | -------------------------------------- |
| `br_legal_name`              | Data              | Razão Social                      | após `supplier_name`                   |
| `br_trade_name`              | Data              | Nome Fantasia                     | após `br_legal_name`                   |
| `br_state_registration`      | Data              | Inscrição Estadual                | após `tax_id`                          |
| `br_taxpayer_indicator`      | Select            | Indicador de Contribuinte do ICMS | após `br_state_registration`           |
| `br_municipal_registration`  | Data              | Inscrição Municipal               | seção Outros Dados Fiscais, recolhida  |
| `br_fiscal_email`            | Data (Email)      | E-mail para Documentos Fiscais    | após `tax_withholding_group`           |
| `br_simples_nacional_option` | Select            | Opção pelo Simples Nacional       | após `br_municipal_registration`       |
| `br_main_cnae`               | Link (`BR CNAE`)  | CNAE Principal                    | segunda coluna de Outros Dados Fiscais |
| `br_secondary_cnaes`         | Table MultiSelect | CNAEs Secundários                 | após `br_main_cnae`                    |
| `br_lookup_source`           | Data              | Origem da Consulta                | após `br_secondary_cnaes`; só leitura  |
| `br_lookup_date`             | Datetime          | Data da Consulta                  | após `br_lookup_source`; só leitura    |

- Os campos aparecem só quando **País** é `Brasil` (`Brazil` na API).
- O nome fantasia não aparece quando o tipo é Pessoa Física; veja [nomes](names.md).
- Opções de opção pelo Simples Nacional: Não optante, ME/EPP, MEI.

## Address

| Campo                       | Tipo     | Rótulo                   | Posição                             |
| --------------------------- | -------- | ------------------------ | ----------------------------------- |
| `br_address_number`         | Data     | Número                   | após `address_line1`                |
| `br_neighborhood`           | Data     | Bairro                   | após `br_address_number`            |
| `br_ibge_municipality_code` | Data (7) | Código IBGE do Município | após `city`                         |
| `br_lookup_source`          | Data     | Origem da Consulta       | após `pincode`; só leitura          |
| `br_lookup_date`            | Datetime | Data da Consulta         | após `br_lookup_source`; só leitura |

- Os campos aparecem só quando **País** é `Brasil` (`Brazil` na API).
- UF, CEP e código IBGE são validados; veja [regras de endereço](address-rules.md#quando-valida).

## Item

| Campo                   | Tipo                         | Rótulo                         | Posição                             |
| ----------------------- | ---------------------------- | ------------------------------ | ----------------------------------- |
| `br_section`            | Section Break                | Brasil                         | aba Imposto, após `taxes`           |
| `br_national_service`   | Link (`BR National Service`) | Código de Tributação Nacional  | após `br_section`                   |
| `br_simples_annex`      | Select                       | Anexo do Simples Nacional      | após `br_national_service`          |
| `br_service_code`       | Data                         | Código de Serviço (LC 116)     | após `br_simples_annex`; só leitura |
| `br_nbs`                | Link (`BR NBS`)              | NBS                            | após `br_service_code`              |
| `br_municipal_tax_code` | Data                         | Código de Tributação Municipal | após `br_nbs`                       |

Os campos aparecem só quando **Manter estoque** está desmarcado; veja [serviços](services.md).

## Sales Invoice

| Campo                             | Tipo                     | Rótulo                          | Posição                                            |
| --------------------------------- | ------------------------ | ------------------------------- | -------------------------------------------------- |
| `br_iss_section`                  | Section Break            | ISS                             | após `total_taxes_and_charges`                     |
| `br_iss_taxation`                 | Select                   | Tributação do ISS               | após `br_iss_section`                              |
| `br_service_municipality`         | Link (`BR Municipality`) | Município da Prestação          | após `br_iss_taxation`                             |
| `br_default_service_municipality` | Link (`BR Municipality`) | Município Padrão da Prestação   | após `br_service_municipality`; oculto             |
| `br_iss_municipality`             | Link (`BR Municipality`) | ISS Devido em                   | após `br_default_service_municipality`; só leitura |
| `br_iss_suspension`               | Select                   | ISS Suspenso por                | após `br_iss_municipality`                         |
| `br_iss_suspension_process`       | Data (30)                | Número do Processo de Suspensão | após `br_iss_suspension`                           |
| `br_iss_column`                   | Column Break             | —                               | após `br_iss_suspension_process`                   |
| `br_iss_withheld`                 | Check                    | ISS Retido pelo Cliente         | após `br_iss_column`                               |
| `br_iss_rate`                     | Percent                  | Alíquota do ISS                 | após `br_iss_withheld`                             |
| `br_iss_rate_from_table`          | Check                    | Alíquota do ISS Vem da Tabela   | após `br_iss_rate`; oculto                         |
| `br_iss_base`                     | Currency                 | Base do ISS (Moeda da Empresa)  | após `br_iss_rate_from_table`; só leitura          |
| `br_iss_amount`                   | Currency                 | Valor do ISS (Moeda da Empresa) | após `br_iss_base`; só leitura                     |

A seção ISS aparece só quando um item tem código de tributação nacional; veja [ISS na fatura](iss.md#na-fatura-de-venda).

## Sales Invoice Item

| Campo                 | Tipo                         | Rótulo                        | Posição                                           |
| --------------------- | ---------------------------- | ----------------------------- | ------------------------------------------------- |
| `br_national_service` | Link (`BR National Service`) | Código de Tributação Nacional | após `item_tax_template`; vem do Item; só leitura |
| `br_simples_annex`    | Data                         | Anexo do Simples Nacional     | após `br_national_service`; vem do Item; oculto   |

## Alterações pela interface

| Onde a alteração é feita                  | Efeito                                                                                                                                                                                          |
| ----------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Personalizar Formulário                   | Grava um Property Setter, que prevalece sobre o Custom Field. O `bench migrate` não o reverte.                                                                                                  |
| Registro Custom Field (formulário ou API) | Atributos declarados no manifesto (rótulo, tipo, opções, posição, condição de exibição, ...) voltam ao valor do manifesto no próximo `bench migrate`. Atributos não declarados são preservados. |

Para ajustar um campo num site, como torná-lo obrigatório, use **Personalizar Formulário**. Para mudar o campo em todos os sites, altere o manifesto.

## Origem dos campos

Os campos são declarados nos manifestos em `brazil_compliance/manifests/`, que também criam o [modelo de endereço](address-rules.md#modelo-de-endereco) `Brazil`. A instalação e todo `bench migrate` os aplicam com a política `managed`; veja [provisionamento](provisioning.md).
