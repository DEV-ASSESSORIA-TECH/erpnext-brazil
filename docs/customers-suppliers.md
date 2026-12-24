# Clientes e fornecedores

Customer e Supplier são criados em dois diálogos curtos: a identificação e, depois, o endereço. Os dados contábeis, como contas, condições de pagamento e retenções, ficam nas abas do cadastro.

## Criar

1. Escolha o tipo e o país. O país vem com o padrão do site.
1. Digite o **CPF/CNPJ**, que recebe os separadores enquanto é digitado. Para um CNPJ, clique em **Buscar CNPJ**: os campos vazios são preenchidos, com o [nome sugerido](names.md#nome-comum). Veja [consultas cadastrais](lookups.md#buscar-os-dados-de-um-cnpj).
1. Complete o que faltar e salve.
1. Preencha o [endereço](address.md#cadastrar-um-endereco), que vem com o encontrado pelo CNPJ. **Cancelar** mantém o cadastro criado, sem o endereço, e avisa o que deixou de ser validado.

| Cadastro                | O que o diálogo pede                                                                                                              |
| ----------------------- | --------------------------------------------------------------------------------------------------------------------------------- |
| Pessoa jurídica, Brasil | CNPJ, nome, razão social, nome fantasia, Inscrição Estadual, indicador de contribuinte, e-mail para documentos fiscais e telefone |
| Pessoa física, Brasil   | CPF, nome, e-mail e telefone                                                                                                      |
| Outros países           | Tax ID, nome, e-mail e telefone                                                                                                   |

- Os demais dados do CNPJ, como os CNAEs, são gravados sem aparecer no diálogo. Só um CNPJ que não está ativo mostra a situação cadastral.
- O e-mail do CNPJ não é preenchido: costuma ser o do contador.
- O telefone, e o e-mail de pessoa física ou de outros países, criam o contato principal.
- A Inscrição Estadual depende da UF e só é validada quando o endereço é salvo. Veja [Inscrição Estadual](state-registration.md).
- Campos que o site tornou obrigatórios ou incluiu no cadastro rápido aparecem no fim do diálogo.
- Um cliente criado a partir de outro documento, como um pedido de venda, volta para ele depois da etapa do endereço, já com o endereço preenchido.

## Consultar e editar

Na aba **Tax**, CPF/CNPJ, Inscrição Estadual, indicador de contribuinte e e-mail para documentos fiscais ficam visíveis. A seção **Outros Dados Fiscais** vem recolhida, com Inscrição Municipal, [CNAEs](cnae.md) e origem da consulta; no Customer, os [dados do cartão CNPJ](cnpj-registration.md) e a marca de [administração pública](pgdas-d.md#administracao-publica); no Supplier, a opção pelo Simples Nacional.

## Detalhes técnicos

Código em `erpnext_brazil/public/js/party_quick_entry.js`.
