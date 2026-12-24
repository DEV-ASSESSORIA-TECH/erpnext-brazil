<h1 align="center">
  <img src="docs/assets/brand/wordmark.svg" alt="ERPNext Brazil — Localização brasileira para o ERPNext" width="560">
</h1>

<p align="center">
  <a href="https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/releases"><img src="https://img.shields.io/github/v/release/DEV-ASSESSORIA-TECH/erpnext-brazil?label=release&color=10B981" alt="Última release"></a>
  <a href="https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/actions/workflows/ci.yml"><img src="https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/actions/workflows/ci.yml/badge.svg?branch=main" alt="CI da branch main"></a>
  <img src="https://img.shields.io/badge/ERPNext-v16-3B82F6" alt="ERPNext v16">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-Apache%202.0-10B981" alt="Licença Apache 2.0"></a>
</p>

O **ERPNext Brazil** é a localização brasileira para o ERPNext: cadastros a partir do CNPJ, endereços, serviços, ISS e Simples Nacional.

[Instalação](#instala%C3%A7%C3%A3o) · [Documentação](#documenta%C3%A7%C3%A3o-e-contribui%C3%A7%C3%A3o) · [Roadmap](https://dev-assessoria-tech.github.io/erpnext-brazil/roadmap/) · [Changelog](https://dev-assessoria-tech.github.io/erpnext-brazil/changelog/) · [Releases](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/releases)

<p align="center">
  <a href="https://dev-assessoria-tech.github.io/erpnext-brazil/quick-start/"><img src="docs/assets/screenshots/simples-month.png" alt="Mês do Simples Nacional com o Fator R, a RBT12 e as alíquotas de cada anexo" width="640"></a>
</p>

## O que o app faz

- **[Empresas](https://dev-assessoria-tech.github.io/erpnext-brazil/company/)** — formulário brasileiro, com plano de contas, impostos e feriados prontos.
- **[Clientes e fornecedores](https://dev-assessoria-tech.github.io/erpnext-brazil/customers-suppliers/)** — cadastro preenchido pelo CNPJ, com CPF, CNPJ, Inscrição Estadual e telefones validados.
- **[Endereços](https://dev-assessoria-tech.github.io/erpnext-brazil/address/)** — busca pelo CEP, com UF e município conferidos.
- **[Serviços](https://dev-assessoria-tech.github.io/erpnext-brazil/services/)** — códigos oficiais da NFS-e, da LC 116 e da NBS no Item.
- **[ISS na fatura](https://dev-assessoria-tech.github.io/erpnext-brazil/iss/)** — município, alíquota, retenção e valor do ISS.
- **[Impressão](https://dev-assessoria-tech.github.io/erpnext-brazil/invoice-print/)** — fatura de venda em português, com os dados fiscais e o valor por extenso.
- **[Simples Nacional](https://dev-assessoria-tech.github.io/erpnext-brazil/simples-nacional/)** — receita acumulada, Fator R, alíquota efetiva, avisos de limite e a receita separada para o PGDAS-D.

O [roteiro de primeiros passos](https://dev-assessoria-tech.github.io/erpnext-brazil/quick-start/) vai da instalação à fatura impressa.

## Instalação

Use um Bench com **Frappe v16**, **ERPNext v16**, **Python 3.14** e **MariaDB**. Para avaliar a versão de desenvolvimento, substitua `SEU_SITE` pelo nome de um site de teste com ERPNext instalado e execute na raiz do Bench:

```bash
bench get-app --branch main https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil
bench --site SEU_SITE install-app erpnext_brazil
```

Para fixar uma versão, troque `main` pela tag de uma [release publicada](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/releases). As versões verificadas pelo CI estão na [matriz de compatibilidade](https://dev-assessoria-tech.github.io/erpnext-brazil/compatibility/).

O [frappe-provisioning](https://github.com/DEV-ASSESSORIA-TECH/frappe-provisioning) vem como dependência Python. Os manifestos do app são aplicados na instalação e em cada `bench migrate`. [Provisionamento](https://dev-assessoria-tech.github.io/erpnext-brazil/provisioning/)

## Escopo

O app não emite documentos fiscais: a emissão, o acesso a provedores e os certificados digitais ficam a cargo de integrações próprias. Os impostos usam os modelos nativos do ERPNext: uma empresa nova já recebe os do ISS, e a documentação mostra [quando usar cada um](https://dev-assessoria-tech.github.io/erpnext-brazil/iss-taxes/).

## Documentação e contribuição

[Site de documentação](https://dev-assessoria-tech.github.io/erpnext-brazil/) · [Guias no GitHub](docs/index.md) · [Solução de problemas](https://dev-assessoria-tech.github.io/erpnext-brazil/troubleshooting/) · [Guia de contribuição](CONTRIBUTING.md)

Em relatos de erro, inclua as versões, os passos para reproduzir e a mensagem completa, sem dados pessoais.

## Mantenedor e créditos

**Mantenedor principal:** [Guilherme Garcia (@GUILHERME-GARCIATECH)](https://github.com/GUILHERME-GARCIATECH).

[Organização](https://github.com/DEV-ASSESSORIA-TECH) · [Contribuidores](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/graphs/contributors)

[Política de segurança](SECURITY.md) · [Código de conduta](CODE_OF_CONDUCT.md) · [Licença Apache 2.0](LICENSE)
