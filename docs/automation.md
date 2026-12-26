# Automação

Verificações e publicações deste repositório, todas no GitHub Actions.

## CI

Roda em pull requests, em pushes na `main`, sob demanda e uma vez por semana.

O job Validation plan (`scripts/ci_plan.py`) compara o commit com a base e liga só os jobs afetados pelos arquivos alterados. A base de um pull request é o ponto em que ele saiu da branch de destino; a de um push na `main`, o último commit aprovado no CI: o que uma execução com falha deixou sem validar entra na seguinte.

| Arquivos alterados                                                                                   | Jobs                                                    |
| ---------------------------------------------------------------------------------------------------- | ------------------------------------------------------- |
| `docs/`, Markdown na raiz, `zensical.toml`, `requirements/docs.txt`                                  | Documentation (o `README.md` também: Package)           |
| `brazil_compliance/`, `pyproject.toml`                                                               | Linters, Package e os dois jobs de servidor             |
| `requirements/server.txt`                                                                            | Os dois jobs de servidor                                |
| `scripts/` e `tests/`                                                                                | Linters, Repository scripts e o job que o script atende |
| `.github/workflows/`, `scripts/ci_plan.py`, `.pre-commit-config.yaml` ou um arquivo não classificado | Todos                                                   |

Execuções agendadas e manuais, um push cuja base não está no histórico (depois de um force push, por exemplo) e um push sem nenhum commit aprovado antes rodam todos os jobs. O pull request do release-please que só altera a versão, o manifesto de release e o `CHANGELOG.md` não roda nenhum dos demais jobs: o push na `main` depois do merge valida a versão antes da publicação.

| Job                | O que verifica                                                                                                   |
| ------------------ | ---------------------------------------------------------------------------------------------------------------- |
| Linters            | `pre-commit`: ruff, ruff-format e verificações de JSON, TOML e YAML.                                             |
| Repository scripts | Testes dos scripts em `scripts/`, sem Frappe.                                                                    |
| Package            | Constrói o wheel e o sdist e confere versão, licença, dependências, manifestos e traduções empacotados.          |
| Documentation      | Formatação Markdown, links e âncoras locais e o build do site com links estritos.                                |
| Server / embedded  | Instala o app num site novo com o frappe-provisioning só como dependência Python e roda todos os testes.         |
| Server / app       | O mesmo, com o frappe-provisioning também instalado como app; o `bench provisioning plan` não pode ter escritas. |
| Required checks    | Exige sucesso dos jobs que o plano ligou e que os demais tenham sido pulados.                                    |

Os jobs de servidor usam as versões de [compatibilidade](compatibility.md). A execução semanal usa a ponta das branches `version-16` do Frappe e do ERPNext. O CI também confere o relatório JUnit: erros, falhas, relatório ausente ou nenhum teste executado reprovam o job mesmo quando o comando retorna 0.

As actions são fixadas por commit, e as ferramentas Python por versão em `requirements/`. O Dependabot propõe atualizações semanais de ambas.

## Releases

1. Mensagens em [Conventional Commits](https://www.conventionalcommits.org/) alimentam um PR de release mantido pelo release-please, com a próxima versão e o `CHANGELOG.md` técnico.
1. O job Validation plan recusa o PR enquanto o [changelog](changelog.md) não tiver a seção da versão, com texto. A data não é exigida.
1. O merge desse PR dispara o CI na `main`.
1. Com o CI aprovado no commit desse merge, o workflow de release cria a tag e a release no GitHub e usa a seção da versão no changelog como texto da release (`scripts/release_notes.py`).
1. O mesmo workflow troca "em preparação" pela data do merge, no horário de Brasília, com um commit na `main`, e o site é publicado de novo.

Se o CI falhar no commit do merge, a release espera: execute de novo essa execução do CI. Se o workflow de release parar no meio, a execução seguinte completa o texto e a data; também dá para executá-lo manualmente na `main`.

O app não é publicado no PyPI: a instalação usa a tag (`bench get-app --branch <tag>`).

## Documentação

O site é construído pelo job Documentation, que só roda quando a documentação muda, e, num push na `main` ou numa execução manual do CI na `main`, publicado no GitHub Pages sem esperar os testes de servidor. Antes de publicar, o deploy confere se a `main` tem documentação mais nova: um build antigo não a substitui. Depois de publicar, verifica por HTTP todas as páginas e os arquivos referenciados.

O GitHub Pages do repositório precisa usar **GitHub Actions** como origem (Settings → Pages → Build and deployment). Sem isso, o passo de configuração do Pages falha e o site não é atualizado; depois de ajustar a origem, execute o CI manualmente na `main` para publicar.

## Acompanhar

Resultados e logs em [GitHub Actions](https://github.com/DEV-ASSESSORIA-TECH/brazil-compliance/actions); versões em [Releases](https://github.com/DEV-ASSESSORIA-TECH/brazil-compliance/releases).
