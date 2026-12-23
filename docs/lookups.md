# Consultas cadastrais

Botões nos formulários buscam o endereço de um CEP e os dados cadastrais de um CNPJ em serviços públicos gratuitos. A consulta só acontece quando o usuário clica, e nada é gravado sem confirmação.

## Buscar o endereço de um CEP

1. No Address com **Country** `Brazil`, preencha **Postal Code** e clique em **Buscar CEP**.
1. A janela mostra o valor atual e o encontrado de cada campo. Campos vazios vêm marcados; campos já preenchidos com outro valor vêm desmarcados.
1. Marque o que deve ser aplicado, clique em **Aplicar Selecionados** e salve.

| Linha               | Campos preenchidos                           |
| ------------------- | -------------------------------------------- |
| Linha de endereço 1 | `address_line1`                              |
| Bairro              | `br_neighborhood`                            |
| Município           | `city`, `state`, `br_ibge_municipality_code` |

Cidade, UF e código IBGE são aplicados juntos, porque [a validação](address.md) os confere entre si. Se o município não for encontrado no catálogo, aplicar a linha limpa o código IBGE anterior. O nome da cidade vem do catálogo de [municípios IBGE](municipalities.md). Um CEP que atende um município inteiro não tem rua nem bairro. O número e o complemento são sempre preenchidos à mão.

Ao aplicar, **Origem da Consulta** (`br_lookup_source`) e **Data da Consulta** (`br_lookup_date`) registram o provedor e quando ele respondeu.

## Buscar os dados de um CNPJ

1. Em Company, Customer ou Supplier, preencha **Tax ID** com o CNPJ, numérico ou alfanumérico, e clique em **Buscar CNPJ**. Em Company e Supplier, o botão aparece quando **Country** é `Brazil`; na Company, fica ao lado do campo.
1. A janela mostra a situação cadastral, em vermelho quando não é `ATIVA`, a opção pelo Simples Nacional e pelo MEI, e o valor atual e o encontrado de cada campo.
1. Marque o que deve ser aplicado, clique em **Aplicar Selecionados** e salve.

| Linha                    | Campo                                                                              |
| ------------------------ | ---------------------------------------------------------------------------------- |
| Razão Social             | `br_legal_name`                                                                    |
| Nome Fantasia            | `br_trade_name`                                                                    |
| Tipo de Estabelecimento  | `br_establishment_type`, só no Customer; veja [cartão CNPJ](cnpj-registration.md)  |
| Data de Abertura         | `br_opening_date` no Customer; `date_of_establishment` na Company                  |
| Situação Cadastral       | `br_registration_status` e `br_registration_status_date`, só no Customer           |
| CNAE Principal           | `br_main_cnae`                                                                     |
| CNAEs Secundários        | `br_secondary_cnaes`; a lista inteira é substituída, ou limpa se não houver nenhum |
| Código IBGE do Município | `br_ibge_municipality_code`, só na Company                                         |
| Inscrição Estadual       | `br_state_registration`, só na Company                                             |
| Nome da Empresa          | `company_name`, só numa Company nova e sem nome                                    |
| Telefone                 | `phone_no`, só na Company                                                          |
| E-mail                   | `br_fiscal_email` em Customer e Supplier; `email` na Company                       |

