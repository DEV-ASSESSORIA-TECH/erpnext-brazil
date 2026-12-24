<h1 align="center">
  <img src="docs/assets/brand/wordmark.svg" alt="ERPNext Brazil — Localização brasileira para o ERPNext" width="560">
</h1>

<p align="center">
  <a href="https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/releases"><img src="https://img.shields.io/github/v/release/DEV-ASSESSORIA-TECH/erpnext-brazil?label=release&color=10B981" alt="Última release"></a>
  <a href="https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/actions/workflows/ci.yml"><img src="https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/actions/workflows/ci.yml/badge.svg?branch=main" alt="CI da branch main"></a>
  <img src="https://img.shields.io/badge/ERPNext-v16-3B82F6" alt="ERPNext v16">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-Apache%202.0-10B981" alt="Licença Apache 2.0"></a>
</p>

O **ERPNext Brazil** é a localização brasileira para o ERPNext. Ele valida CPF e CNPJ nos cadastros nativos e acrescenta os dados municipais usados no cadastro de empresas, endereços e serviços.

[Instalação](#instala%C3%A7%C3%A3o) · [Documentação](#documenta%C3%A7%C3%A3o-e-contribui%C3%A7%C3%A3o) · [Roadmap](https://dev-assessoria-tech.github.io/erpnext-brazil/roadmap/) · [Changelog](https://dev-assessoria-tech.github.io/erpnext-brazil/changelog/) · [Releases](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/releases)

## O que o app faz

- **CPF e CNPJ** — valida e formata o campo nativo `tax_id` de empresas, clientes e fornecedores brasileiros. Aceita CNPJ numérico e alfanumérico. [Regras e exemplos](https://dev-assessoria-tech.github.io/erpnext-brazil/tax-id/)
- **Inscrição Estadual** — valida e formata por UF e registra o indicador de contribuinte do ICMS. [Regras](https://dev-assessoria-tech.github.io/erpnext-brazil/state-registration/)
- **Empresas** — acrescenta razão social, nome fantasia, inscrição municipal, CRT, regime tributário coerente com o CRT, regime especial de tributação e código IBGE do município. [Regime tributário](https://dev-assessoria-tech.github.io/erpnext-brazil/tax-regime/)
- **Endereços** — acrescenta número, bairro e código IBGE do município, valida e formata UF e CEP e cria o modelo de endereço brasileiro. [Endereços](https://dev-assessoria-tech.github.io/erpnext-brazil/address/)
- **CNAE** — registra o CNAE principal e os secundários de empresas, clientes e fornecedores, com a tabela oficial do IBGE. [CNAE](https://dev-assessoria-tech.github.io/erpnext-brazil/cnae/)
- **Telefones** — valida os telefones brasileiros e grava todos no mesmo formato, com `+55` e nono dígito. [Telefones](https://dev-assessoria-tech.github.io/erpnext-brazil/phone/)
- **Cartão CNPJ** — guarda no Customer se é matriz ou filial, a data de abertura e a situação cadastral. [Cartão CNPJ](https://dev-assessoria-tech.github.io/erpnext-brazil/cnpj-registration/)
- **Serviços** — classifica o Item pelo código nacional da NFS-e, pelo item da LC 116 e pela NBS, com as tabelas oficiais. [Serviços](https://dev-assessoria-tech.github.io/erpnext-brazil/services/)
- **ISS** — define na fatura de venda o município, a alíquota e o valor do ISS, com as alíquotas importadas do portal da NFS-e. [ISS](https://dev-assessoria-tech.github.io/erpnext-brazil/iss/)
- **Simples Nacional** — calcula a receita acumulada, o Fator R, a alíquota efetiva e o ISS retido, avisa sobre os limites e separa a receita para o PGDAS-D. [Simples Nacional](https://dev-assessoria-tech.github.io/erpnext-brazil/simples-nacional/)
- **Consultas de CEP e CNPJ** — buscam o endereço e os dados cadastrais em serviços públicos por um botão e mostram os dados antes de preencher. [Consultas](https://dev-assessoria-tech.github.io/erpnext-brazil/lookups/)
- **Clientes e fornecedores** — acrescenta razão social, nome fantasia, inscrição municipal, e-mail para documentos fiscais e, no fornecedor, a opção pelo Simples Nacional. [Campos customizados](https://dev-assessoria-tech.github.io/erpnext-brazil/custom-fields/)
- **Interface em português** — traduz os rótulos e as mensagens do app para pt-BR.

## Veja em uso

Em um site de teste, abra uma **Company**, selecione **Brazil** no campo **Country** e preencha **Tax ID** com o CNPJ de exemplo `12abc34501de35`. Ao salvar, o app valida os dígitos verificadores e grava `12.ABC.345/01DE-35`. Os campos de inscrição municipal, CRT e regime tributário aparecem no mesmo cadastro.

O [guia de primeiros passos](https://dev-assessoria-tech.github.io/erpnext-brazil/quick-start/) também mostra o cadastro de um cliente e de um serviço.

## Instalação

Use um Bench com **Frappe v16**, **ERPNext v16**, **Python 3.14** e **MariaDB**. Para avaliar a versão de desenvolvimento, substitua `SEU_SITE` pelo nome de um site de teste com ERPNext instalado e execute na raiz do Bench:

```bash
bench get-app --branch main https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil
bench --site SEU_SITE install-app erpnext_brazil
```

Para fixar uma versão, troque `main` pela tag de uma [release publicada](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/releases). As versões verificadas pelo CI estão na [matriz de compatibilidade](https://dev-assessoria-tech.github.io/erpnext-brazil/compatibility/).

O [frappe-provisioning](https://github.com/DEV-ASSESSORIA-TECH/frappe-provisioning) vem como dependência Python. Os manifestos do app são aplicados na instalação e em cada `bench migrate`. [Provisionamento](https://dev-assessoria-tech.github.io/erpnext-brazil/provisioning/)

## Escopo

O app cuida da localização cadastral e fornece campos para integrações fiscais. A emissão de documentos fiscais, o acesso a provedores e a gestão de certificados digitais ficam a cargo de integrações próprias. Para o ISS, a documentação descreve a [configuração manual](https://dev-assessoria-tech.github.io/erpnext-brazil/iss-taxes/) com os modelos de impostos nativos do ERPNext.

## Documentação e contribuição

[Site de documentação](https://dev-assessoria-tech.github.io/erpnext-brazil/) · [Guias no GitHub](docs/index.md) · [Solução de problemas](https://dev-assessoria-tech.github.io/erpnext-brazil/troubleshooting/) · [Guia de contribuição](CONTRIBUTING.md)

Em relatos de erro, inclua as versões, os passos para reproduzir e a mensagem completa, sem dados pessoais.

## Mantenedor e créditos

**Mantenedor principal:** [Guilherme Garcia (@GUILHERME-GARCIATECH)](https://github.com/GUILHERME-GARCIATECH).

[Organização](https://github.com/DEV-ASSESSORIA-TECH) · [Contribuidores](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/graphs/contributors)

[Política de segurança](SECURITY.md) · [Código de conduta](CODE_OF_CONDUCT.md) · [Licença Apache 2.0](LICENSE)
