# Glossário

Termos brasileiros e o identificador usado no código. Use sempre o identificador da tabela. Registre o termo aqui antes de usá-lo no código.

Campos adicionados a DocTypes do Frappe ou do ERPNext levam o prefixo `br_` antes do identificador (`br_municipal_registration`). Campos nativos são usados sem prefixo.

| Termo                          | Identificador                                              | Significado                                                                                 |
| ------------------------------ | ---------------------------------------------------------- | ------------------------------------------------------------------------------------------- |
| Nome comum                     | `company_name`, `customer_name`, `supplier_name` (nativos) | Nome do dia a dia ou apelido                                                                |
| Razão social                   | `legal_name`                                               | Nome registrado no CNPJ; em pessoas físicas, o nome completo                                |
| Nome fantasia                  | `trade_name`                                               | Nome comercial, pode repetir entre cadastros                                                |
| CPF                            | `tax_id` (nativo)                                          | Cadastro de Pessoas Físicas                                                                 |
| CNPJ                           | `tax_id` (nativo)                                          | Cadastro Nacional da Pessoa Jurídica, numérico ou alfanumérico                              |
| CEP                            | `pincode` (nativo)                                         | Código de Endereçamento Postal                                                              |
| Inscrição Estadual             | `state_registration`                                       | Cadastro do contribuinte no estado                                                          |
| Indicador de contribuinte ICMS | `taxpayer_indicator`                                       | Informa se o estabelecimento é contribuinte, isento ou não contribuinte do ICMS             |
| Inscrição Municipal            | `municipal_registration`                                   | Cadastro do contribuinte no município                                                       |
| UF                             | `state` (nativo)                                           | Unidade da Federação, gravada pela sigla                                                    |
| E-mail para documentos fiscais | `fiscal_email`                                             | E-mail que recebe os documentos fiscais                                                     |
| Data de início de atividade    | `date_of_establishment` (nativo)                           | Data de abertura da empresa                                                                 |
| Data de abertura (Customer)    | `opening_date`                                             | A mesma data, no cartão CNPJ do cliente                                                     |
| Matriz                         | `head_office`                                              | Estabelecimento principal de um CNPJ                                                        |
| Filial                         | valor de `establishment_type`                              | Outro estabelecimento com a mesma raiz de CNPJ                                              |
| Raiz do CNPJ                   | `root`                                                     | Os 8 primeiros caracteres, comuns à matriz e às filiais                                     |
| Situação cadastral             | `registration_status`                                      | Situação do CNPJ na Receita: Ativa, Suspensa, Inapta, Baixada ou Nula                       |
| CRT                            | `crt`                                                      | Código de Regime Tributário                                                                 |
| Regime tributário              | `tax_regime`                                               | Simples Nacional, Lucro Presumido, Lucro Real                                               |
| Simples Nacional               | `simples_nacional`                                         | Regime tributário simplificado                                                              |
| Opção pelo Simples Nacional    | `simples_nacional_option`                                  | Não optante, ME/EPP ou MEI                                                                  |
| ME/EPP                         | `ME_EPP`                                                   | Microempresa ou empresa de pequeno porte optante pelo Simples Nacional                      |
| MEI                            | `MEI`                                                      | Microempreendedor Individual                                                                |
| DAS                            | `das`                                                      | Documento de Arrecadação do Simples Nacional                                                |
| PGDAS-D                        | `pgdas_d`                                                  | Declaração mensal que calcula o DAS, no portal do Simples Nacional                          |
| RBT12                          | `rbt12`                                                    | Receita bruta acumulada em 12 meses, que decide a faixa do Simples Nacional                 |
| Anexo                          | `annex`                                                    | Tabela de alíquotas do Simples Nacional, de I a V                                           |
| Faixa                          | `bracket`                                                  | Linha de um anexo, escolhida pela RBT12                                                     |
| Alíquota efetiva               | `effective_rate`                                           | Alíquota do Simples Nacional depois da parcela a deduzir                                    |
| Fator R                        | `factor_r`                                                 | Folha dividida pela receita de 12 meses, que decide entre os Anexos III e V                 |
| Folha                          | `payroll`                                                  | Salários, pró-labore, contribuição previdenciária patronal e FGTS pagos                     |
| Sublimite                      | `sublimit`                                                 | Receita anual acima da qual o ISS e o ICMS saem do Simples Nacional                         |
| Administração pública          | `public_administration`                                    | Administração direta, autarquias e fundações públicas                                       |
| Regime especial de tributação  | `special_tax_regime`                                       | Regime especial do ISS concedido pelo município                                             |
| Código IBGE do município       | `ibge_municipality_code`                                   | Código de 7 dígitos do município                                                            |
| Município IBGE                 | `BR Municipality`                                          | Registro de referência com código, nome e UF do município                                   |
| Consulta cadastral             | `lookup`                                                   | Busca de dados públicos em um provedor, iniciada pelo usuário                               |
| CEP                            | `cep`                                                      | Código de Endereçamento Postal, gravado no campo nativo `pincode`                           |
| Número                         | `address_number`                                           | Número do endereço                                                                          |
| Telefone                       | `phone`, `phone_no`, `mobile_no` (nativos)                 | Número com DDD, gravado com `+55`                                                           |
| DDD                            | `area_code`                                                | Código de área do telefone, com 2 dígitos                                                   |
| Nono dígito                    | `ninth_digit`                                              | O 9 que inicia todo celular                                                                 |
| Bairro                         | `neighborhood`                                             | Bairro do endereço                                                                          |
| CNAE                           | `cnae`                                                     | Classificação Nacional de Atividades Econômicas; no app, a subclasse de 7 dígitos           |
| CNAE principal                 | `main_cnae`                                                | Atividade econômica principal                                                               |
| CNAEs secundários              | `secondary_cnaes`                                          | Demais atividades econômicas                                                                |
| Tabela de CNAE                 | `BR CNAE`                                                  | Registro de referência com código, descrição e versão da subclasse                          |
| Código de serviço (LC 116)     | `service_code`                                             | Item da lista de serviços da Lei Complementar 116                                           |
| Código de tributação nacional  | `national_service`                                         | Código de 6 dígitos da lista nacional de serviços da NFS-e, desdobramento do item da LC 116 |
| Lista nacional de serviços     | `BR National Service`                                      | Registro de referência com código, descrição, item da LC 116 e local do ISS                 |
| NBS                            | `nbs`, `BR NBS`                                            | Nomenclatura Brasileira de Serviços, Intangíveis e outras Operações                         |
| Local em que o ISS é devido    | `iss_location`                                             | Município do prestador, da prestação ou do tomador (art. 3º da LC 116)                      |
| Município da prestação         | `service_municipality`                                     | Município em que o serviço foi prestado                                                     |
| Município de incidência        | `iss_municipality`                                         | Município em que o ISS é devido                                                             |
| Alíquota de ISS                | `iss_rate`, `BR ISS Rate`                                  | Percentual do ISS de um serviço em um município, com validade                               |
| Tributação do ISS              | `iss_taxation`                                             | Tributável, imunidade, exportação de serviço ou não incidência                              |
| Exigibilidade suspensa         | `iss_suspension`                                           | Cobrança do ISS suspensa por decisão judicial ou processo administrativo                    |
| ISS retido                     | `iss_withheld`                                             | ISS descontado e recolhido pelo tomador                                                     |
| Código de tributação municipal | `municipal_tax_code`                                       | Código do serviço definido pelo município                                                   |
| ISS                            | `iss`                                                      | Imposto Sobre Serviços                                                                      |
| NFS-e                          | `nfse`                                                     | Nota Fiscal de Serviço eletrônica                                                           |
