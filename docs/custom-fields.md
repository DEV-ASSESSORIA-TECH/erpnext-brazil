# Campos customizados

Campos criados pelos manifestos em `erpnext_brazil/manifests/`, aplicados pelo [frappe-provisioning](https://github.com/DEV-ASSESSORIA-TECH/frappe-provisioning) com a política `managed`.

| DocType | Campo | Tipo | Rótulo | Posição |
|---|---|---|---|---|
| Company | `br_municipal_registration` | Data | Inscrição Municipal | após `tax_id` |
| Company | `br_crt` | Select | CRT | após `br_municipal_registration` |
| Company | `br_tax_regime` | Select | Regime Tributário | após `br_crt` |
| Company | `br_ibge_municipality_code` | Data (7) | Código IBGE do Município | após `br_tax_regime` |
| Address | `br_address_number` | Data | Número | após `address_line1` |
| Address | `br_neighborhood` | Data | Bairro | após `br_address_number` |
| Address | `br_ibge_municipality_code` | Data (7) | Código IBGE do Município | após `city` |
| Item | `br_section` | Section Break | Brasil | aba Tax, após `taxes` |
| Item | `br_service_code` | Data | Código de Serviço (LC 116) | após `br_section` |
| Item | `br_municipal_tax_code` | Data | Código de Tributação Municipal | após `br_service_code` |

- Em Company e Address, os campos aparecem só quando o país é Brazil.
- Opções de CRT: 1 - Simples Nacional; 2 - Simples Nacional - excesso de sublimite de receita bruta; 3 - Regime Normal; 4 - Simples Nacional - Microempreendedor Individual (MEI).
- Opções de regime tributário: Simples Nacional, Lucro Presumido, Lucro Real.
- CPF, CNPJ e CEP usam os campos nativos `tax_id` e `pincode`.

## Aplicação

- Na instalação do app, os manifestos são aplicados automaticamente.
- Depois de atualizar o app: `bench --site <site> provisioning apply`.
- Para conferir se o site está igual aos manifestos: `bench --site <site> provisioning plan`.
