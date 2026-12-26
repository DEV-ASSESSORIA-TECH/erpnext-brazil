<h1 align="center">
  <img src="docs/assets/brand/wordmark.svg" alt="Brazil Compliance — Localização brasileira para o ERPNext" width="560">
</h1>

<p align="center">
  <a href="https://github.com/DEV-ASSESSORIA-TECH/brazil-compliance/releases"><img src="https://img.shields.io/github/v/release/DEV-ASSESSORIA-TECH/brazil-compliance?label=release&color=10B981" alt="Última release"></a>
  <a href="https://github.com/DEV-ASSESSORIA-TECH/brazil-compliance/actions/workflows/ci.yml"><img src="https://github.com/DEV-ASSESSORIA-TECH/brazil-compliance/actions/workflows/ci.yml/badge.svg?branch=main" alt="CI da branch main"></a>
  <img src="https://img.shields.io/badge/ERPNext-v16-3B82F6" alt="ERPNext v16">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-Apache%202.0-10B981" alt="Licença Apache 2.0"></a>
</p>

O **Brazil Compliance** é a localização brasileira para o ERPNext: cadastros a partir do CNPJ, endereços, serviços, ISS e Simples Nacional.

[Instalação](#instala%C3%A7%C3%A3o) · [Documentação](#documenta%C3%A7%C3%A3o-e-contribui%C3%A7%C3%A3o) · [Roadmap](https://dev-assessoria-tech.github.io/brazil-compliance/roadmap/) · [Changelog](https://dev-assessoria-tech.github.io/brazil-compliance/changelog/) · [Releases](https://github.com/DEV-ASSESSORIA-TECH/brazil-compliance/releases)

<p align="center">
  <a href="https://dev-assessoria-tech.github.io/brazil-compliance/quick-start/"><img src="docs/assets/screenshots/simples-month.png" alt="Mês do Simples Nacional com o Fator R, a RBT12 e as alíquotas de cada anexo" width="640"></a>
</p>

## O que o app faz

- **[Empresas](https://dev-assessoria-tech.github.io/brazil-compliance/company/)** — formulário brasileiro, com plano de contas, impostos e feriados prontos.
- **[Clientes e fornecedores](https://dev-assessoria-tech.github.io/brazil-compliance/customers-suppliers/)** — cadastro preenchido pelo CNPJ, com CPF, CNPJ, Inscrição Estadual e telefones validados.
- **[Endereços](https://dev-assessoria-tech.github.io/brazil-compliance/address/)** — busca pelo CEP, com UF e município conferidos.
- **[Serviços](https://dev-assessoria-tech.github.io/brazil-compliance/services/)** — códigos oficiais da NFS-e, da LC 116 e da NBS no Item.
- **[ISS na fatura](https://dev-assessoria-tech.github.io/brazil-compliance/iss/)** — município, alíquota, retenção e valor do ISS.
- **[Impressão](https://dev-assessoria-tech.github.io/brazil-compliance/invoice-print/)** — fatura de venda em português, com os dados fiscais e o valor por extenso.
- **[Simples Nacional](https://dev-assessoria-tech.github.io/brazil-compliance/simples-nacional/)** — receita acumulada, Fator R, alíquota efetiva, avisos de limite e a receita separada para o PGDAS-D.

O [roteiro de primeiros passos](https://dev-assessoria-tech.github.io/brazil-compliance/quick-start/) vai da instalação à fatura impressa.

## Instalação

Use um Bench com **Frappe v16**, **ERPNext v16**, **Python 3.14** e **MariaDB**. Na raiz do Bench, troque `TAG` pela [release](https://github.com/DEV-ASSESSORIA-TECH/brazil-compliance/releases) mais recente e `SEU_SITE` pelo nome de um site com o ERPNext instalado:

```bash
bench get-app --branch TAG https://github.com/DEV-ASSESSORIA-TECH/brazil-compliance
bench --site SEU_SITE install-app brazil_compliance
```

Para avaliar a versão de desenvolvimento num site de teste, use `main` no lugar da tag. As versões verificadas pelo CI estão na [matriz de compatibilidade](https://dev-assessoria-tech.github.io/brazil-compliance/compatibility/).

O [frappe-provisioning](https://github.com/DEV-ASSESSORIA-TECH/frappe-provisioning) vem como dependência Python. Os manifestos do app são aplicados na instalação e em cada `bench migrate`. [Provisionamento](https://dev-assessoria-tech.github.io/brazil-compliance/provisioning/)

## Escopo

O app não emite documentos fiscais: a emissão, o acesso a provedores e os certificados digitais ficam em outro app, o [Brazil Compliance DF-e](https://github.com/DEV-ASSESSORIA-TECH/brazil-compliance-dfe), ainda em desenvolvimento, ou em integrações próprias. Os impostos usam os modelos nativos do ERPNext: uma empresa nova já recebe os do ISS, e a documentação mostra [quando usar cada um](https://dev-assessoria-tech.github.io/brazil-compliance/iss-taxes/).

## Documentação e contribuição

[Site de documentação](https://dev-assessoria-tech.github.io/brazil-compliance/) · [Guias no GitHub](docs/index.md) · [Solução de problemas](https://dev-assessoria-tech.github.io/brazil-compliance/troubleshooting/) · [Guia de contribuição](CONTRIBUTING.md)

Em relatos de erro, inclua as versões, os passos para reproduzir e a mensagem completa, sem dados pessoais.

## Mantenedor e créditos

**Mantenedor principal:** [Guilherme Garcia (@GUILHERME-GARCIATECH)](https://github.com/GUILHERME-GARCIATECH).

[Organização](https://github.com/DEV-ASSESSORIA-TECH) · [Contribuidores](https://github.com/DEV-ASSESSORIA-TECH/brazil-compliance/graphs/contributors)

[Política de segurança](SECURITY.md) · [Código de conduta](CODE_OF_CONDUCT.md) · [Licença Apache 2.0](LICENSE)
