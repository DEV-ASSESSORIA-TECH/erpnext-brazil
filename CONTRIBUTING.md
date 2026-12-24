# Contribuindo

Este arquivo é a fonte única das convenções do projeto.

## Relatar um problema ou sugerir uma melhoria

Use o [seletor de issues](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/issues/new/choose) para relatos de erro e sugestões. Procure antes na documentação e nas issues existentes. Dúvidas gerais podem usar uma issue em branco.

Num relato de erro, inclua as versões e uma reprodução mínima. Remova credenciais, dados pessoais (CPF, CNPJ, endereços reais) e informações privadas do site dos logs e exemplos. Vulnerabilidades seguem o [SECURITY.md](SECURITY.md), nunca uma issue pública.

## Enviar um pull request

1. Faça um fork do repositório e crie uma branch a partir da `main` atual, seguindo os [nomes de branch](#nomes-de-branch).
1. Faça a mudança, com testes e com a documentação, o roadmap e as traduções pt-BR atualizados.
1. Rode as [verificações](#verifica%C3%A7%C3%B5es) relevantes e registre os resultados.
1. Abra o PR contra a `main` com um título em Conventional Commits. Preencha o template e vincule a issue relacionada, se houver.

Correções pequenas podem ir direto para um PR. Para mudanças maiores de comportamento, abra antes uma issue para discutir o escopo.

## Ambiente de desenvolvimento

```bash
bench get-app --branch version-16 https://github.com/frappe/erpnext
bench get-app https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil
bench --site <site> install-app erpnext_brazil
cd apps/erpnext_brazil
pre-commit install
```

## Escopo

- Localização brasileira do ERPNext, independente de emissão fiscal. O que pertence e o que não pertence ao app está no [escopo](https://dev-assessoria-tech.github.io/erpnext-brazil/#escopo).
- Antes de criar algo, procure no Frappe e no ERPNext. Use e estenda o nativo; não reimplemente.
- Antes de criar um campo, procure um campo nativo equivalente (`tax_id`, `pincode`, ...).
- Campos customizados são declarados em `erpnext_brazil/manifests/` e aplicados pelo frappe-provisioning. Nunca por fixtures, patches ou `create_custom_fields`.
- Todo texto de interface e rótulo de campo novo ganha tradução em `erpnext_brazil/locale/pt_BR.po`.

## Idioma

| O quê                                                                    | Idioma                                                  |
| ------------------------------------------------------------------------ | ------------------------------------------------------- |
| Código, docstrings, nomes de arquivos e diretórios, commits, `AGENTS.md` | Inglês                                                  |
| Comentários                                                              | Português ou inglês                                     |
| Documentação (`README.md`, `CONTRIBUTING.md`, `docs/`)                   | Português                                               |
| Textos de interface                                                      | Inglês dentro de `_()`, com tradução pt-BR em `locale/` |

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

- Testes que usam o banco estendem `frappe.tests.IntegrationTestCase`; lógica pura usa `frappe.tests.UnitTestCase`.
- Os scripts do repositório (`scripts/`) têm testes em `tests/`, com `unittest` e sem Frappe.
- Toda mudança de comportamento em Python vem com teste.
- Para rodar:

```bash
bench --site <site> set-config allow_tests true
bench --site <site> run-tests --app erpnext_brazil --test-category all
```

## Git

- Os commits do mantenedor vão direto para a `main`.
- Contribuições externas chegam por pull request contra a `main`.
- Mensagens seguem [Conventional Commits](https://www.conventionalcommits.org/), em inglês: `type(scope): description`.
  - Tipos: `feat`, `fix`, `docs`, `refactor`, `perf`, `test`, `chore`, `ci`.
  - Escopo: a área alterada (`validators`, `manifests`, `provisioning`, `docs`, ...). Opcional.

### Nomes de branch

Branches de trabalho usam `tipo/descricao-curta-em-ingles`: uma barra, palavras em inglês, minúsculas e separadas por hífen, descrevendo a mudança.

| Prefixo     | Uso                         | Exemplo                       |
| ----------- | --------------------------- | ----------------------------- |
| `feat/`     | Funcionalidade              | `feat/state-registration`     |
| `fix/`      | Correção, inclusive urgente | `fix/cnpj-check-digit`        |
| `docs/`     | Documentação                | `docs/iss-examples`           |
| `refactor/` | Reestruturação de código    | `refactor/tax-id-country`     |
| `perf/`     | Desempenho                  | `perf/address-country-lookup` |
| `test/`     | Testes                      | `test/supplier-tax-id`        |
| `ci/`       | Automação                   | `ci/pin-erpnext-patch`        |
| `chore/`    | Manutenção                  | `chore/update-dependencies`   |

Use `fix/` para correções urgentes; não existe fluxo separado de `hotfix/`. O prefixo identifica o tipo da mudança, nunca o autor ou a ferramenta. Prefixos de IA, assistentes e IDEs, como `codex/`, `claude/` e `cursor/`, são proibidos.

A convenção vale para branches de trabalho. A `main` e as branches de release geradas pelo release-please mantêm seus nomes.

### Releases

O release-please mantém um PR de release com a próxima versão e o `CHANGELOG.md`, a partir das mensagens de commit. Ao fazer o merge desse PR, e depois do CI passar na `main`, o workflow de release cria a tag e a release no GitHub, com o texto da versão no [changelog](https://dev-assessoria-tech.github.io/erpnext-brazil/changelog/). O app não é publicado no PyPI: a instalação usa a tag (`bench get-app --branch <tag>`).

O workflow usa um GitHub App configurado em `RELEASE_APP_ID` (variável) e `RELEASE_APP_PRIVATE_KEY` (secret), para que o PR de release dispare o CI.

### Changelog

`docs/changelog.md` é escrito à mão, em português, para quem usa o app. O `CHANGELOG.md` da raiz é gerado pelo release-please e não se edita.

- Uma mudança que o usuário percebe entra no changelog no mesmo PR, na seção da próxima versão. Refatoração, testes e CI não entram.
- A seção começa como `## 0.6.0 - em preparação`. Depois do merge do PR de release, o workflow troca "em preparação" pela data do merge; não a preencha à mão. Sem a seção, o CI recusa esse PR.
- Abre com uma frase sobre o que a versão traz, seguida só das partes que tiverem conteúdo, nesta ordem: `### ✨ Novidades`, `### 🐛 Correções` e `### ⚠️ Ao atualizar`. Sem outros emojis.
- Cada item começa pelo nome da mudança em negrito, diz o que o usuário passa a poder fazer e aponta para a página que a explica.
- **Ao atualizar** traz comandos a rodar e comportamentos que mudam em cadastros existentes.

## Documentação

A documentação descreve o projeto como ele é agora.

- Tempo presente. Sem datas, sem histórico, sem planos: nada de "hoje", "adicionamos", "novo", "agora", "antes", "vamos".
- O histórico fica só no `git log` e no changelog, a única página com datas.
- Funcionalidade que não existe aparece apenas em [docs/roadmap.md](docs/roadmap.md). O roadmap lista todas as funcionalidades com seu estado, atualizado no mesmo commit que implementa ou altera cada uma. Uma funcionalidade só fica Completo depois da confirmação do mantenedor.
- A documentação muda no mesmo commit que o comportamento que ela descreve. O que deixou de ser verdade é apagado, não marcado como obsoleto.
- Cada informação fica em um lugar só. Nos outros, um link.
- Texto curto: listas, tabelas e exemplos no lugar de parágrafos.
- As páginas ficam em `docs/` e formam o [site de documentação](https://dev-assessoria-tech.github.io/erpnext-brazil/). Página nova entra no `nav` do `zensical.toml`, no grupo do seu assunto.
- As páginas do grupo **Usar** têm o passo a passo, um print da tela e o que o usuário precisa decidir. Regras e casos raros ficam numa página de regras ou, quando são poucos, na seção **Regras**, no fim.
- Um print substitui a descrição da tela, nunca uma regra: a busca não lê imagens. Use um ou dois por tarefa, cada um logo abaixo do passo que mostra, nunca dois seguidos, com texto alternativo e a classe `br-shot`, e refaça-os quando a tela mudar. Só dados fictícios ou de empresas públicas conhecidas, sem telefone, e-mail ou chave de API reais.
- Nas páginas de uso, os rótulos são os da tela em português.
- As páginas de uso começam pelo que o usuário faz e vê. Evento, algoritmo e caminho do código ficam em **Detalhes técnicos**, no fim. O que outros apps e modelos de impressão leem fica em [integrações](docs/integrations.md).
- Links entre páginas de `docs/` usam caminhos relativos e âncoras sem acento, como o site gera (`troubleshooting.md#rotulos-e-mensagens-em-ingles`). Links para fora de `docs/` usam a URL completa do GitHub.
- Os arquivos da raiz (`README.md`, `CONTRIBUTING.md`, ...) são lidos no GitHub: âncoras com acento, como o GitHub gera (`#verificações`), e links para o site no lugar de `docs/`.
- O Markdown é formatado com `mdformat`; o CI recusa arquivos fora do formato.

## Verificações

Sem Frappe, na raiz do repositório:

```bash
python -m pip install -r requirements/ci.txt
pre-commit run --all-files
python -m unittest discover -s tests
python -m build
python scripts/check_package.py
```

Documentação:

```bash
python -m pip install -r requirements/docs.txt
python -m mdformat $(git ls-files --cached --others --exclude-standard '*.md' ':!CHANGELOG.md')
python -m unittest discover -s tests/docs
python -m scripts.check_docs
zensical build --clean --strict
zensical serve
```

O `mdformat` reformata os arquivos; `check_docs` confere formatação, links e âncoras locais; o build estrito recusa links e âncoras inválidos no site; `zensical serve` mostra o site em `http://localhost:8000`.

Num site descartável com o app instalado, os testes da seção [Testes](#testes). Os testes de integração aplicam os manifestos e fazem commit; nunca rode em um site em uso.

O CI roda a instalação e os testes duas vezes: com o frappe-provisioning só como dependência Python e com ele também instalado como app. Em agendamento semanal, usa a ponta das branches `version-16` do Frappe e do ERPNext no lugar das versões fixadas.
