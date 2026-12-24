# Endereços

O endereço é cadastrado num diálogo, sem sair do cadastro da empresa, do cliente ou do fornecedor.

## Cadastrar um endereço

O diálogo abre sozinho depois de criar um cadastro. Para acrescentar outro, use **+ Endereço** na lista de endereços.

1. Digite o **CEP** e clique em **Buscar CEP**. O logradouro, o bairro, o município e a UF são preenchidos, no lugar do que havia neles.
1. Informe o **Número** e o **Complemento**, que a busca não altera.
1. Salve.

Sem o botão, porque as [consultas](lookups.md) estão desativadas, ou se o CEP não for encontrado, preencha os campos à mão.

![Diálogo de endereço preenchido pela busca do CEP](assets/screenshots/address-dialog.png){ .br-shot width="575" }

## Endereço principal

O primeiro endereço vira o principal do cadastro. Para trocar, marque **Endereço de cobrança preferido** em outro.

![Lista de endereços de um cliente, com o principal no início](assets/screenshots/address-list.png){ .br-shot width="415" }

No cliente, o endereço principal decide a validação do CPF ou CNPJ e da Inscrição Estadual. Se eles forem inválidos, o endereço fica salvo, mas não vira o principal: corrija o cadastro e use **Set as Primary** no menu do endereço. O mesmo vale para o fornecedor.

O menu de cada endereço é o nativo do Frappe: nele, **Editar** abre o formulário completo.

O que o app confere e como o endereço é impresso estão nas [regras de endereço](address-rules.md).
