# Tabelas de serviços

O conteúdo, as fontes e a atualização das tabelas usadas em [serviços](services.md).

## Tabelas

| Tabela                | Conteúdo                                                                                            | Registros |
| --------------------- | --------------------------------------------------------------------------------------------------- | --------- |
| `BR National Service` | Lista nacional da NFS-e: cada item da LC 116 e seu desdobramento, com o local em que o ISS é devido | 338       |
| `BR NBS`              | NBS 2.0: os códigos completos, com os itens da LC 116 relacionados                                  | 917       |

As tabelas são somente leitura na interface. A instalação e todo `bench migrate` as igualam aos arquivos em `brazil_compliance/data/`. O app não consulta o portal em runtime.

O código `99.01.01` é da lista nacional, não da LC 116: serve para serviços sem incidência de ISS e de ICMS.

### Local em que o ISS é devido

O campo **ISS Devido no** (`iss_location`) resume o art. 3º da LC 116. A [fatura de venda](iss.md#na-fatura-de-venda) o usa para definir o município do ISS.

| Valor                        | Códigos | Exemplo                                  |
| ---------------------------- | ------- | ---------------------------------------- |
| Estabelecimento do prestador | 278     | `01.01.01` - Desenvolvimento de sistemas |
| Local da prestação           | 58      | `07.02.01` - Obras de construção civil   |
| Estabelecimento do tomador   | 1       | `17.05.01` - Fornecimento de mão de obra |
| Sem ISS                      | 1       | `99.01.01` - Serviços sem ISS e ICMS     |

A importação de serviços e a prestação em águas marítimas têm regras próprias, que o campo não representa.

## Fontes

Planilhas da [documentação técnica da NFS-e](https://www.gov.br/nfse/pt-br/biblioteca/documentacao-tecnica/documentacao-atual):

| Dado                        | Planilha                                 | Versão  |
| --------------------------- | ---------------------------------------- | ------- |
| Lista nacional e NBS        | Anexo B                                  | 1.01    |
| Local em que o ISS é devido | Anexo I, aba `MUN.INCID_INFO.SERV_ISSQN` | 1.02    |
| NBS relacionadas ao item    | Anexo VIII, na seção RTC                 | 1.02.00 |

- A NBS segue o Anexo B, a lista que a NFS-e usa na validação. Os códigos `1.0402.29.00`, `1.0403.29.00` e `1.0904.40.00`, publicados pelo MDIC, não constam nele. O código `9.9999.99.99`, sem descrição na planilha, não é carregado.
- O Anexo I não informa o local de dois códigos. O `05.02.01` segue a versão 1.01 do anexo. O `20.01.02`, prestado em águas marinhas, segue a regra E1313 do leiaute: estabelecimento do prestador.

## Atualizar as tabelas

1. Baixe as planilhas e gere `national_services.json` e `nbs.json` com os mesmos campos, atualizando `snapshot_version` e `reference_date`.
1. Atualize as contagens nos testes e nesta página.
1. Execute `bench --site <site> migrate` em cada site.

Um Item que usa um código removido da tabela só volta a ser salvo depois que o código é trocado.

## Detalhes técnicos

Código em `brazil_compliance/services.py`.
