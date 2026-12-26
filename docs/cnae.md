# CNAE

Company, Customer e Supplier registram um CNAE principal e vários secundários, escolhidos na tabela oficial do IBGE. Todos são opcionais.

| Campo             | Identificador        | Conteúdo                                    |
| ----------------- | -------------------- | ------------------------------------------- |
| CNAE Principal    | `br_main_cnae`       | Uma subclasse da tabela `BR CNAE`           |
| CNAEs Secundários | `br_secondary_cnaes` | Lista de subclasses, em `BR Secondary CNAE` |

A busca aceita o código, com ou sem separadores a partir do início (`62015`, `6201-5`), ou parte da descrição (`padaria`). A tela mostra `6201-5/01 - DESENVOLVIMENTO DE PROGRAMAS DE COMPUTADOR SOB ENCOMENDA`. O valor gravado é o código com 7 dígitos, `6201501`, também o formato esperado na API e na importação de dados.

## Regras

- Um código que não existe na tabela é recusado pela validação de links do Frappe.
- Cada CNAE aparece uma vez, como principal ou secundário. Repetido, o salvamento falha com "O CNAE ... está repetido: informe-o uma vez, como principal ou secundário".
- O principal não é exigido quando há secundários.
- O app não confere se o CNAE é o do CNPJ e não o usa em cálculo de impostos.
- Os secundários ocupam uma linha, com a quantidade. **Ver** abre a lista ali mesmo, para consultar e editar.
- O botão **Buscar CNPJ** mostra os CNAEs do cadastro da Receita Federal e aplica os que o usuário selecionar; veja [consultas cadastrais](lookups.md#buscar-os-dados-de-um-cnpj).

## Tabela `BR CNAE`

| Metadado           | Valor                                                                       |
| ------------------ | --------------------------------------------------------------------------- |
| Fonte              | [API CNAE do IBGE](https://servicodados.ibge.gov.br/api/v2/cnae/subclasses) |
| Versão da CNAE     | 2.3                                                                         |
| Subclasses         | 1.332                                                                       |
| Versão do snapshot | `2026-12-22`                                                                |
| Data de referência | `2026-12-22`                                                                |
| Arquivo            | `brazil_compliance/data/cnae_subclasses.json`                               |

A tabela é somente leitura na interface. A instalação e todo `bench migrate` a igualam ao arquivo: inserem, atualizam e removem registros. O app não consulta a API em runtime. A hierarquia (seção, divisão, grupo e classe) não é carregada.

## Atualizar a versão

1. Gere o arquivo com o `id` e a `descricao` de cada subclasse da API e atualize `cnae_version`, `snapshot_version` e `reference_date`.
1. Atualize a versão e a contagem nos testes e nesta página.
1. Execute `bench --site <site> migrate` em cada site.

Um cadastro que usa um código removido da tabela só volta a ser salvo depois que o código é trocado. Corrija os cadastros junto com a mudança de versão.

## Detalhes técnicos

Código em `brazil_compliance/validators/cnae.py`; a carga da tabela, em `brazil_compliance/cnae.py`.
