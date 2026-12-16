# ERPNext Brazil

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
bench get-app https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil
bench --site <site> install-app erpnext_brazil
```

## Documentação

- [CONTRIBUTING.md](CONTRIBUTING.md): ambiente de desenvolvimento e convenções
- [docs/glossary.md](docs/glossary.md): termos e identificadores
- [docs/custom-fields.md](docs/custom-fields.md): campos criados e como aplicá-los
- [docs/tax-id.md](docs/tax-id.md): validação de CPF e CNPJ
- [docs/iss.md](docs/iss.md): regras do ISS e configuração no ERPNext
- [docs/roadmap.md](docs/roadmap.md): funcionalidades e estado
- [SECURITY.md](SECURITY.md): como reportar vulnerabilidades

## Licença

Software proprietário. Todos os direitos reservados a ASSESSORIA TECNOLOGIA E GESTÃO.
