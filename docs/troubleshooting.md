# Solução de problemas

Comece por `bench --site <site> execute brazil_compliance.provisioning.plan`: ele mostra as diferenças entre os manifestos e o site sem escrever nada. Remova CPF, CNPJ, endereços reais e outros dados pessoais dos logs antes de compartilhá-los.

<div class="admonition tip" markdown>
<p class="admonition-title">Encontre o sintoma</p>

- [Campos do app não aparecem](#campos-do-app-nao-aparecem)
- [Rótulos e mensagens em inglês](#rotulos-e-mensagens-em-ingles)
- [CPF ou CNPJ recusado](#cpf-ou-cnpj-recusado)
- [CPF ou CNPJ não validado](#cpf-ou-cnpj-nao-validado)
- [Cadastro recusado](#cadastro-recusado)
- [`bench migrate` falha no `brazil_compliance`](#bench-migrate-falha-no-brazil_compliance)
- [Versão do frappe-provisioning](#versao-do-frappe-provisioning)

</div>

## Campos do app não aparecem

| Sintoma                                                              | Verifique                                                                                                                                                    |
| -------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Campos ausentes em Company ou Address                                | **País** é `Brasil`. Os campos só aparecem para o Brasil.                                                                                                    |
| Seção Brasil ausente no Item                                         | A seção fica na aba **Imposto**, após a tabela de impostos.                                                                                                  |
| Campo ausente em qualquer DocType                                    | `bench --site <site> execute brazil_compliance.provisioning.plan`. Um `create` indica que o campo não foi aplicado: rode `bench --site <site> migrate`.      |
| Campo com rótulo, posição ou obrigatoriedade diferentes do manifesto | Um Property Setter do **Personalizar Formulário** prevalece sobre o manifesto. Veja [alterações pela interface](custom-fields.md#alteracoes-pela-interface). |

## Rótulos e mensagens em inglês

- O idioma do usuário (ou o padrão do sistema) precisa ser `pt-BR`.
- As traduções do app ficam em `brazil_compliance/locale/pt_BR.po` e são compiladas no `bench build`. Uma instalação com `--skip-assets` não as compila. Para compilar só as do app:

```bash
bench compile-po-to-mo --app brazil_compliance
bench --site <site> clear-cache
```

## CPF ou CNPJ recusado

A mensagem "`<valor>` não é um CPF ou CNPJ válido" indica dígitos verificadores errados ou formato inválido.

- O CPF tem 11 dígitos; sequências repetidas (`111.111.111-11`) são inválidas.
- O CNPJ tem 12 caracteres em `0-9A-Z` e 2 dígitos verificadores numéricos. Letras minúsculas são aceitas e gravadas em maiúsculas.
- Pontos, barras, hífens e espaços são ignorados.

As regras completas estão em [CPF e CNPJ](tax-id.md#regras).

## CPF ou CNPJ não validado

| DocType           | Causa provável                                                                                                              |
| ----------------- | --------------------------------------------------------------------------------------------------------------------------- |
| Company, Supplier | **País** diferente de `Brasil`.                                                                                             |
| Customer          | Sem nenhum endereço (o app avisa ao salvar) ou com o [endereço considerado](tax-id.md#endereco-do-customer) fora do Brasil. |
| Qualquer um       | **CPF/CNPJ** vazio. A validação roda ao salvar o próprio registro: mudar o país do endereço não revalida o Customer.        |

## Cadastro recusado

| Mensagem                                                                    | Causa e solução                                                                                                                                       |
| --------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------- |
| "`<valor>` não é uma UF brasileira"                                         | Use a sigla (`SP`) ou o nome da UF. Veja [regras de endereço](address-rules.md#quando-valida).                                                        |
| "`<valor>` não é um CEP válido: o CEP tem 8 dígitos"                        | Confira o CEP; pontos, hífens e espaços são ignorados.                                                                                                |
| "`<valor>` não é um código IBGE de município válido"                        | O código tem 7 dígitos e começa pelo código da UF, como `3550308`.                                                                                    |
| "`<valor>` não é um telefone brasileiro válido..."                          | Informe um único número com DDD, sem ramal, ou comece com `+` se for de outro país. Veja [telefones](phone.md#numero-invalido).                       |
| "O código IBGE de município ... pertence a ..., não a ..."                  | O código é de outra UF: confira a UF ou o código.                                                                                                     |
| "Com o CRT ..., o regime tributário deve ser Lucro Presumido ou Lucro Real" | Com o CRT 3, escolha Lucro Presumido ou Lucro Real. Veja [regime tributário](tax-regime.md).                                                          |
| "O CNAE ... está repetido: informe-o uma vez, como principal ou secundário" | Remova a repetição na lista de secundários. Veja [CNAE](cnae.md#regras).                                                                              |
| "O ISS não pode ser retido: ..."                                            | A NFS-e não aceita retenção nesse caso. Veja [retenção recusada](iss-calculation.md#retencao-recusada).                                               |
| "A alíquota do ISS não foi calculada: ..."                                  | Falta um dado do Simples Nacional, dito na mensagem, como a receita de um mês. Veja [ISS retido na fatura](simples-nacional.md#iss-retido-na-fatura). |
| "Empresas com a mesma raiz de CNPJ têm um só registro por mês ..."          | O CNPJ novo junta empresas que já têm os mesmos meses do Simples. Exclua os registros repetidos de uma delas e salve de novo.                         |
| "Este não é um arquivo de alíquotas do portal da NFS-e..."                  | Extraia o ZIP e envie o CSV de um estado, sem abri-lo nem salvá-lo numa planilha. Veja [importar](iss-rates.md#importar-do-portal-da-nfs-e).          |
| Regime Tributário só leitura                                                | Com CRT do Simples Nacional, o regime vem do CRT e é gravado ao salvar.                                                                               |

## `bench migrate` falha no `brazil_compliance`

A aplicação dos manifestos roda no `after_migrate`. A mensagem identifica o recurso pelo `id` (`brazil_compliance:company.br_crt`) e pela origem (`brazil_compliance:manifests/company.json#1`).

| Mensagem                                                             | Causa e solução                                                                                                                                                                                          |
| -------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `plan has violations; nothing was applied`                           | Com o [registro de dono](provisioning.md#registro-de-dono) ativo, campos existentes ainda não adotados. Adote-os com `bench --site <site> provisioning adopt --app brazil_compliance --pending --apply`. |
| `provisioning execution lock could not be acquired`                  | Outra execução do frappe-provisioning no mesmo site segurou o lock por mais de 60 segundos. Espere ela terminar e rode o `migrate` de novo.                                                              |
| `execution locks require MariaDB`                                    | O site não usa MariaDB, o único banco de dados suportado. Veja [compatibilidade](compatibility.md).                                                                                                      |
| `brazil_compliance: provisioning did not converge`                   | Um campo ficou diferente do manifesto depois de salvo, por exemplo por um hook de outro app. Compare com `bench --site <site> execute brazil_compliance.provisioning.plan`.                              |
| `brazil_compliance: provisioning state was not settled after commit` | Os campos foram gravados, mas o registro de dono não. Adote os campos pendentes como na primeira linha.                                                                                                  |
| `ModuleNotFoundError: No module named 'frappe_provisioning'`         | As dependências Python do app não foram instaladas. Rode `bench setup requirements`.                                                                                                                     |

<div class="admonition warning" markdown>
<p class="admonition-title">Não assuma que o rollback desfez tudo</p>

O MariaDB confirma alterações de schema quando as executa. Depois de uma falha, campos já criados permanecem. Rode o `plan` para ver o estado real antes de tentar de novo. Detalhes em [falhas depois de mudanças de schema](https://dev-assessoria-tech.github.io/frappe-provisioning/troubleshooting/#failed-apply-after-a-schema-change).

</div>

## Versão do frappe-provisioning

```bash
env/bin/pip show frappe_provisioning
env/bin/pip check
```

A versão instalada precisa estar na faixa de [compatibilidade](compatibility.md). Com o app coordenador instalado numa versão fora da faixa, `bench setup requirements` não falha, mas `pip check` acusa a diferença. Coloque o app coordenador numa tag dentro da faixa.

## Relatar um problema

Se nada acima resolver, abra um [relato de erro](https://github.com/DEV-ASSESSORIA-TECH/brazil-compliance/issues/new/choose) com as versões, o modo do frappe-provisioning, os passos e a mensagem completa, sem dados pessoais.
