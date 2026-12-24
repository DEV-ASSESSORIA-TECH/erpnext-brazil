<div class="br-hero" markdown>

![](assets/brand/symbol.svg){ .br-logo }

# ERPNext Brazil

</div>

Localização brasileira e de código aberto para o ERPNext: cadastros, validações, classificações oficiais e regras tributárias dentro dos recursos nativos, para empresas de serviços no Simples Nacional ou no regime normal.
{ .br-lead }

Para o [ERPNext v16](compatibility.md). O app **não emite notas fiscais**: ele prepara os dados e funciona com qualquer emissor.

[Começar](quick-start.md){ .md-button .md-button--primary } [GitHub](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil){ .md-button }

![Fatura com ISS retido: o app calcula a alíquota de 3,43% e corrige a linha de imposto](assets/screenshots/invoice-iss-withheld.png){ .br-shot .br-cover }

Uma fatura de R$ 1.000,00 com ISS retido no Simples Nacional: o app calcula a alíquota e corrige o imposto. [Veja como](iss.md)
{ .br-caption }

## Explore a documentação

<div class="grid br-paths" markdown>

<div class="card" markdown>

**[Primeiros passos](quick-start.md)**

Da instalação à primeira fatura impressa.

[Instalação](#instalacao) · [Roteiro](quick-start.md)

</div>

<div class="card" markdown>

**[Cadastros](customers-suppliers.md)**

Dados e endereço preenchidos pelo CNPJ e pelo CEP.

[Empresa](company.md) · [Clientes e fornecedores](customers-suppliers.md) · [Endereços](address.md)

</div>

<div class="card" markdown>

**[Serviços e ISS](iss.md)**

Códigos da NFS-e, alíquotas, retenção e impressão.

[Serviços](services.md) · [ISS na fatura](iss.md) · [Alíquotas](iss-rates.md) · [Impostos](iss-taxes.md) · [Impressão](invoice-print.md)

</div>

<div class="card" markdown>

**[Simples Nacional](simples-nacional.md)**

Fator R, alíquota efetiva e avisos de limite.

[Todo mês](simples-nacional.md#informar-a-folha-do-mes) · [PGDAS-D](pgdas-d.md) · [Regras](simples-nacional-rules.md)

</div>

<div class="card" markdown>

**[Administração](provisioning.md)**

Atualização do app, versões e erros comuns.

[Provisionamento](provisioning.md) · [Compatibilidade](compatibility.md) · [Solução de problemas](troubleshooting.md)

</div>

<div class="card" markdown>

**[Desenvolvimento](integrations.md)**

Dados para outros apps e como o projeto funciona.

[Integrações](integrations.md) · [Campos](custom-fields.md) · [Arquitetura](architecture.md) · [Roadmap](roadmap.md)

</div>

</div>

## Instalação

```bash
bench get-app --branch <tag> https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil
bench --site <site> install-app erpnext_brazil
```

Use a tag de uma [release](https://github.com/DEV-ASSESSORIA-TECH/erpnext-brazil/releases) (`v0.1.0`, ...). Requisitos em [compatibilidade](compatibility.md).

A instalação cria os campos customizados e carrega as tabelas oficiais de municípios, CNAE, serviços e NBS. O [frappe-provisioning](https://github.com/DEV-ASSESSORIA-TECH/frappe-provisioning) vem como dependência Python e não precisa ser instalado como app; veja [provisionamento](provisioning.md).

## Escopo

| Pertence a este app                                                               | Não pertence a este app            |
| --------------------------------------------------------------------------------- | ---------------------------------- |
| CPF, CNPJ e Inscrição Estadual e suas validações                                  | Emissão de documentos fiscais      |
| Dados cadastrais e fiscais de empresas, clientes, fornecedores, endereços e itens | Comunicação com provedores fiscais |
| Parâmetros tributários                                                            | Certificados digitais              |
| Extensões ao plano de contas nativo                                               | Integrações com Helpdesk           |
| Tradução pt-BR complementar                                                       | Regras específicas de um cliente   |
