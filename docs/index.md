<div class="br-hero">
<svg xmlns="http://www.w3.org/2000/svg" width="652" height="200" viewBox="25 0 652 200" role="img" aria-labelledby="title desc">
  <title id="title">ERPNext Brazil</title>
  <desc id="desc">A validation mark over a record line, in a green-to-blue transition. Localização brasileira para o ERPNext.</desc>
  <defs>
    <linearGradient id="local" x1="0" x2="1"><stop offset=".2" stop-color="#10B981"/><stop offset=".9" stop-color="#3B82F6"/></linearGradient>
    <style>
      .name { fill: #172033; }
      .tagline { fill: #526176; }
      @media (prefers-color-scheme: dark) { .name { fill: #F1F5F9; } .tagline { fill: #94A3B8; } }
    </style>
  </defs>
  <g transform="translate(20 20) scale(1.25)" fill="none">
    <path d="M20 58L48 86L108 26 M20 108H108" stroke="url(#local)" stroke-width="15" stroke-linecap="round" stroke-linejoin="round"/>
  </g>
  <g font-family="Inter, Arial, sans-serif">
    <text class="name" x="218" y="97" font-size="54" font-weight="700" letter-spacing="-1.8">ERPNext Brazil</text>
    <text class="tagline" x="220" y="140" font-size="24" font-weight="400">Localização brasileira para o ERPNext.</text>
  </g>
</svg>
</div>

# Cadastre. Valide. Configure.

Campos, validações e parâmetros que fazem o ERPNext entender o contexto brasileiro. O app não emite documentos fiscais e funciona com qualquer provedor fiscal, ou sem nenhum.

## O que o app faz

<div class="grid" markdown>

<div class="card" markdown>

**Campos customizados**

Razão social, nome fantasia, inscrições estadual e municipal, indicador de contribuinte, CRT, regime tributário, código IBGE, número, bairro e códigos de serviço em Company, Customer, Supplier, Address e Item.

[Ver os campos](custom-fields.md)

</div>

<div class="card" markdown>

**Nome comum, razão social e nome fantasia**

Três nomes em Company, Customer e Supplier, e a razão social disponível para impressão e integrações.

[Ver os nomes](names.md)

</div>

<div class="card" markdown>

**CPF e CNPJ**

Validação e formatação do campo nativo `tax_id`, incluindo o CNPJ alfanumérico.

[Ver as regras](tax-id.md)

</div>

<div class="card" markdown>

**Inscrição Estadual**

Validação por UF e formatação da inscrição estadual; indicador opcional de contribuinte do ICMS.

[Ver as regras](state-registration.md)

</div>

<div class="card" markdown>

**Endereços**

UF, CEP e código IBGE validados e formatados, e o modelo de endereço brasileiro.

[Ver as regras](address.md)

</div>

<div class="card" markdown>

**Telefones**

Telefones brasileiros validados e gravados num formato único, com o `+55` e o nono dígito incluídos ao salvar.

[Ver as regras](phone.md)

</div>

<div class="card" markdown>

**Empresa**

Criação com poucos campos, plano de contas brasileiro com as contas padrão certas e feriados nacionais.

[Ver o que é preenchido](company.md)

</div>

<div class="card" markdown>

**Clientes e fornecedores**

Criação em diálogos curtos, com os dados do CNPJ e o endereço, sem os campos contábeis.

[Ver como criar](customers-suppliers.md)

</div>

<div class="card" markdown>

**CNAE**

CNAE principal e secundários, escolhidos na tabela oficial do IBGE.

[Ver o CNAE](cnae.md)

</div>

<div class="card" markdown>

**Consultas cadastrais**

Endereço a partir do CEP e dados cadastrais a partir do CNPJ, por um botão, com confirmação antes de preencher.

[Ver as consultas](lookups.md)

</div>

<div class="card" markdown>

**Regime tributário**

Regime coerente com o CRT, situação no Simples Nacional e regime especial municipal.

[Ver o regime](tax-regime.md)

</div>

<div class="card" markdown>

**Cartão CNPJ**

Matriz ou filial, data de abertura e situação cadastral no Customer.

[Ver os dados do cartão](cnpj-registration.md)

</div>

<div class="card" markdown>

**Serviços**

Código nacional da NFS-e, item da LC 116 e NBS no Item, escolhidos nas tabelas oficiais.

[Ver os serviços](services.md)

</div>

<div class="card" markdown>

**ISS**

Município, alíquota, retenção e valor do ISS na fatura de venda, conferidos com os modelos de impostos nativos.

[Ver o ISS na fatura](iss.md#na-fatura-de-venda)

</div>

<div class="card" markdown>

**Tradução pt-BR**

Rótulos dos campos e mensagens do app em português.

[Conferir as traduções](troubleshooting.md#rotulos-e-mensagens-em-ingles)

</div>

</div>

## Instalação

```bash
bench get-app --branch <tag> https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil
bench --site <site> install-app erpnext_brazil
```

Use a tag de uma [release](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/releases) (`v0.1.0`, ...). Requisitos em [compatibilidade](compatibility.md).

A instalação cria os campos customizados e carrega as tabelas versionadas de municípios e CNAE do IBGE. O [frappe-provisioning](https://github.com/DEV-ASSESSORIA-TECH/frappe-provisioning) vem como dependência Python e não precisa ser instalado como app; veja [provisionamento](provisioning.md).

<div class="admonition tip" markdown>
<p class="admonition-title">Continue daqui</p>

O guia de [primeiros passos](quick-start.md) cadastra uma empresa, um cliente e um serviço com os campos e as validações do app.

</div>

## Escopo

| Pertence a este app                                                               | Não pertence a este app            |
| --------------------------------------------------------------------------------- | ---------------------------------- |
| CPF, CNPJ e Inscrição Estadual e suas validações                                  | Emissão de documentos fiscais      |
| Dados cadastrais e fiscais de empresas, clientes, fornecedores, endereços e itens | Comunicação com provedores fiscais |
| Parâmetros tributários                                                            | Certificados digitais              |
| Extensões ao plano de contas nativo                                               | Integrações com Helpdesk           |
| Tradução pt-BR complementar                                                       | Regras específicas de um cliente   |

## Referências

[Municípios IBGE](municipalities.md) · [Glossário](glossary.md) · [Arquitetura](architecture.md) · [Compatibilidade](compatibility.md) · [Automação](automation.md) · [Fontes externas](sources.md) · [Roadmap](roadmap.md) · [Changelog](changelog.md)
