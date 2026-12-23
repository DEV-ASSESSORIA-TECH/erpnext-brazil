# Arquitetura

O app estende o ERPNext com campos customizados declarados em manifestos, tabelas de referência (municípios e CNAE do IBGE, serviços e NBS da NFS-e), validações no evento `validate` e traduções. Tudo usa hooks e APIs do Frappe.

```mermaid
flowchart LR
    subgraph app["erpnext_brazil"]
        hooks["hooks.py"]
        manifests["manifests/*.json"]
        catalogs["BR Municipality · BR CNAE<br/>BR National Service · BR NBS<br/>snapshots"]
        provisioning["provisioning.py"]
        validator["validators/"]
        simples["simples_nacional.py"]
        locale["locale/pt_BR.po"]
    end
    fp["frappe-provisioning<br/>(dependência Python)"]
    site[("Site<br/>Custom Field · Address Template")]
    docs["Company · Customer · Supplier · Address · Contact · Lead"]

    provisioning -- "manifestos do app" --> fp
    manifests --> fp
    provisioning -- "sincroniza snapshots" --> catalogs
    catalogs --> validator
    fp -- "APIs nativas" --> site
    hooks -- "after_install, after_migrate" --> provisioning
    hooks -- "doc_events validate" --> validator
    validator -- "CPF/CNPJ, IE, UF, CEP, IBGE, regime, CNAE" --> docs
    validator --> simples
    simples -. "situação no Simples" .-> integrations["Integrações"]
    locale -. "rótulos e mensagens" .-> docs
```

## Componentes

