# ERPNext Brazil Agent Guide

ERPNext Brazil is a Frappe app that localizes ERPNext for Brazil: master data, validations and tax parameters. It does not issue fiscal documents. See the status in [README.md](README.md).

Conventions are in [CONTRIBUTING.md](CONTRIBUTING.md) (Portuguese). Brazilian terms and their code identifiers are in [docs/glossary.md](docs/glossary.md). Follow both.

## Repository map

- `erpnext_brazil/hooks.py`: app hooks.
- `erpnext_brazil/manifests/`: custom fields, applied by frappe_provisioning. See `docs/custom-fields.md`.
- `erpnext_brazil/validators/tax_id.py`: CPF and CNPJ validation, hooked to Company, Customer and Supplier. See `docs/tax-id.md`.
- `erpnext_brazil/provisioning.py`: applies this app's manifests on install and migrate. frappe_provisioning is an embedded Python dependency, not a required app; the coordinating app reads the same manifests.
- `erpnext_brazil/locale/pt_BR.po`: pt-BR translations of the app's strings and field labels.
- `erpnext_brazil/tests/`: tests.
- `erpnext_brazil/brazil/`: the app's single Frappe module.
- `erpnext_brazil/patches.txt`: data migrations, run on `bench migrate`.
- `docs/glossary.md`: Brazilian terms and identifiers.
- `docs/custom-fields.md`: custom fields created by the manifests.
- `docs/tax-id.md`: CPF and CNPJ validation rules.
- `docs/iss.md`: ISS rules and how to configure them with native tax templates.
- `docs/roadmap.md`: every feature and its status; the only place where unimplemented features appear. Never set a feature to Completo: only the maintainer confirms it.
- `.github/workflows/ci.yml`: linters, install on a Frappe and ERPNext v16 site with embedded frappe_provisioning, server tests, then the same with the coordinating app installed.

## Rules

- **Scope.** No fiscal document issuance, fiscal provider integration, digital certificates, Helpdesk integration or customer specific rules. The scope table is in README.md.
- **Native first.** Search Frappe and ERPNext before building anything. Extend native DocTypes, fields and features; never reimplement them. Use native fields (`tax_id`, `pincode`) before adding custom ones.
- **Custom fields come from manifests.** Add or change them in `manifests/`, never with fixtures, patches or `create_custom_fields`.
- **Translations.** Every new user-facing string or field label gets its pt-BR entry in `locale/pt_BR.po`.
- **Naming.** DocTypes use the `BR ` prefix. Fields added to Frappe or ERPNext DocTypes use the `br_` prefix. Identifiers come from docs/glossary.md.
- **Language.** Code, file names and commits in English. Documentation in Portuguese. Comments in either.
- **Server first.** Validations run in Python. The REST API, data import and background jobs bypass JS.
- **Use the framework.** Use Frappe and ERPNext APIs and hooks. Do not monkey-patch them.
- **Documentation is current truth.** Update it in the same change as the behaviour. See the documentation rules in CONTRIBUTING.md.
