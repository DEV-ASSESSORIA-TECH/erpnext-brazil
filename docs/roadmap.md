# Roadmap

Funcionalidades planejadas. Nada listado aqui existe. Uma funcionalidade sai deste arquivo no mesmo commit que a implementa e documenta.

## Cadastros para NFS-e no Simples Nacional

Campos criados por manifestos do [frappe-provisioning](https://github.com/DEV-ASSESSORIA-TECH/frappe-provisioning). Dependem do motor de provisionamento e da inclusão de `frappe_provisioning` em `required_apps`.

- **Company:** inscrição municipal, CRT, regime tributário, código IBGE do município.
- **Address:** número, bairro, código IBGE do município.
- **Item:** código de serviço (LC 116), código de tributação municipal.
- Campos como texto simples, sem tabelas de referência.

## Validações

- CPF e CNPJ (numérico e alfanumérico) no `tax_id` de Company, Customer e Supplier.

## Tributação

- Documentação de como configurar o ISS com os modelos nativos (Item Tax Template e Sales Taxes and Charges Template).

## Tradução

- Tradução pt-BR dos textos do app.

## Depois da primeira versão

- Inscrição estadual.
- Produtos: NCM, CEST, origem e unidades tributáveis.
- Serviços: NBS.
- Tabelas de referência: municípios IBGE, LC 116.
- Consultas cadastrais: CNPJ, CEP e municípios.
- Extensões ao plano de contas nativo do ERPNext.
- IBS e CBS.
- Tributação complexa por API externa (avaliar Avalara AvaTax).
