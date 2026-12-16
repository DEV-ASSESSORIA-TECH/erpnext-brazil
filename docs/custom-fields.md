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

O [frappe-provisioning](https://github.com/DEV-ASSESSORIA-TECH/frappe-provisioning) é uma dependência Python do app, declarada no `pyproject.toml` (modo embutido). Não é preciso instalá-lo como app.

- Os manifestos deste app são aplicados na instalação e em todo `bench migrate`, pelos hooks `after_install` e `after_migrate`.
- Só os manifestos do `erpnext_brazil` são aplicados; manifestos de outros apps não são tocados.
- Com a política `managed`, um atributo declarado que foi alterado pela interface volta ao valor do manifesto.
- Uma falha interrompe a instalação ou a migração. Alterações de schema que o MariaDB já confirmou não são desfeitas.
- Requer MariaDB: a aplicação usa o lock de execução do frappe-provisioning e espera até 60 segundos por outra execução no mesmo site.

| Ação | Comando |
|---|---|
| Ver as diferenças entre os manifestos e o site, sem escrever | `bench --site <site> execute erpnext_brazil.provisioning.plan` |
| Aplicar de novo | `bench --site <site> execute erpnext_brazil.provisioning.apply` |

### Com o frappe-provisioning instalado como app

Os comandos `bench --site <site> provisioning plan` e `provisioning apply` leem os mesmos manifestos, pelo hook `provisioning_manifests`.

- O dono dos recursos é o mesmo (`erpnext_brazil`) nos dois modos, e o lock de execução serializa as duas formas de aplicar.
- Num site igual aos manifestos, aplicar de novo não escreve nada.
- O app instalado precisa ter uma versão dentro da faixa do `pyproject.toml`. Fora dela, `bench setup requirements` não falha, e a versão que fica instalada depende da ordem dos apps. Para conferir: `env/bin/pip check`.

### Registro de dono

Com o registro de dono ativo (`provisioning_state_backend` igual a `frappe`), campos que já existiam sem dono registrado bloqueiam a aplicação, e o `bench migrate` falha sem alterar nada. Para adotá-los, sem mudar os valores:

```bash
bench --site <site> provisioning adopt --app erpnext_brazil --pending
bench --site <site> provisioning adopt --app erpnext_brazil --pending --apply
bench --site <site> migrate
```

O primeiro comando só mostra o que será adotado. Ver [adoção explícita](https://dev-assessoria-tech.github.io/frappe-provisioning/recipes/#adopt-an-existing-resource).
