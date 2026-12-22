# Consultas cadastrais

Um botão no Address busca o endereço de um CEP em serviços públicos gratuitos. A consulta só acontece quando o usuário clica, e nada é alterado sem confirmação.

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

## Provedores

**BR Lookup Settings** (Configurações de Consultas), acessível ao System Manager, ativa ou desativa as consultas e escolhe os provedores. Desativadas, o botão não aparece depois que a página é recarregada, e o servidor recusa a consulta.

| Provedor                              | Padrão    | Características                                                                         |
| ------------------------------------- | --------- | --------------------------------------------------------------------------------------- |
| [OpenCEP](https://opencep.com)        | Principal | Base própria, com código IBGE.                                                          |
| [BrasilAPI](https://brasilapi.com.br) | Reserva   | Consulta o OpenCEP e, se ele falhar, outras fontes, que podem não trazer o código IBGE. |

- O reserva é usado quando o principal falha ou não tem o CEP. Ele é opcional.
- Sem código IBGE na resposta, o município é localizado pelo nome e pela UF.
- Cada provedor tem 8 segundos para responder. O resultado fica em cache por 24 horas.
- Cada usuário pode fazer até 30 consultas por minuto.
- São serviços de terceiros, sem garantia de disponibilidade. Se nenhum responder, o cadastro manual continua funcionando, e a falha fica no Error Log.

## Privacidade

O servidor do site faz a consulta e envia ao provedor só o CEP. Nome, documento e demais dados do cadastro não são enviados.

## API

`POST /api/method/erpnext_brazil.lookups.cep.lookup_cep` com `cep` devolve `values` (os campos encontrados), `source` e `date`, sem gravar nada. Exige permissão de criar ou alterar Address.

Código em `erpnext_brazil/lookups/`.