| Arquivo                                                             | Responsabilidade                                                                                                                                                                               | Documentação                                                                             |
| ------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------- |
| `erpnext_brazil/hooks.py`                                           | Registra os hooks de instalação e migração, os eventos de documento, `provisioning_manifests` e `provisioning_document_doctypes`.                                                              | —                                                                                        |
| `erpnext_brazil/manifests/`                                         | Declara os campos customizados, a organização do formulário da Company e o modelo de endereço em JSON.                                                                                         | [Campos customizados](custom-fields.md)                                                  |
| `erpnext_brazil/brazil/doctype/`                                    | Define os DocTypes `BR Municipality`, `BR CNAE`, `BR Secondary CNAE`, `BR National Service`, `BR NBS`, `BR Lookup Settings`, `BR ISS Rate`, `BR ISS Rate Import` e `BR ISS Rate Municipality`. | [Municípios IBGE](municipalities.md) · [CNAE](cnae.md)                                   |
| `erpnext_brazil/validators/cnpj_registration.py`                    | Valida os dados do cartão CNPJ do Customer e liga a filial à matriz.                                                                                                                           | [Cartão CNPJ](cnpj-registration.md)                                                      |
| `erpnext_brazil/services.py`                                        | Carrega a lista nacional de serviços e a NBS, preenche o item da LC 116 no Item e ordena a busca da NBS.                                                                                       | [Serviços](services.md)                                                                  |
| `erpnext_brazil/iss_rates.py`                                       | Obtém a alíquota de ISS vigente e importa os arquivos do portal da NFS-e.                                                                                                                      | [Alíquotas de ISS](iss-rates.md)                                                         |
| `erpnext_brazil/validators/iss.py`                                  | Define município, alíquota e valor do ISS no `validate` da Sales Invoice e os confere com os impostos.                                                                                         | [ISS na fatura](iss.md)                                                                  |
| `erpnext_brazil/data/`                                              | Mantém os snapshots versionados de municípios e CNAE do IBGE e de serviços e NBS da NFS-e.                                                                                                     | [Municípios IBGE](municipalities.md) · [CNAE](cnae.md) · [Serviços](services.md#tabelas) |
| `erpnext_brazil/provisioning.py`                                    | Aplica os manifestos e sincroniza as tabelas do app, com lock, commit e rollback.                                                                                                              | [Provisionamento](provisioning.md)                                                       |
| `erpnext_brazil/catalog.py`                                         | Iguala uma tabela de referência ao seu snapshot; usado por `municipalities.py`, `cnae.py` e `services.py`.                                                                                     | [Municípios IBGE](municipalities.md) · [CNAE](cnae.md) · [Serviços](services.md#tabelas) |
| `erpnext_brazil/validators/tax_id.py`                               | Normaliza, valida e formata CPF e CNPJ no `validate` de Company, Customer e Supplier.                                                                                                          | [CPF e CNPJ](tax-id.md)                                                                  |
| `erpnext_brazil/validators/customer.py`                             | Define o endereço que decide o país e a UF do Customer e avisa quando não há nenhum.                                                                                                           | [CPF e CNPJ](tax-id.md#endereco-do-customer)                                             |
| `erpnext_brazil/validators/state_registration.py`                   | Valida e formata Inscrição Estadual por UF e valida o indicador de contribuinte no `validate` de Company, Customer e Supplier.                                                                 | [Inscrição Estadual](state-registration.md)                                              |
| `erpnext_brazil/validators/address.py`                              | Valida e formata UF, CEP e código IBGE no `validate` de Address.                                                                                                                               | [Endereços](address.md)                                                                  |
| `erpnext_brazil/validators/phone.py`                                | Valida e formata os telefones no `before_validate` de Address, Company, Contact, Lead, Customer e Supplier.                                                                                    | [Telefones](phone.md)                                                                    |
| `erpnext_brazil/validators/company.py`                              | Mantém o regime tributário coerente com o CRT e valida a existência do código IBGE no `validate` de Company.                                                                                   | [Regime tributário](tax-regime.md)                                                       |
| `erpnext_brazil/validators/legal_name.py`                           | Avisa quando Company, Customer ou Supplier tem CNPJ sem razão social.                                                                                                                          | [Nomes](names.md#razao-social)                                                           |
| `erpnext_brazil/validators/cnae.py`                                 | Recusa CNAE repetido em Company, Customer e Supplier.                                                                                                                                          | [CNAE](cnae.md)                                                                          |
| `erpnext_brazil/lookups/`                                           | Consulta os provedores escolhidos em `BR Lookup Settings`, com reserva, cache e limite de uso.                                                                                                 | [Consultas cadastrais](lookups.md)                                                       |
| `erpnext_brazil/public/js/`                                         | Diálogos de criação, que estendem o cadastro rápido nativo, botões de consulta e scripts dos formulários.                                                                                      | [Consultas cadastrais](lookups.md)                                                       |
| `erpnext_brazil/company_setup.py`                                   | Preenche moeda, plano de contas, contas padrão e feriados de uma Company nova.                                                                                                                 | [Empresa](company.md)                                                                    |
| `erpnext_brazil/addresses.py`                                       | Torna um endereço o principal de Company, Customer ou Supplier.                                                                                                                                | [Endereços](address.md#cadastrar-um-endereco)                                            |
| `erpnext_brazil/dock/`, `erpnext_brazil/brazil/sidebar/`            | Acrescentam o item BR ao fim da barra do ERPNext, com as tabelas e configurações do app.                                                                                                       | —                                                                                        |
| `erpnext_brazil/simples_nacional.py`                                | Deriva a situação no Simples Nacional do CRT, para uso por integrações.                                                                                                                        | [Regime tributário](tax-regime.md#situacao-no-simples-nacional)                          |
| `erpnext_brazil/legal_name.py`                                      | Obtém a razão social, com o nome nativo na falta dela, para modelos de impressão e integrações.                                                                                                | [Integrações](integrations.md#razao-social)                                              |
| `erpnext_brazil/printing.py`, `erpnext_brazil/brazil/print_format/` | Modelo de impressão da Sales Invoice, o padrão do site e o valor por extenso.                                                                                                                  | [Impressão](invoice-print.md)                                                            |
| `erpnext_brazil/locale/pt_BR.po`                                    | Traduz os rótulos dos campos e as mensagens do app.                                                                                                                                            | [Solução de problemas](troubleshooting.md#rotulos-e-mensagens-em-ingles)                 |
| `erpnext_brazil/brazil/`                                            | Módulo Frappe do app.                                                                                                                                                                          | —                                                                                        |
| `erpnext_brazil/patches.txt`                                        | Migrações de dados, rodadas no `bench migrate`.                                                                                                                                                | —                                                                                        |

## Princípios

- **Nativo primeiro.** Antes de criar algo, o app procura o recurso no Frappe e no ERPNext e o estende. CPF, CNPJ, CEP, UF e início de atividade usam os campos nativos `tax_id`, `pincode`, `state` e `date_of_establishment`; o ISS usa os modelos de impostos nativos.
- **Servidor primeiro.** As validações rodam em Python, no `validate`. A API REST, a importação de dados e os jobs em segundo plano passam por elas.
- **Campos por manifesto.** Campos customizados vêm só dos manifestos, nunca de fixtures, patches ou `create_custom_fields`. Assim a instalação e o `migrate` convergem para o mesmo estado.
- **Nomes.** Campos adicionados a DocTypes do Frappe ou do ERPNext têm o prefixo `br_`; DocTypes próprios, o prefixo `BR `. Os identificadores vêm do [glossário](glossary.md).
- **Escopo.** O app não emite documentos fiscais nem integra provedores fiscais. O escopo está na [página inicial](index.md#escopo).

As convenções completas de código, testes e commits estão no [guia de contribuição](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/blob/main/CONTRIBUTING.md).
