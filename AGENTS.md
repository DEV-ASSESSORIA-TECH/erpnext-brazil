# ERPNext Brazil Agent Guide

ERPNext Brazil is a Frappe app that localizes ERPNext for Brazil: master data, validations and tax parameters. It does not issue fiscal documents. No feature is implemented; see the status in [README.md](README.md).

Conventions are in [CONTRIBUTING.md](CONTRIBUTING.md) (Portuguese). Brazilian terms and their code identifiers are in [docs/glossary.md](docs/glossary.md). Follow both.

## Repository map

- `erpnext_brazil/hooks.py`: app hooks.
- `erpnext_brazil/brazil/`: the app's single Frappe module.
- `erpnext_brazil/patches.txt`: data migrations, run on `bench migrate`.
- `docs/glossary.md`: Brazilian terms and identifiers.
- `docs/roadmap.md`: planned features; the only place where unimplemented features appear.
- `.github/workflows/ci.yml`: linters, install on a Frappe and ERPNext v16 site, server tests.

## Rules

- **Scope.** No fiscal document issuance, fiscal provider integration, digital certificates, Helpdesk integration or customer specific rules. The scope table is in README.md.
- **Native first.** Search Frappe and ERPNext before building anything. Extend native DocTypes, fields and features; never reimplement them. Use native fields (`tax_id`, `pincode`) before adding custom ones.
- **Naming.** DocTypes use the `BR ` prefix. Fields added to Frappe or ERPNext DocTypes use the `br_` prefix. Identifiers come from docs/glossary.md.
- **Language.** Code, file names and commits in English. Documentation in Portuguese. Comments in either.
- **Server first.** Validations run in Python. The REST API, data import and background jobs bypass JS.
- **Use the framework.** Use Frappe and ERPNext APIs and hooks. Do not monkey-patch them.
- **Documentation is current truth.** Update it in the same change as the behaviour. See the documentation rules in CONTRIBUTING.md.
