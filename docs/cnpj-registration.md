# Cartão CNPJ

Dados do cartão CNPJ no Customer: matriz ou filial, data de abertura e situação cadastral.

## Campos

| Campo                      | Identificador                 | Valores                                                         |
| -------------------------- | ----------------------------- | --------------------------------------------------------------- |
| Tipo de Estabelecimento    | `br_establishment_type`       | `Matriz` ou `Filial`                                            |
| Matriz                     | `br_head_office`              | Customer que é a matriz; aparece só na filial                   |
| Data de Abertura           | `br_opening_date`             | Data de início de atividade na Receita                          |
| Situação Cadastral         | `br_registration_status`      | `Ativa`, `Suspensa`, `Inapta`, `Baixada` ou `Nula`              |
| Data da Situação Cadastral | `br_registration_status_date` | Data em que a situação começou; se `Baixada`, é a data da baixa |

Todos são opcionais e aparecem quando **CPF/CNPJ** tem 14 caracteres. [Buscar CNPJ](lookups.md#buscar-os-dados-de-um-cnpj) preenche todos menos a matriz; também dá para preencher à mão ou pela importação de dados.

A situação não é atualizada sozinha: vale a do último preenchimento. Ela só informa: não bloqueia vendas nem desativa o cliente. Para isso, use os campos nativos **Desativado** e **Está Congelado**.

## Regras

Valem ao salvar o Customer, também pela API e pela importação de dados.

- Os campos exigem um CNPJ válido. Com CPF ou sem **CPF/CNPJ**, o valor é recusado.
- As datas não podem ser futuras.
- O tipo não é deduzido do número: uma filial pode se tornar matriz e manter o `0002`.
- Trocar o CNPJ limpa os cinco campos, exceto os alterados no mesmo salvamento ou trazidos por uma consulta do CNPJ novo.

### Matriz da filial

- A matriz precisa ser um Customer do tipo `Matriz` com a mesma raiz de CNPJ, os 8 primeiros caracteres. O campo pode ficar vazio, porque a matriz nem sempre é cliente.
- Vazio, ele é preenchido ao salvar a filial quando só um Customer pode ser a matriz. Se houver mais de um, a escolha é do usuário.
- Cadastrar a matriz depois preenche as filiais que ainda não têm matriz.
- Só a filial tem matriz: nos outros casos o campo é limpo.
- Uma matriz ligada a filiais não pode mudar de tipo nem de raiz de CNPJ. A mensagem lista as filiais. Quando uma filial passa a ser a matriz, mude primeiro o tipo dela e a matriz das demais filiais, e depois o tipo da matriz antiga.

Empresas de um mesmo grupo com raízes diferentes, como uma SPE e sua controladora, não são matriz e filial.

Para ler esses dados ou listar as filiais de uma matriz pela API, veja [integrações](integrations.md#dados-do-cartao-cnpj).

## Detalhes técnicos

Código em `brazil_compliance/validators/cnpj_registration.py`.
