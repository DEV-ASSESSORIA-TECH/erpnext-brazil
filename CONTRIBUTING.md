# Contribuindo

Este arquivo é a fonte única das convenções do projeto.

## Ambiente de desenvolvimento

```bash
bench get-app https://github.com/frappe/erpnext --branch version-16
bench get-app https://github.com/DEV-ASSESSORIA-TECH/frappe-provisioning
bench get-app https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil
bench --site <site> install-app erpnext_brazil
cd apps/erpnext_brazil
pre-commit install
```

## Escopo

- Localização brasileira do ERPNext, independente de emissão fiscal. O que pertence e o que não pertence ao app está no [README.md](README.md#escopo).
- Antes de criar algo, procure no Frappe e no ERPNext. Use e estenda o nativo; não reimplemente.
- Antes de criar um campo, procure um campo nativo equivalente (`tax_id`, `pincode`, ...).
- Campos customizados são declarados em `erpnext_brazil/manifests/` e aplicados pelo frappe-provisioning. Nunca por fixtures, patches ou `create_custom_fields`.
- Todo texto de interface e rótulo de campo novo ganha tradução em `erpnext_brazil/locale/pt_BR.po`.

## Idioma

| O quê | Idioma |
|---|---|
| Código, docstrings, nomes de arquivos e diretórios, commits, `AGENTS.md` | Inglês |
| Comentários | Português ou inglês |
| Documentação (`README.md`, `CONTRIBUTING.md`, `docs/`) | Português |
| Textos de interface | Inglês dentro de `_()`, com tradução pt-BR em `locale/` |

Termos brasileiros sem equivalente claro em inglês mantêm a forma original em minúsculas (`cnpj`, `crt`, `iss`). Todo termo brasileiro usado no código está em [docs/glossary.md](docs/glossary.md).

## Nomes

Siga as convenções do Frappe, com estes acréscimos:

- DocTypes: Title Case, singular, com prefixo `BR ` (`BR Service Code`).
- Campos adicionados a DocTypes do Frappe ou do ERPNext: prefixo `br_` (`br_municipal_registration`).
- Campos, módulos Python, funções e variáveis: `snake_case`.
- Classes: `PascalCase`.
- Arquivos de documentação: minúsculas com hífens (`architecture.md`), exceto os arquivos padrão da raiz (`README.md`, `CONTRIBUTING.md`, ...).

## Estilo de código

Garantido pelo pre-commit:

- Python: ruff e ruff-format, indentação com tabs, linhas de até 110 caracteres.
- JSON (esquemas de DocType): indentação de um espaço, como o Frappe grava.

## Testes

- Testes de servidor estendem `frappe.tests.IntegrationTestCase`.
- Toda mudança de comportamento em Python vem com teste.
- Para rodar:

```bash
bench --site <site> set-config allow_tests true
bench --site <site> run-tests --app erpnext_brazil
```

- O CI baixa o frappe-provisioning, que é privado, com o secret `PROVISIONING_REPO_TOKEN`: um token com leitura nesse repositório.

## Git

- Os commits vão direto para a `main`.
- Mensagens seguem [Conventional Commits](https://www.conventionalcommits.org/), em inglês: `type(scope): description`.
  - Tipos: `feat`, `fix`, `docs`, `refactor`, `test`, `chore`, `ci`.
  - Escopo: a área alterada (`validators`, `manifests`, `docs`, ...). Opcional.

## Documentação

A documentação descreve o projeto como ele é agora.

- Tempo presente. Sem datas, sem histórico, sem planos: nada de "hoje", "adicionamos", "novo", "agora", "antes", "vamos".
- O histórico fica só no `git log`.
- Funcionalidade que não existe aparece apenas em [docs/roadmap.md](docs/roadmap.md). O roadmap lista todas as funcionalidades com seu estado, atualizado no mesmo commit que implementa ou altera cada uma. Uma funcionalidade só fica Completo depois da confirmação do mantenedor.
- A documentação muda no mesmo commit que o comportamento que ela descreve. O que deixou de ser verdade é apagado, não marcado como obsoleto.
- Cada informação fica em um lugar só. Nos outros, um link.
- Texto curto: listas, tabelas e exemplos no lugar de parágrafos.
