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

# Cadastre. Fature. Confira.

O ERPNext com CNPJ, endereço, serviços, ISS e Simples Nacional do jeito brasileiro. O app não emite documentos fiscais e funciona com qualquer provedor fiscal, ou sem nenhum.

<div class="br-tour" markdown>

<div markdown>

![Diálogo Novo Cliente preenchido pela busca do CNPJ](assets/screenshots/customer-creation.png){ .br-shot }

**Digite o CNPJ.** O cadastro e o endereço vêm preenchidos. [Clientes](customers-suppliers.md)

</div>

<div markdown>

![Mês com o Fator R, a RBT12 e as alíquotas de cada anexo](assets/screenshots/simples-month.png){ .br-shot }

**Acompanhe o Simples.** Fator R, alíquota efetiva e ISS de cada mês. [Simples Nacional](simples-nacional.md)

</div>

<div markdown>

![Fatura impressa com ISS retido e valor por extenso](assets/screenshots/invoice-print.png){ .br-shot }

**Fature o serviço.** O ISS calculado e a fatura pronta para imprimir. [ISS na fatura](iss.md)

</div>

</div>

[Veja o roteiro completo, da instalação à fatura impressa](quick-start.md){ .md-button .md-button--primary }

## O que o app faz

<div class="grid" markdown>

<div class="card" markdown>

**Cadastros**

Empresas, clientes, fornecedores e endereços criados em telas curtas, com CPF, CNPJ, Inscrição Estadual, CEP e telefones validados.

[Empresa](company.md) · [Clientes e fornecedores](customers-suppliers.md) · [Endereços](address.md)

</div>

<div class="card" markdown>

**Consultas de CEP e CNPJ**

Endereço e dados cadastrais buscados em serviços públicos por um botão, com confirmação antes de gravar.

[Usar as consultas](lookups.md)

</div>

<div class="card" markdown>

**Serviços e ISS**

Códigos oficiais da NFS-e no Item e município, alíquota, retenção e valor do ISS na fatura de venda.

[Serviços](services.md) · [ISS na fatura](iss.md) · [Configurar os impostos](iss-taxes.md) · [Impressão](invoice-print.md)

</div>

<div class="card" markdown>

**Simples Nacional**

Receita acumulada, Fator R, alíquota efetiva e ISS de cada mês, avisos de limite e a receita separada para o PGDAS-D.

[Usar](simples-nacional.md) · [PGDAS-D](pgdas-d.md) · [Regras](simples-nacional-rules.md)

</div>

<div class="card" markdown>

**Administração**

Atualização dos campos e tabelas do app, versões verificadas e solução dos erros mais comuns.

[Provisionamento](provisioning.md) · [Solução de problemas](troubleshooting.md)

</div>

<div class="card" markdown>

**Integrações**

Dados prontos para modelos de impressão, emissores de nota e outros apps, em Python e pela API REST.

[Ler os dados](integrations.md) · [Campos](custom-fields.md)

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
