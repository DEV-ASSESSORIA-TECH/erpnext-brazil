# ERPNext Brazil

Localização brasileira para o ERPNext: cadastros, validações e parâmetros que fazem o ERPNext entender o contexto brasileiro.

O app não emite documentos fiscais. Funciona igual com qualquer provedor fiscal, ou sem nenhum.

## Status

Nenhuma funcionalidade implementada. O app instala no site e não faz mais nada. O planejado está em [docs/roadmap.md](docs/roadmap.md).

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

## Instalação

```bash
bench get-app https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil
bench --site <site> install-app erpnext_brazil
```

## Documentação

- [CONTRIBUTING.md](CONTRIBUTING.md): ambiente de desenvolvimento e convenções
- [docs/glossary.md](docs/glossary.md): termos e identificadores
- [docs/roadmap.md](docs/roadmap.md): funcionalidades planejadas
- [SECURITY.md](SECURITY.md): como reportar vulnerabilidades

## Licença

Software proprietário. Todos os direitos reservados a ASSESSORIA TECNOLOGIA E GESTÃO.
