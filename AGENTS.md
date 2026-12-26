# Brazil Compliance Agent Guide

Brazil Compliance is a Frappe app that localizes ERPNext for Brazil: master data, validations and tax parameters. It does not issue fiscal documents. See the status in [README.md](README.md).

Conventions are in [CONTRIBUTING.md](CONTRIBUTING.md) (Portuguese). Brazilian terms and their code identifiers are in [docs/glossary.md](docs/glossary.md). Follow both.

## Repository map

- `brazil_compliance/hooks.py`: app hooks.
- `brazil_compliance/manifests/`: custom fields, the layout of the Company form, translated names of print formats and the Brazilian Address Template, applied by frappe_provisioning. See `docs/custom-fields.md`.
- `brazil_compliance/validators/tax_id.py`: CPF and CNPJ validation, hooked to Company, Customer and Supplier. See `docs/tax-id.md`.
- `brazil_compliance/validators/state_registration.py`: Inscrição Estadual and taxpayer indicator validation, hooked to Company, Customer and Supplier. See `docs/state-registration.md`.
- `brazil_compliance/validators/customer.py`: address that decides the Customer's country and state, and the warning when there is none. See `docs/tax-id.md`.
- `brazil_compliance/validators/address.py`: UF, CEP and IBGE municipality code validation, hooked to Address. See `docs/address-rules.md`.
- `brazil_compliance/validators/phone.py`: Brazilian phone numbers of Address, Company, Contact and Lead, and of the Customer and Supplier quick entry. See `docs/phone.md`.
- `brazil_compliance/validators/company.py`: tax regime consistent with the CRT, hooked to Company. See `docs/tax-regime.md`.
- `brazil_compliance/company_setup.py`: currency, chart of accounts, default accounts, tax templates and national holidays of a new Company in Brazil. See `docs/company-defaults.md` and `docs/iss-taxes.md`.
- `brazil_compliance/dock/`, `brazil_compliance/brazil/sidebar/`: the BR entry at the end of the ERPNext rail and its sidebar.
- `brazil_compliance/menu.py`: adds the items that other apps declare in the `brazil_menu_items` hook to that sidebar. Never list the screen of another app in the JSON. See `docs/integrations.md`.
- `brazil_compliance/site_defaults.py`: replaces native values once per site: rounding of totals in reais, the generic Address Template and, only on install, the default tax templates of companies without ledger entries. See `docs/company-defaults.md`, `docs/address-rules.md` and `docs/iss-taxes.md`.
- `brazil_compliance/legal_name.py`: legal name with the native name as fallback, for print formats and integrations; `validators/legal_name.py` warns when it is missing. See `docs/names.md` and `docs/integrations.md`.
- `brazil_compliance/printing.py`, `brazil_compliance/brazil/print_format/`: print format of the Sales Invoice, set as default once per site, and amounts in words. See `docs/invoice-print.md`.
- `brazil_compliance/simples_nacional.py`: Simples Nacional situation derived from the CRT, for integrations.
- `brazil_compliance/simples_tables.py`: Simples Nacional tables by annex and validity, loaded from `data/` into `BR Simples Nacional Table`, and effective rates. See `docs/simples-nacional-rules.md`.
- `brazil_compliance/simples_months.py`: revenue by month and CNPJ root, RBT12, factor R and the ISS rate withheld in Simples Nacional; `BR Simples Nacional Month` has the payroll and the typed revenue. See `docs/simples-nacional.md`.
- `brazil_compliance/simples_alerts.py`: daily alerts of the Simples Nacional sublimit and limit.
- `brazil_compliance/brazil/report/`: Simples Nacional revenue and rates, and revenue for the PGDAS-D. See `docs/pgdas-d.md`.
- `brazil_compliance/municipalities.py`, `brazil_compliance/cnae.py`: load the IBGE snapshots in `data/` into `BR Municipality` and `BR CNAE`, through `catalog.py`. See `docs/municipalities.md` and `docs/cnae.md`.
- `brazil_compliance/validators/cnpj_registration.py`: head office or branch, opening date and registration status of the Customer's CNPJ. See `docs/cnpj-registration.md`.
- `brazil_compliance/services.py`: loads the national service list of the NFS-e and the NBS into `BR National Service` and `BR NBS`, fills the LC 116 item of the Item and searches NBS. See `docs/service-tables.md`.
- `brazil_compliance/iss_rates.py`: ISS rate in force and import of the official rates files of the NFS-e portal into `BR ISS Rate`; the screen is `BR ISS Rate Import`. No rates are bundled. See `docs/iss-rates.md`.
- `brazil_compliance/validators/iss.py`: municipality, rate, amount and withholding of the ISS, hooked to Sales Invoice; never creates tax rows, and only updates the rate of the withheld ISS row in Simples Nacional. See `docs/iss-calculation.md`.
- `brazil_compliance/validators/cnae.py`: main and secondary CNAEs without repetition, hooked to Company, Customer and Supplier. See `docs/cnae.md`.
- `brazil_compliance/lookups/`: user-started lookups in public providers, chosen in `BR Lookup Settings`; `cep.py` finds the address of a CEP and `cnpj.py` the registration data of a CNPJ, with the State Registration for the Company. See `docs/lookups.md`.
- `brazil_compliance/public/js/`: `brazil_compliance.bundle.js` is loaded in the whole desk and imports the lookups and the creation dialogs, which extend the native quick entry: `address_quick_entry.js`, `party_quick_entry.js` (Customer and Supplier), `iss_rate.js`, `iss_rate_import.js` and `simples_month.js`; `lookup.js` shows what a lookup found and applies what the user selects. The other files are form scripts, loaded by `doctype_js`; `cnpj_form.js` is shared by Company, Customer and Supplier.
- `brazil_compliance/public/css/brazil_compliance.bundle.css`: styles of the dialogs and of the secondary CNAEs.
- `brazil_compliance/addresses.py`: makes an address the primary one of a Company, Customer or Supplier, for the address dialog. See `docs/address.md`.
- `brazil_compliance/provisioning.py`: applies this app's manifests on install and migrate. frappe_provisioning is an embedded Python dependency, not a required app; the coordinating app reads the same manifests. See `docs/provisioning.md`.
- `brazil_compliance/locale/pt_BR.po`: pt-BR translations of the app's strings and field labels.
- `brazil_compliance/tests/`: tests.
- `brazil_compliance/brazil/`: the app's single Frappe module.
- `brazil_compliance/patches.txt`: data migrations, run on `bench migrate`.
- `scripts/`: the CI validation plan and checks for the built package, the native test report, the documentation and the published site, and the GitHub Release text (`release_notes.py`); their tests are in `tests/` and `tests/docs/` and need no Frappe.
- `requirements/`: pinned tools for CI (`ci.txt`), the server job (`server.txt`) and the documentation (`docs.txt`).
- `docs/`: documentation site in Portuguese, built with zensical (`zensical.toml`) and published to GitHub Pages. Start at `docs/index.md`.
- `docs/glossary.md`: Brazilian terms and identifiers.
- `docs/assets/screenshots/`: screenshots of the usage pages, enlarged on click by `docs/assets/javascripts/zoom.js`.
- `docs/custom-fields.md`: custom fields created by the manifests, by DocType.
- `docs/integrations.md`: what print formats, integrations and other apps read, in Python and by the REST API.
- `docs/provisioning.md`: when and how the manifests are applied, both provisioning modes and ownership adoption.
- `docs/quick-start.md`: from the installation to the first printed invoice.
- `docs/company.md`: how to create a Company; `docs/company-defaults.md`: default accounts, rounding and national holidays.
- `docs/customers-suppliers.md`: creation dialogs of Customer and Supplier and where their fiscal data is.
- `docs/names.md`: everyday, legal (razão social) and trade (nome fantasia) names.
- `docs/tax-id.md`: CPF and CNPJ validation rules.
- `docs/address.md`: how to register addresses; `docs/address-rules.md`: address validation and the Brazilian address template.
- `docs/phone.md`: phone formats, rules and exceptions.
- `docs/cnae.md`: CNAE fields, rules, table and how to update its version.
- `docs/lookups.md`: CEP and CNPJ lookups, providers, settings and privacy.
- `docs/tax-regime.md`: CRT, tax regime, Simples Nacional situation and special tax regime.
- `docs/cnpj-registration.md`: CNPJ registration data of the Customer, and its rules.
- `docs/services.md`: how to classify a service in the Item; `docs/service-tables.md`: tables, sources and how to update them.
- `docs/iss.md`: how to invoice a service with ISS, and its warnings; `docs/iss-calculation.md`: how the app calculates and checks it.
- `docs/iss-taxes.md`: how to configure the ISS with native tax templates.
- `docs/simples-nacional.md`: how to use the Simples Nacional months, rates and alerts.
- `docs/pgdas-d.md`: the report with the revenue that the PGDAS-D asks for.
- `docs/simples-nacional-rules.md`: what counts as revenue, permissions, RBT12, effective rate, factor R and limits, before and from 2027.
- `docs/invoice-print.md`: what the printed Sales Invoice shows and how to change the format.
- `docs/iss-rules.md`: what the law defines about the ISS, by tax regime.
- `docs/iss-rates.md`: ISS rates table, import of the official file and which rate prevails.
- `docs/troubleshooting.md`: symptoms, error messages and fixes.
- `docs/architecture.md`, `docs/compatibility.md`, `docs/automation.md`: components and principles, verified versions, CI and releases.
- `docs/sources.md`: external data, APIs, laws, libraries and reference projects.
- `docs/changelog.md`: what changes for users in each version, written by hand; its section becomes the GitHub Release text. The root `CHANGELOG.md` is generated by release-please: never edit it.
- `docs/roadmap.md`: every feature and its status; the only place where unimplemented features appear. Never set a feature to Completo: only the maintainer confirms it.
- `.github/workflows/ci.yml`: a validation plan (`scripts/ci_plan.py`) that runs only the jobs affected by the changed files, linters, script tests, package build, documentation checks and build, Pages deploy on main, install on a pinned Frappe and ERPNext v16 site with embedded frappe_provisioning and again with the coordinating app installed, server tests.
- `.github/workflows/release.yml`: release-please PR, tag and GitHub Release, with the text of `docs/changelog.md`, whose section it dates with the day of the merge, after CI passes on main. No PyPI publication.

