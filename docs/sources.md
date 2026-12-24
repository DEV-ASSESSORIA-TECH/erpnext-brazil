# Fontes externas

Dados, serviços, normas, bibliotecas e projetos de terceiros que o app usa ou que orientam o seu desenvolvimento.

## Dados e APIs

Usados pelo app:

| Fonte                                                                                               | Uso                                                                               |
| --------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------- |
| [API de Localidades do IBGE](https://servicodados.ibge.gov.br/api/docs/localidades)                 | Tabela de [municípios](municipalities.md)                                         |
| [API CNAE do IBGE](https://servicodados.ibge.gov.br/api/docs/CNAE)                                  | Tabela de [CNAE](cnae.md#tabela-br-cnae)                                          |
| [Anexos da NFS-e](https://www.gov.br/nfse/pt-br/biblioteca/documentacao-tecnica/documentacao-atual) | Lista nacional de [serviços](services.md), NBS e local do ISS                     |
| [Alíquotas dos municípios na NFS-e](https://www.gov.br/nfse/pt-br/biblioteca/aliquotas)             | [Alíquotas de ISS](iss-rates.md), importadas pelo usuário; o app não as distribui |
| [OpenCEP](https://github.com/SeuAliado/OpenCEP)                                                     | Provedor principal da [consulta de CEP](lookups.md#provedores)                    |
| [BrasilAPI](https://brasilapi.com.br/docs)                                                          | Provedor reserva da consulta de CEP                                               |
| [Minha Receita](https://github.com/cuducos/minha-receita)                                           | Provedor principal da [consulta de CNPJ](lookups.md#buscar-os-dados-de-um-cnpj)   |
| [OpenCNPJ](https://github.com/Hitmasu/OpenCNPJ)                                                     | Provedor reserva da consulta de CNPJ                                              |
| [CNPJ.ws](https://www.cnpj.ws)                                                                      | [Inscrição Estadual da Company](lookups.md#buscar-os-dados-de-um-cnpj)            |
| [holidays](https://github.com/vacanza/holidays)                                                     | [Feriados nacionais](company-defaults.md#feriados-nacionais)                      |

Os dois provedores de CNPJ publicam os [dados abertos do CNPJ](https://www.gov.br/receitafederal/pt-br/assuntos/orientacao-tributaria/cadastros/consultas/dados-publicos-cnpj) da Receita Federal.

Avaliados e não usados:

| Fonte                                                                                                                                                  | Motivo                                                     |
| ------------------------------------------------------------------------------------------------------------------------------------------------------ | ---------------------------------------------------------- |
| [ViaCEP](https://viacep.com.br)                                                                                                                        | A BrasilAPI já cobre a falha do provedor principal         |
| CNPJá e ReceitaWS                                                                                                                                      | O acesso gratuito é limitado a poucas consultas por minuto |
| [Tabela NBS do MDIC](https://www.gov.br/mdic/pt-br/assuntos/sdic/comercio-e-servicos/nbs-nomenclatura-brasileira-de-servicos/arquivos/nbs2-0.csv/view) | Tem códigos que a NFS-e não aceita                         |

## Normas e documentação oficial

| Documento                                                                                                                                   | Assunto                                                                                                            |
| ------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------ |
| [Lei Complementar 116/2003](https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp116.htm)                                                      | ISS e lista de serviços; veja [regras do ISS](iss-rules.md)                                                        |
| [Lei Complementar 123/2006](https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp123.htm)                                                      | Simples Nacional                                                                                                   |
| [Resolução CGSN 140/2018](https://normasinternet2.receita.fazenda.gov.br/#/consulta/externa/92278)                                          | Regulamento do Simples Nacional, com as Resoluções 190 e 196/2026; veja [regras](simples-nacional-rules.md#fontes) |
| [Lei Complementar 214/2025](https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp214.htm)                                                      | IBS, CBS e Imposto Seletivo                                                                                        |
| [Lei 12.741/2012](https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2012/lei/l12741.htm)                                                  | Total aproximado de tributos na nota                                                                               |
| [CNPJ alfanumérico](https://www.gov.br/receitafederal/pt-br/acesso-a-informacao/acoes-e-programas/programas-e-atividades/cnpj-alfanumerico) | Formato e dígitos verificadores; veja [CPF e CNPJ](tax-id.md)                                                      |
| [Plano de Numeração Brasileiro](https://www.gov.br/anatel/pt-br/regulado/numeracao/plano-de-numeracao-brasileiro)                           | Formato dos telefones, da Anatel; veja [telefones](phone.md)                                                       |
| [Documentação técnica da NFS-e](https://www.gov.br/nfse/pt-br/biblioteca/documentacao-tecnica)                                              | Leiautes e tabelas da NFS-e de padrão nacional                                                                     |

## Bibliotecas

| Biblioteca                                                                        | Uso                                                                                         |
| --------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------- |
| [frappe-provisioning](https://github.com/DEV-ASSESSORIA-TECH/frappe-provisioning) | Cria os campos customizados e o modelo de endereço; veja [provisionamento](provisioning.md) |
| [erpbrasil.base](https://github.com/erpbrasil/erpbrasil.base)                     | Valida a [Inscrição Estadual](state-registration.md) por UF                                 |
| [phonenumbers](https://github.com/daviddrysdale/python-phonenumbers)              | Plano de numeração dos [telefones](phone.md); acompanha o Frappe                            |

Avaliada e não usada: [brazilcep](https://github.com/mstuttgart/brazilcep), porque exige uma versão de `requests` incompatível com o Frappe v16 e não devolve o código IBGE.

## Projetos de referência

Nenhum é dependência do app.

| Projeto                                                                                            | Referência para                                                                                                                                             |
| -------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [India Compliance](https://github.com/resilient-tech/india-compliance)                             | Arquitetura de localização no Frappe                                                                                                                        |
| [OCA/l10n-brazil](https://github.com/OCA/l10n-brazil)                                              | Modelagem fiscal brasileira, no Odoo                                                                                                                        |
| [iDempiere LBR](https://github.com/KenosSGI/org.kenos.idempiere.lbr)                               | Matrizes tributárias                                                                                                                                        |
| [ERPNext Fiscal BR](https://github.com/brunoobueno/erpnext_fiscal_br)                              | Emissão fiscal no ERPNext                                                                                                                                   |
| [Calculadora da Receita Federal](https://github.com/ReceitaFederal/calculadora-rtc-regime-regular) | Cálculo oficial da CBS, do IBS e do Imposto Seletivo; há também a do [Simples Nacional](https://github.com/ReceitaFederal/calculadora-rtc-simples-nacional) |
| [nfelib](https://github.com/akretion/nfelib)                                                       | Documentos fiscais em XML, fora do [escopo](index.md#escopo) do app                                                                                         |
| [BrazilFiscalReport](https://github.com/Engenere/BrazilFiscalReport)                               | Impressão de documentos fiscais, fora do escopo do app                                                                                                      |
| motor_tributario_py                                                                                | Cálculo de tributos em Python                                                                                                                               |
