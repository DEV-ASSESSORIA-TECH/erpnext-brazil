# Changelog

## [0.13.0](https://github.com/DEV-ASSESSORIA-TECH/brazil-compliance/compare/v0.12.0...v0.13.0) (2026-12-26)


### Features

* list the fiscal documents of Brazil Compliance DF-e in the BR menu ([bd88fba](https://github.com/DEV-ASSESSORIA-TECH/brazil-compliance/commit/bd88fba3000a7a0db2a9666dd41c3f621d8315d5))
* list the fiscal documents of Brazil Compliance DF-e in the BR menu ([ea6dec6](https://github.com/DEV-ASSESSORIA-TECH/brazil-compliance/commit/ea6dec64499a532356d5999322c23f0e9c4780b2))

## [0.12.0](https://github.com/DEV-ASSESSORIA-TECH/brazil-compliance/compare/v0.11.0...v0.12.0) (2026-12-26)


### ⚠ BREAKING CHANGES

* the app is installed as brazil_compliance instead of erpnext_brazil. Imports, API paths and bench commands use the new name. There is no upgrade path from 0.11.0.

### Features

* rename the app to Brazil Compliance ([ceace1a](https://github.com/DEV-ASSESSORIA-TECH/brazil-compliance/commit/ceace1a8c5b6d4bb829e771411e7cd49df5775ac))


### Documentation

* update docs/changelog.md ([822ca55](https://github.com/DEV-ASSESSORIA-TECH/brazil-compliance/commit/822ca5572c9939bce97abbe4521a2bd3a7c473cc))

## [0.11.0](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/compare/v0.10.0...v0.11.0) (2026-12-24)


### Features

* calculate Simples Nacional rates, withheld ISS and PGDAS-D revenue ([670cd4a](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/670cd4aa78f9bc597e6c918b7d0d9cfbfdfc1ff5))
* calculate Simples Nacional rates, withheld ISS and PGDAS-D revenue ([cea7f58](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/cea7f58a26f3858a89da987d962413d4015dad84))
* replace the default tax templates of new companies in Brazil ([f555b2b](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/f555b2b2071887b4cbfebdd4071864b92e75a869))
* replace the default tax templates of new companies in Brazil ([c1e00cc](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/c1e00ccc5f82a378a7f86a91215cee0d0047ff97))


### Bug Fixes

* correct the issues found in the 0.11.0 review ([6dce589](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/6dce5896bd1dab809727c24c06a64d1eb241ed62))
* correct the issues found in the 0.11.0 review ([7715050](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/77150509e870e7dcd62d00333b92368e5a162377))
* do not assume missing payroll, revenue or taxes in Simples Nacional ([d44bfa8](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/d44bfa8b443ab50ec057acf793775fa25b48b145))
* keep cents in totals, complete addresses and typed payroll ([448bfbf](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/448bfbf9a8ee004950ce762418fc6ca297185479))
* keep the cents of totals in reais and print complete addresses ([61b1fe3](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/61b1fe38b41aca6219107b94198eb7d18470ae26))
* keep the payroll typed before Tab when filling in previous months ([e3af767](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/e3af767eff1bb80c9bfc7ed96cd0635a779f4270))


### Documentation

* add screenshots of addresses and phones ([d72a0c7](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/d72a0c71e7d4a207dcd116b371438f87a8f265cc))
* add screenshots of customers and suppliers ([b9cb875](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/b9cb875809a2a0c5dc692331717d95366790d3a3))
* add screenshots of service items ([ba420e6](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/ba420e68bcd8c813d3a665f02250d9a3cdad6ff9))
* add screenshots of the BR menu and tables ([3e331cb](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/3e331cb685d682b0337238e3b52d79d1bdfb8e66))
* add screenshots of the company setup ([25e8a15](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/25e8a1500534c55c441583a3dc5faaedc641d5b5))
* add screenshots of the ISS rates and the Simples Nacional report ([cd9c563](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/cd9c5639d4f048fda1e0131c4e182ce87aa23067))
* add screenshots of the PGDAS-D report and the credit note ([1dcb24f](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/1dcb24fcdcf5199bfbc7791b59ba5d9bc8ab5309))
* add screenshots of the regular regime, purchase and print ([8426515](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/84265159320e0ee55913aecf40db5f78ef39a7ed))
* add screenshots of the Simples Nacional invoices ([35cdb2b](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/35cdb2b87fb831a4d96da734e662a437301de6d3))
* add screenshots of the Simples Nacional limit alerts ([a118ed8](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/a118ed85031ff2c638766d33402400f1c556ee76))
* add screenshots of the Simples Nacional months ([ad40961](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/ad40961db769d4efe6978aecdda2aa2f2314692b))
* crop the ISS rates import screenshot ([582b85f](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/582b85fe6b102fbaad8811bd00c1b7c4dedea0c3))
* fix inconsistencies between pages and remove the generator notice ([91768f6](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/91768f6f609252cf4bb1a8d49c9eb52c1ea6fc80))
* install the latest release in the README and complete the sources ([613650e](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/613650eefed7e4c001b5c6140a7829e77487d17b))
* rebuild the home page around one screenshot and entry points ([dd188f7](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/dd188f784e067c37b431d3823ba297b5f6b00f96))
* remove the maintainer commit rule and a reference without a link ([efffeb2](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/efffeb21b1fd166146837440ee7581b24ffc5174))
* restore conditions lost in the reorganization and keep published anchors ([a430946](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/a4309466ecb7a65327a0097fa7194f863c776802))
* restore the logo, colors, menu and width of the home page ([cb677d0](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/cb677d00585704989abb9ddc040de5c340529cd1))
* retake the invoice screenshots with the exact total ([4df8485](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/4df84856abc8dc83267265ef7d548ee457c1fb94))
* **roadmap:** complete the features validated for 0.11.0 ([a69c6a7](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/a69c6a7ad07e70a7b1d8443b921638c07afbdc43))
* **roadmap:** plan the versions after 0.11.0 ([966a28d](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/966a28d26a13301328d38016a65f628e0f682af2))
* separate usage from rules and illustrate the documentation ([d6ece88](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/d6ece88c825ee6f1ec5aa4ec677a8fa2882f4c23))
* separate usage from rules and illustrate the usage pages ([8b9b6ac](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/8b9b6ac49530c76090d7f4c500bcaaea61a9803c))
* update screenshots changed by the 0.11.0 fixes ([ed6022a](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/ed6022a4225b284e1de78abb9e876116458fba33))

## [0.10.0](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/compare/v0.9.0...v0.10.0) (2026-12-23)


### Features

* add a Brazilian print format for the sales invoice ([af7d3ed](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/af7d3edef4c9c535b0e6996b00251ad1d494cfdd))
* add a Brazilian print format for the sales invoice ([050d07d](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/050d07dd6a3c236b9601be3cc4c9642bdc9cab79))
* **company:** simplify the creation of a Brazilian company ([48a69c2](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/48a69c262cca5515bd2655b9d55d14cdd77f13c0))
* **company:** simplify the creation of a Brazilian company ([4c7f403](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/4c7f4037beea36f204eee1b5c78708d38e5639e5))
* create customers, suppliers and addresses in dialogs ([6a926c5](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/6a926c5e3697449a1f5fb670a129d838164308ef))
* create customers, suppliers and addresses in dialogs ([763a8e7](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/763a8e7a65c53891f22634ee1553f119d13a49b3))
* **iss:** import the ISS rates in a dialog ([dec0814](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/dec0814cb5562b96993aacaa2517dffa123688d7))
* simplify the creation dialogs and the secondary CNAEs ([084c92a](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/084c92a52103b6f1d5436fcfa1234ff3b67c1108))
* simplify the creation dialogs and the secondary CNAEs ([3ce69bf](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/3ce69bfa7d9df0096aab87048776897f9f131542))
* simplify the result of the ISS rates import ([1630dcd](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/1630dcddfe0eeb58d69ad3b497425b9369a88801))


### Bug Fixes

* **company:** ignore malformed state registrations and stale addresses ([2dddd69](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/2dddd698d35d453b2b7633dd377a7e5e9c49b266))
* identify included taxes and show the balance in the account currency when printing ([947f7a5](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/947f7a5436f07799e24dfab6994502f9e58e9259))
* keep the primary address and the site's fields in the creation dialogs ([b8adb18](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/b8adb184892b816ec8f6fdb13f3d14dce8e2c097))
* suggest the municipalities of the company addresses in the ISS rates import ([32f1637](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/32f1637330eea9a1673fcc217de6284ada58d7be))


### Documentation

* organize the site by subject and split the long pages ([fef06ea](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/fef06ea7b3283720dc7566419a21e45c56d49e6a))
* organize the site by subject and split the long pages ([8d85c24](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/8d85c24c69f6f219acae18fccd02e0296af43ccb))
* show the grouped navigation in the sidebar ([bb072aa](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/bb072aaf6382859639972c400b4dd08af50a7f5b))
* tell to build the assets when updating ([c1bad3f](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/c1bad3fc39ef05f60b2b55ee28eef1ee86f5b239))

## [0.9.0](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/compare/v0.8.0...v0.9.0) (2026-12-23)


### Features

* **iss:** calculate and check the ISS of sales invoices ([eb30341](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/eb30341d986a76e8fd80d3996b20fe278e348c98))
* **iss:** calculate and check the ISS of sales invoices ([19746c4](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/19746c447c865a8712fb4f778efa820112e85813))


### Bug Fixes

* **customer:** find a head office whose CNPJ starts with a separator ([2121cd6](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/2121cd6279164e15627b93726ca09898b2e3ebbf))
* **iss:** repeat the original ISS in returns and drop outdated rates ([5ea7883](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/5ea7883082b8223fba053ae586d009fd599b9ebe))

## [0.8.0](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/compare/v0.7.0...v0.8.0) (2026-12-22)


### Features

* **customer:** store the CNPJ registration data ([abeac9a](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/abeac9a9e966eee51a9fe339622988d150da782a))


### Bug Fixes

* **customer:** keep the CNPJ registration when only separators change ([3706024](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/37060246f7d808d206774724bdaac722702bd6c7))


### Documentation

* **changelog:** date the 0.7.0 release ([706dbf1](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/706dbf1cb43bbfef3d83da234f3acc56c59da2a9))
* **roadmap:** remove the published 0.7.0 ([4d85f4a](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/4d85f4a00a4107acda240e8a8ad994da823fd23f))

## [0.7.0](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/compare/v0.6.0...v0.7.0) (2026-12-22)


### Features

* **item:** classify services with the NFS-e national list and NBS ([298898e](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/298898ec02b5140ac9595c57ce2900d7c3f809fd))


### Documentation

* **roadmap:** plan the CNPJ registration data for 0.8.0 ([52d9c42](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/52d9c427d4d406b508b67ec185be740c2113d1bc))
* **roadmap:** remove the published 0.6.0 ([6a7e4bb](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/6a7e4bbb459b8157c866b9cd8844d59a4e35a663))

## [0.6.0](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/compare/v0.5.0...v0.6.0) (2026-12-22)


### Features

* **phone:** validate and format Brazilian phone numbers ([bfb1e03](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/bfb1e0330f32661b64ab8ff3cadb3bfe8d561702))
* **phone:** validate and format Brazilian phone numbers ([71a2d55](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/71a2d553f1be6cb368bc55200e5d59e01bd9b87e))


### Documentation

* **changelog:** date the 0.6.0 release ([dec287b](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/dec287bd14ed65fa36d2d3c3a33fc395a5ef761d))

## [0.5.0](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/compare/v0.4.0...v0.5.0) (2026-12-22)


### Features

* **lookups:** fill in an address from its CEP ([c224787](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/c22478739508d98016c900e1c4c7e26f03c9788f))
* **lookups:** fill in an address from its CEP ([76bbb57](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/76bbb57129595443b842e1bdfa3e5f40e203882b))
* **lookups:** fill in registration data from a CNPJ ([73064bd](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/73064bd66bd438edb38fecd2d71982f7d7e7b049))
* **lookups:** fill in registration data from a CNPJ ([24fc685](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/24fc6854dfe2870f33bcf1af79fbc4d3eaf574f4))


### Bug Fixes

* **lookups:** handle malformed answers and stale forms ([e8d37dc](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/e8d37dc4f60f53eb36666531cfd1ae7435b6369c))
* **lookups:** keep CNPJ lookups consistent with the record ([d6fe892](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/d6fe892eba33287dc9df3a8e181839c2fbee11e4))
* **lookups:** show one secondary CNAE per line ([69932d0](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/69932d0f8d1eecca4713f049b4f834568f694f2a))


### Documentation

* add a user changelog and a page of external sources ([c0022ff](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/c0022fff7049e672d2b9155d167dbcaa0d116649))
* add a user changelog and a page of external sources ([8c98407](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/8c98407acf8ae9bfd93971de68ca38b9df743d04))

## [0.4.0](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/compare/v0.3.0...v0.4.0) (2026-12-22)


### Features

* **cnae:** add the IBGE CNAE table and main and secondary CNAEs ([278682b](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/278682b6956dcca1d16d225fdbd2924790315a62))
* **cnae:** add the IBGE CNAE table and main and secondary CNAEs ([ad73e24](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/ad73e246a005ff7b8675d35a6bd75f1c93f13186))

## [0.3.0](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/compare/v0.2.0...v0.3.0) (2026-12-22)


### Features

* add legal and trade names and validate customers by linked address ([180e004](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/180e004d4db8aedaf559d2ecd618089d526a4c6a))
* add legal and trade names and validate customers by linked address ([e8bc806](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/e8bc80612f9f0dd4e5ac7b5faa05ce7dec1b815c))
* keep the native name as nickname and add the legal name to customers and suppliers ([2bc4fba](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/2bc4fbabb7e5ff5d18172e411fe46046284f1e20))
* **validators:** validate state registration ([d998012](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/d9980128ea5c82e7d57996a5e62c68baa55984c1))
* **validators:** validate state registration ([9b14c32](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/9b14c32685bf02c0be67cd49cf519c317a025f7d))


### Bug Fixes

* **validators:** verify formatted state registration ([70eaaeb](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/70eaaeb3b4ba45293bcae945380efbe9bcf092fa))


### Documentation

* **roadmap:** state that prints call get_legal_name explicitly ([6659ad1](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/6659ad195cba63309bcc887d311123af0e6bd7dd))

## [0.2.0](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/compare/v0.1.0...v0.2.0) (2026-12-21)


### Features

* **municipality:** add IBGE municipality catalog and address validation ([070f6ec](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/070f6ecd01ec81a8ca0434ecae60c036019de1b2))


### Documentation

* **roadmap:** confirm reviewed deliverables ([318a71c](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/318a71c2ee9ed52a1c9e718640bf1e6addfd2147))
* **roadmap:** fix Markdown formatting ([04cd422](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/04cd4223d01faa1346eb340273451f744ae5bd17))

## [0.1.0](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/compare/v0.0.1...v0.1.0) (2026-12-17)


### Features

* add Brazilian custom fields, CPF and CNPJ validation and pt-BR translations ([168486b](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/168486bd5573665cd6dffba4970d257a02ffac1c))
* initialize app skeleton and project documentation ([0819736](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/0819736ee8bfd20059207a8f99b08c38f62fbf08))
* **provisioning:** embed frappe-provisioning and apply on migrate ([7b808cb](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/7b808cb605245609b6fafbd6266a7db139f08d76))
* validate Brazilian addresses and tax regime and add party fiscal fields ([889ef8c](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/889ef8c355a87319b636f86a2e9d36e7ebaa8c00))
* validate Brazilian addresses and tax regime and add party fiscal fields ([9c7da49](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/9c7da49ba70c2a3037df24a8ab4b45927039f470))
* **validators:** validate customer tax ID by primary address country ([afa8c4e](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/afa8c4e3ad6f4b0791f075c659caa47e71f0ee6e))


### Documentation

* add ISS rules and configuration with native tax templates ([8aa7584](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/8aa7584df1f8774ece0e45542ac1656696554286))
* publish a documentation site with checked links and pages ([36d7a70](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/36d7a709731163f798ba68b2545800d2192d24d7))
* **readme:** improve the public project presentation ([0abd699](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/0abd699171bd28f9a279fd52a8f414e7c6ae6e6a))
* **readme:** improve the public project presentation ([a846660](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/a84666096b34ff72f3a4adde6cf7875bb38900c6))
* **readme:** restore the release badge and center the wordmark ([f3e6910](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/f3e6910265c32c3492cd303a9134a111eb646e1e))
* **roadmap:** expand localization scope with dependencies and acceptance ([5616140](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/5616140e18bd5f77803798eae68ff23b9d9e2311))
* track every feature with its status in the roadmap ([73701e4](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/commit/73701e4db1e88263b2faee1a3f841d73e19abb1c))
