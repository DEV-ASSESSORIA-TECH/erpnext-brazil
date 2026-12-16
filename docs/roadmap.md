# Roadmap

Funcionalidades do app e o estado de cada uma. Funcionalidade que ainda não existe aparece apenas aqui.

| Estado | Significado |
|---|---|
| Pendente | Não implementada. |
| Parcial | Parte implementada ou bloqueada; a observação diz o que falta. |
| Em revisão | Implementada e documentada, aguardando confirmação. |
| Completo | Confirmada. Só muda para este estado após a confirmação. |

O estado muda no mesmo commit que implementa ou altera a funcionalidade.

## Cadastro

| Funcionalidade | Estado | Documentação |
|---|---|---|
| Company: inscrição municipal, CRT, regime tributário e código IBGE do município | Em revisão | [custom-fields.md](custom-fields.md) |
| Address: número, bairro e código IBGE do município | Em revisão | [custom-fields.md](custom-fields.md) |
| Item: código de serviço (LC 116) e código de tributação municipal | Em revisão | [custom-fields.md](custom-fields.md) |
| Validação e formatação de CPF e CNPJ, incluindo o CNPJ alfanumérico | Em revisão | [tax-id.md](tax-id.md) |
| Customer validado pelo país do endereço principal | Em revisão | [tax-id.md](tax-id.md) |
| Inscrição estadual | Pendente | |
| Produtos: NCM, CEST, origem e unidades tributáveis | Pendente | |
| Serviços: NBS | Pendente | |
| Tabelas de referência: municípios IBGE, LC 116 | Pendente | |
| Consultas cadastrais: CNPJ, CEP e municípios | Pendente | |

## Tributação

| Funcionalidade | Estado | Documentação |
|---|---|---|
| Regras do ISS e configuração com os modelos de impostos nativos | Em revisão | [iss.md](iss.md) |
| Extensões ao plano de contas nativo do ERPNext | Pendente | |
| IBS e CBS | Pendente | |
| Tributação complexa por API externa (avaliar Avalara AvaTax) | Pendente | |

## Plataforma

| Funcionalidade | Estado | Documentação |
|---|---|---|
| Tradução pt-BR dos textos e rótulos do app | Em revisão | [CONTRIBUTING.md](../CONTRIBUTING.md) |
| Campos aplicados pelo frappe-provisioning embutido na instalação e em todo `bench migrate`, compatível com o app coordenador | Em revisão | [custom-fields.md](custom-fields.md#aplicação) |
| CI: linters, testes dos scripts, pacote, instalação em site v16 com versões fixadas e testes, com e sem o frappe-provisioning instalado como app | Em revisão | [CONTRIBUTING.md](../CONTRIBUTING.md#verificações) |
| Licença Apache 2.0, código de conduta, templates de issue e PR, relato privado de vulnerabilidades | Em revisão | [README.md](../README.md#licença) |
| Releases com release-please: versão, changelog, tag e release no GitHub, sem PyPI | Em revisão | [CONTRIBUTING.md](../CONTRIBUTING.md#releases) |
| Atualização automática de dependências e actions (Dependabot) | Em revisão | |
| Site de documentação publicado | Pendente | |