## Rules

- **Scope.** No fiscal document issuance, fiscal provider integration, digital certificates, Helpdesk integration or customer specific rules. The scope table is in `docs/index.md`.
- **Native first.** Search Frappe and ERPNext before building anything. Extend native DocTypes, fields and features; never reimplement them. Use native fields (`tax_id`, `pincode`) before adding custom ones.
- **Custom fields come from manifests.** Add or change them in `manifests/`, never with fixtures, patches or `create_custom_fields`.
- **Translations.** Every new user-facing string or field label gets its pt-BR entry in `locale/pt_BR.po`.
- **Naming.** DocTypes use the `BR ` prefix. Fields added to Frappe or ERPNext DocTypes use the `br_` prefix. Identifiers come from docs/glossary.md.
- **Language.** Code, file names and commits in English. Documentation in Portuguese. Comments in either.
- **Server first.** Validations run in Python. The REST API, data import and background jobs bypass JS.
- **Use the framework.** Use Frappe and ERPNext APIs and hooks. Do not monkey-patch them.
- **Branch names.** When creating a working branch, follow `type/short-english-description` with one slash and a lowercase English kebab-case description. Allowed prefixes are `feat/`, `fix/`, `docs/`, `refactor/`, `perf/`, `test/`, `ci/` and `chore/`; use `fix/` for urgent fixes. Never use AI, model, assistant, IDE or agent names as prefixes: `codex/`, `claude/`, `cursor/` and similar names are explicitly prohibited, including when suggested by a tool default. See [branch names](CONTRIBUTING.md#nomes-de-branch).
- **Documentation is current truth.** Update it in the same change as the behaviour. See the documentation rules in CONTRIBUTING.md.
