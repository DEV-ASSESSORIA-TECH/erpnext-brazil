<p align="center">
  <img src="https://raw.githubusercontent.com/DEV-ASSESSORIA-TECH/erpnext-brazil/main/docs/assets/brand/wordmark.svg" alt="ERPNext Brazil — Localização brasileira para o ERPNext" width="760">
</p>

<p align="center">
  <a href="https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/releases"><img src="https://img.shields.io/github/v/release/DEV-ASSESSORIA-TECH/erpnext-brazil" alt="Release"></a>
  <a href="https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/actions/workflows/ci.yml"><img src="https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="https://dev-assessoria-tech.github.io/erpnext-brazil/compatibility/"><img src="https://img.shields.io/badge/ERPNext-v16-3B82F6" alt="ERPNext v16"></a>
  <a href="https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/blob/main/LICENSE"><img src="https://img.shields.io/badge/License-Apache%202.0-10B981" alt="Licença Apache 2.0"></a>
</p>

Campos, validações e parâmetros que fazem o ERPNext entender o contexto brasileiro.

O app não emite documentos fiscais. Funciona igual com qualquer provedor fiscal, ou sem nenhum.

[Documentação](https://dev-assessoria-tech.github.io/erpnext-brazil/) · [Primeiros passos](https://dev-assessoria-tech.github.io/erpnext-brazil/quick-start/) · [Solução de problemas](https://dev-assessoria-tech.github.io/erpnext-brazil/troubleshooting/) · [Roadmap](https://dev-assessoria-tech.github.io/erpnext-brazil/roadmap/)

## O que o app faz

- **Campos customizados** em Company, Address e Item: inscrição municipal, CRT, regime tributário, código IBGE do município, número, bairro e códigos de serviço. Veja [campos customizados](https://dev-assessoria-tech.github.io/erpnext-brazil/custom-fields/).
- **CPF e CNPJ** validados e formatados no campo nativo `tax_id` de Company, Customer e Supplier, incluindo o CNPJ alfanumérico. Veja [CPF e CNPJ](https://dev-assessoria-tech.github.io/erpnext-brazil/tax-id/).
- **ISS**: regras por regime e configuração com os modelos de impostos nativos. Veja [ISS](https://dev-assessoria-tech.github.io/erpnext-brazil/iss/).
- **Tradução pt-BR** dos rótulos e das mensagens do app.

## Instalação

Num Bench com [Frappe e ERPNext v16](https://dev-assessoria-tech.github.io/erpnext-brazil/compatibility/) e MariaDB:

```bash
bench get-app --branch <tag> https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil
bench --site <site> install-app erpnext_brazil
```

Use a tag de uma [release](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/releases). A instalação e todo `bench migrate` aplicam os campos customizados.

O [frappe-provisioning](https://github.com/DEV-ASSESSORIA-TECH/frappe-provisioning) vem como dependência Python. Ele também pode estar instalado como app coordenador; os dois modos convivem. Veja [provisionamento](https://dev-assessoria-tech.github.io/erpnext-brazil/provisioning/).

## Escopo

Cadastros, validações, parâmetros tributários e extensões ao plano de contas nativo. Emissão de documentos fiscais, provedores fiscais, certificados digitais e regras específicas de um cliente ficam fora. A divisão completa está no [escopo](https://dev-assessoria-tech.github.io/erpnext-brazil/#escopo).

## Documentação e contribuição

[Glossário](https://dev-assessoria-tech.github.io/erpnext-brazil/glossary/) · [Arquitetura](https://dev-assessoria-tech.github.io/erpnext-brazil/architecture/) · [Automação](https://dev-assessoria-tech.github.io/erpnext-brazil/automation/) · [Guia de contribuição](CONTRIBUTING.md)

Relatos de erro e contribuições focadas são bem-vindos. Inclua as versões, os passos para reproduzir e a mensagem completa, sem dados pessoais.

## Mantenedor e créditos

**Mantenedor principal:** [Guilherme Garcia (@GUILHERME-GARCIATECH)](https://github.com/GUILHERME-GARCIATECH).

[Organização](https://github.com/DEV-ASSESSORIA-TECH) · [Contribuidores](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/graphs/contributors)

[Política de segurança](SECURITY.md) · [Código de conduta](CODE_OF_CONDUCT.md) · [Licença Apache 2.0](LICENSE)
