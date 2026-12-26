# Telefones

Validação e formatação dos telefones brasileiros.

## Como digitar

Digite com DDD, com ou sem pontuação. O `+55` é incluído ao salvar.

| Tipo                   | Digitado          | Gravado             |
| ---------------------- | ----------------- | ------------------- |
| Celular                | `11987654321`     | `+55 11 98765-4321` |
| Fixo                   | `(11) 3000-0000`  | `+55 11 3000-0000`  |
| Celular sem o 9        | `66 9624-0268`    | `+55 66 99624-0268` |
| 0800, 0300 e similares | `08007220001`     | `0800 722 0001`     |
| 4004 e similares       | `40041234`        | `4004-1234`         |
| Outro país             | `+1 212 555 0123` | Como digitado       |

Quando o nono dígito é incluído, um aviso temporário no canto da tela mostra o número gravado.

## Onde valida

A validação roda ao salvar, também pela API REST e pela importação de dados.

| Cadastro | Campos                              | País usado para um número sem `+`                                                                |
| -------- | ----------------------------------- | ------------------------------------------------------------------------------------------------ |
| Address  | `phone`                             | **País** do endereço                                                                             |
| Company  | `phone_no`                          | **País** da empresa                                                                              |
| Lead     | `phone`, `mobile_no`, `whatsapp_no` | **País** do lead ou, sem ele, o país do site                                                     |
| Contact  | Tabela `phone_nos`                  | País do endereço do contato, do cadastro vinculado ou, na falta deles, o país do site            |
| Customer | `mobile_no`, no cadastro rápido     | País do [endereço que decide a validação](tax-id.md#endereco-do-customer) ou, sem ele, o do site |
| Supplier | `mobile_no`, no cadastro rápido     | **País** do fornecedor ou, sem ele, o país do site                                               |

O país do site é o **País** das Configurações do sistema; sem ele, vale o Brasil. Um número com `+55` é validado em qualquer cadastro. Um número sem `+` num cadastro de outro país não é validado nem alterado.

Os telefones de Customer e Supplier ficam no Contact principal. Os de User, Employee, Warehouse e Opportunity não são validados.

## Número inválido

Um número brasileiro inválido impede o salvamento: sem DDD, com DDD inexistente, com dígitos a mais ou a menos, com ramal ou com mais de um número no campo. As exceções são:

- **Número que não mudou:** continua como está e não impede a edição do resto do cadastro.
- **Número da [consulta de CNPJ](lookups.md#buscar-os-dados-de-um-cnpj):** o cadastro da Receita tem números antigos e errados. O número encontrado é aceito por 24 horas, com um aviso para conferir.
- **Contact criado ou atualizado pelo sistema:** a cópia de um User ou de um serviço externo, como o Google Contacts, mantém o número inválido.

A validação confere o formato e o DDD. Ela não confirma se a linha existe.

## Telefones já cadastrados

Nenhum telefone é alterado em massa. Cada número é formatado quando é alterado. O de um Contact que o sistema criou sem vínculo, como o de um User, também é formatado quando o contato recebe o primeiro vínculo.

Um número acrescentado a um Contact que já o tem, mesmo em outro formato, não é repetido: a marcação de principal passa para a linha existente.

## Detalhes técnicos

A validação roda no evento `before_validate` e usa o plano de numeração da biblioteca `phonenumbers`, que acompanha o Frappe. Código em `brazil_compliance/validators/phone.py`.
