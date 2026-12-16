# Arquitetura

O app estende o ERPNext sem DocTypes próprios: campos customizados declarados em manifestos, uma validação no evento `validate` e traduções. Tudo usa hooks e APIs do Frappe.

```mermaid
flowchart LR
    subgraph app["erpnext_brazil"]
        hooks["hooks.py"]
        manifests["manifests/*.json"]
        provisioning["provisioning.py"]
        validator["validators/tax_id.py"]
        locale["locale/pt_BR.po"]
    end
    fp["frappe-provisioning<br/>(dependência Python)"]
    site[("Site<br/>Custom Field")]
    docs["Company · Customer · Supplier"]

    hooks -- "after_install, after_migrate" --> provisioning
    provisioning -- "manifestos do app" --> fp
    manifests --> fp
    fp -- "APIs nativas" --> site
    hooks -- "doc_events validate" --> validator
    validator -- "tax_id" --> docs
    locale -. "rótulos e mensagens" .-> docs
```

## Componentes

| Arquivo                               | Responsabilidade                                                                                       | Documentação                                                             |
| ------------------------------------- | ------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------ |
| `erpnext_brazil/hooks.py`             | Registra os hooks de instalação e migração, os eventos de documento e o hook `provisioning_manifests`. | —                                                                        |
| `erpnext_brazil/manifests/`           | Declara os campos customizados em JSON.                                                                | [Campos customizados](custom-fields.md)                                  |
| `erpnext_brazil/provisioning.py`      | Aplica os manifestos do app, com lock, commit e rollback.                                              | [Provisionamento](provisioning.md)                                       |
| `erpnext_brazil/validators/tax_id.py` | Normaliza, valida e formata CPF e CNPJ no `validate` de Company, Customer e Supplier.                  | [CPF e CNPJ](tax-id.md)                                                  |
| `erpnext_brazil/locale/pt_BR.po`      | Traduz os rótulos dos campos e as mensagens do app.                                                    | [Solução de problemas](troubleshooting.md#rotulos-e-mensagens-em-ingles) |
| `erpnext_brazil/brazil/`              | Módulo Frappe do app.                                                                                  | —                                                                        |
| `erpnext_brazil/patches.txt`          | Migrações de dados, rodadas no `bench migrate`.                                                        | —                                                                        |

## Princípios

- **Nativo primeiro.** Antes de criar algo, o app procura o recurso no Frappe e no ERPNext e o estende. CPF, CNPJ e CEP usam os campos nativos `tax_id` e `pincode`; o ISS usa os modelos de impostos nativos.
- **Servidor primeiro.** As validações rodam em Python, no `validate`. A API REST, a importação de dados e os jobs em segundo plano passam por elas.
- **Campos por manifesto.** Campos customizados vêm só dos manifestos, nunca de fixtures, patches ou `create_custom_fields`. Assim a instalação e o `migrate` convergem para o mesmo estado.
- **Nomes.** Campos adicionados a DocTypes do Frappe ou do ERPNext têm o prefixo `br_`; DocTypes próprios, o prefixo `BR `. Os identificadores vêm do [glossário](glossary.md).
- **Escopo.** O app não emite documentos fiscais nem integra provedores fiscais. O escopo está na [página inicial](index.md#escopo).

As convenções completas de código, testes e commits estão no [guia de contribuição](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/blob/main/CONTRIBUTING.md).
