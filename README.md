# ERPNext Brazil

<p>
  <a href="https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/releases"><img src="https://img.shields.io/github/v/release/DEV-ASSESSORIA-TECH/erpnext-brazil" alt="Release"></a>
  <a href="https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/actions/workflows/ci.yml"><img src="https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <img src="https://img.shields.io/badge/ERPNext-v16-3B82F6" alt="ERPNext v16">
  <a href="https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/blob/main/LICENSE"><img src="https://img.shields.io/badge/License-Apache%202.0-10B981" alt="Licença Apache 2.0"></a>
</p>

Localização brasileira para o ERPNext: cadastros, validações e parâmetros que fazem o ERPNext entender o contexto brasileiro.

O app não emite documentos fiscais. Funciona igual com qualquer provedor fiscal, ou sem nenhum.

## Status

- Campos para NFS-e no Simples Nacional em Company, Address e Item: [docs/custom-fields.md](docs/custom-fields.md).
- Validação e formatação de CPF e CNPJ, incluindo o CNPJ alfanumérico: [docs/tax-id.md](docs/tax-id.md).
- Regras do ISS e configuração com os modelos de impostos nativos: [docs/iss.md](docs/iss.md).
- Tradução pt-BR dos textos do app.

As funcionalidades e o estado de cada uma estão em [docs/roadmap.md](docs/roadmap.md).

## Escopo

| Pertence a este app | Não pertence a este app |
|---|---|
| CPF, CNPJ e suas validações | Emissão de documentos fiscais |
| Dados cadastrais e fiscais de empresas, clientes, fornecedores, endereços e itens | Comunicação com provedores fiscais |
| Parâmetros tributários | Certificados digitais |
| Extensões ao plano de contas nativo | Integrações com Helpdesk |
| Tradução pt-BR complementar | Regras específicas de um cliente |

## Requisitos

- Frappe v16
- ERPNext v16
- Python 3.14
- MariaDB

O [frappe-provisioning](https://github.com/DEV-ASSESSORIA-TECH/frappe-provisioning) é instalado como dependência Python do app. Ver [docs/custom-fields.md](docs/custom-fields.md#aplicação).

## Instalação

```bash
bench get-app --branch <tag> https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil
bench --site <site> install-app erpnext_brazil
```

Use a tag de uma [release](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/releases) (`v0.1.0`, ...). A `main` contém as mudanças ainda não lançadas. As notas de cada versão estão na própria release.

## Documentação

- [CONTRIBUTING.md](CONTRIBUTING.md): como contribuir, ambiente de desenvolvimento e convenções
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md): código de conduta
- [docs/glossary.md](docs/glossary.md): termos e identificadores
- [docs/custom-fields.md](docs/custom-fields.md): campos criados e como aplicá-los
- [docs/tax-id.md](docs/tax-id.md): validação de CPF e CNPJ
- [docs/iss.md](docs/iss.md): regras do ISS e configuração no ERPNext
- [docs/roadmap.md](docs/roadmap.md): funcionalidades e estado
- [SECURITY.md](SECURITY.md): como reportar vulnerabilidades

## Licença

[Apache 2.0](LICENSE). Copyright ASSESSORIA TECNOLOGIA E GESTÃO.
