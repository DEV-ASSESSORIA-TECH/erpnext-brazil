<h1 class="br-hero">
<svg xmlns="http://www.w3.org/2000/svg" width="700" height="200" viewBox="25 0 700 200" role="img" aria-labelledby="title desc">
  <title id="title">Brazil Compliance</title>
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
    <text class="name" x="218" y="97" font-size="54" font-weight="700" letter-spacing="-1.8">Brazil Compliance</text>
    <text class="tagline" x="220" y="140" font-size="24" font-weight="400">Localização brasileira para o ERPNext.</text>
  </g>
</svg>
</h1>

Cadastros, validações, classificações oficiais e regras tributárias dentro dos recursos nativos do ERPNext, para empresas de serviços no Simples Nacional ou no regime normal.

Para o [ERPNext v16](compatibility.md). O app **não emite notas fiscais**: ele prepara os dados e funciona com qualquer emissor. A emissão fica em outro app, o [Brazil Compliance DF-e](https://github.com/DEV-ASSESSORIA-TECH/brazil-compliance-dfe), em desenvolvimento.

[Começar](quick-start.md){ .md-button .md-button--primary } [GitHub](https://github.com/DEV-ASSESSORIA-TECH/brazil-compliance){ .md-button }

![Fatura com ISS retido: o app calcula a alíquota de 3,43% e corrige a linha de imposto](assets/screenshots/invoice-iss-withheld.png){ .br-shot .br-cover }

Uma fatura de R$ 1.000,00 com ISS retido no Simples Nacional: o app calcula a alíquota e corrige o imposto. [Veja como](iss.md)
{ .br-caption }

## Explore a documentação

<div class="grid" markdown>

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
bench get-app --branch <tag> https://github.com/DEV-ASSESSORIA-TECH/brazil-compliance
bench --site <site> install-app brazil_compliance
```

Troque `<tag>` pela [release](https://github.com/DEV-ASSESSORIA-TECH/brazil-compliance/releases) mais recente. Requisitos em [compatibilidade](compatibility.md).

A instalação cria os campos customizados e carrega as tabelas oficiais de municípios, CNAE, serviços, NBS e Simples Nacional. O [frappe-provisioning](https://github.com/DEV-ASSESSORIA-TECH/frappe-provisioning) vem como dependência Python e não precisa ser instalado como app; veja [provisionamento](provisioning.md).

## Escopo

| Pertence a este app                                                               | Não pertence a este app            |
| --------------------------------------------------------------------------------- | ---------------------------------- |
| CPF, CNPJ e Inscrição Estadual e suas validações                                  | Emissão de documentos fiscais      |
| Dados cadastrais e fiscais de empresas, clientes, fornecedores, endereços e itens | Comunicação com provedores fiscais |
| Parâmetros tributários                                                            | Certificados digitais              |
| Extensões ao plano de contas nativo                                               | Integrações com Helpdesk           |
| Tradução pt-BR complementar                                                       | Regras específicas de um cliente   |