- O e-mail e o telefone nunca vêm marcados: no cadastro da Receita, costumam ser os do contador. O telefone também preenche o endereço criado; um número inválido é aceito com um aviso, veja [telefones](phone.md#numero-invalido).
- O nome comum (`customer_name`, `supplier_name`, `company_name`) de um cadastro existente não é alterado; numa Company nova, o nome fantasia ou a razão social é sugerido; veja [nomes](names.md).
- CNAEs que não existem na [tabela](cnae.md) são ignorados. A janela não aplica uma seleção que deixe o mesmo CNAE como principal e secundário.
- Simples Nacional e MEI são só informação: a consulta não altera o CRT, o [regime tributário](tax-regime.md) nem a opção do fornecedor.
- A Inscrição Estadual vem só na Company, do CNPJ.ws, e só quando há uma única inscrição ativa e válida na UF do endereço. Se essa consulta falhar, os demais dados aparecem normalmente. A Inscrição Municipal não é consultada: nenhum provedor a informa.

Num cadastro novo, o endereço encontrado abre sozinho depois do primeiro salvamento, no [diálogo de endereço](address.md#cadastrar-um-endereco). Num cadastro já salvo, **Criar Endereço** abre o mesmo diálogo. A ação aparece quando há endereço encontrado, o usuário pode criar Address e o cadastro não tem alterações pendentes: depois de aplicar os dados, salve e clique em **Buscar CNPJ** outra vez.

Na [criação de Customer e Supplier](customers-suppliers.md), a consulta preenche o próprio diálogo, sem a etapa de seleção: só os campos vazios recebem dados, e tudo pode ser revisto antes de salvar. Os CNAEs e, no Customer, os dados do cartão CNPJ também são gravados.

**Aplicar Selecionados** registra a origem e a data no cadastro; **Criar Endereço**, no endereço criado. Alterar o **Tax ID** limpa a origem e a data do cadastro e, no Customer, os dados do cartão CNPJ, porque eles se referem ao CNPJ anterior.

## Provedores

**BR Lookup Settings** (Configurações de Consultas), acessível ao System Manager, ativa ou desativa as consultas e escolhe os provedores. Desativadas, o botão não aparece depois que a página é recarregada, e o servidor recusa a consulta.

| Consulta           | Provedor                                  | Padrão    | Características                                                                         |
| ------------------ | ----------------------------------------- | --------- | --------------------------------------------------------------------------------------- |
| CEP                | [OpenCEP](https://opencep.com)            | Principal | Base própria, com código IBGE.                                                          |
| CEP                | [BrasilAPI](https://brasilapi.com.br)     | Reserva   | Consulta o OpenCEP e, se ele falhar, outras fontes, que podem não trazer o código IBGE. |
| CNPJ               | [Minha Receita](https://minhareceita.org) | Principal | Com código IBGE. Em geral não informa o e-mail.                                         |
| CNPJ               | [OpenCNPJ](https://opencnpj.org)          | Reserva   | Com e-mail, sem código IBGE.                                                            |
| Inscrição Estadual | [CNPJ.ws](https://www.cnpj.ws)            | Principal | API pública, usada só na Company.                                                       |

- **Provedor da Inscrição Estadual** pode ser `Disabled`; vazio equivale a `CNPJ.ws`.
- O reserva é usado quando o principal falha ou não tem o registro. Ele é opcional.
- Os provedores de CNPJ usam a base mensal de dados abertos da Receita Federal: uma empresa recente pode não aparecer, e uma mudança recente pode não constar.
- Sem código IBGE na resposta, o município é localizado pelo nome e pela UF.
- Cada provedor tem 8 segundos para responder. O resultado fica em cache por 24 horas.
- Cada usuário pode fazer até 30 consultas de cada tipo por minuto.
- O CNPJ.ws aceita 3 consultas por minuto; acima disso, a Inscrição Estadual não vem.
- São serviços de terceiros, sem garantia de disponibilidade. Se nenhum responder, o cadastro manual continua funcionando, e a falha fica no Error Log.

## Privacidade

O servidor do site faz a consulta e envia ao provedor só o CEP ou o CNPJ. Os demais dados do cadastro não são enviados. Um CPF é recusado antes de qualquer envio. Os dados de sócios que os provedores devolvem são descartados.

## API

`POST /api/method/erpnext_brazil.lookups.cep.lookup_cep` com `cep` devolve `values` (os campos encontrados), `source` e `date`, sem gravar nada. Exige permissão de criar ou alterar Address.

`POST /api/method/erpnext_brazil.lookups.cnpj.lookup_cnpj` com `cnpj` e `doctype` (`Company`, `Customer` ou `Supplier`) devolve também `status`, `active`, `simples` e `mei` (`null` quando não informados) e `address`, com os campos de um Address. Exige permissão de criar ou alterar o DocType.

Código em `erpnext_brazil/lookups/`.
