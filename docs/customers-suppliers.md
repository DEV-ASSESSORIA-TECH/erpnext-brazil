# Clientes e fornecedores

Com o CNPJ, o app busca e preenche o cadastro. Você confere, salva e confirma o endereço.

## Criar

1. Clique em **Adicionar Cliente** ou **Adicionar Fornecedor** e digite o **CPF/CNPJ**.
1. Para uma empresa, clique em **Buscar CNPJ**. Só os campos vazios são preenchidos.
1. Ajuste o nome, complete o que faltar e salve.
1. Confira o [endereço](address.md) encontrado, informe o número, se faltar, e salve.

![Diálogo Novo Cliente preenchido pela busca do CNPJ](assets/screenshots/customer-creation.png){ .br-shot width="575" }

Para uma pessoa física, escolha o tipo **Pessoa Física**: o diálogo pede só CPF, nome, e-mail e telefone.

<div class="admonition warning" markdown>
<p class="admonition-title">Não pule o endereço</p>

O país e a UF do endereço decidem se o CPF ou CNPJ e a Inscrição Estadual do cliente são validados. **Cancelar** mantém o cadastro, mas o app avisa o que ficou sem validação.

</div>

## Completar os dados fiscais

Abra o cadastro e vá à aba **Imposto**. **Outros Dados Fiscais** vem recolhida.

![Dados fiscais de um cliente na aba Imposto](assets/screenshots/customer-tax-data.png){ .br-shot width="700" }

- **Cliente que é órgão público:** marque [Administração Pública](pgdas-d.md#administracao-publica).
- **Cliente que é filial:** o app procura a matriz entre os clientes; veja [cartão CNPJ](cnpj-registration.md).
- **Fornecedor:** informe a opção dele pelo Simples Nacional.

## O que você precisa saber

- O e-mail do CNPJ não é preenchido na criação: costuma ser o do contador.
- A busca também grava os CNAEs e, no cliente, os dados do cartão CNPJ, que não aparecem no diálogo.
- A situação cadastral só aparece no diálogo quando o CNPJ não está ativo. Ela informa e não bloqueia vendas.
- O telefone cria o contato principal. O e-mail também, para pessoa física ou de outro país.
- Um cliente criado a partir de um pedido ou de uma fatura volta para o documento com o endereço preenchido.

Regras de cada dado: [nomes](names.md) · [CPF e CNPJ](tax-id.md) · [Inscrição Estadual](state-registration.md) · [cartão CNPJ](cnpj-registration.md) · [CNAE](cnae.md) · [telefones](phone.md)

## Detalhes técnicos

Campos que o site tornou obrigatórios ou incluiu no cadastro rápido aparecem no fim do diálogo. Código em `brazil_compliance/public/js/party_quick_entry.js`.
