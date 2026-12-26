# Changelog

O que muda para quem usa o app em cada versão. A lista técnica, gerada a partir dos commits, fica no [CHANGELOG.md](https://github.com/DEV-ASSESSORIA-TECH/brazil-compliance/blob/main/CHANGELOG.md).

## 0.13.0 - em preparação

### ✨ Novidades

- **Documentos fiscais no menu BR:** com o [Brazil Compliance DF-e](https://github.com/DEV-ASSESSORIA-TECH/brazil-compliance-dfe) instalado, eles ficam no mesmo menu dos cadastros e impostos.

## 0.12.0 - 26/12/2026

O ERPNext Brazil agora se chama **Brazil Compliance**. As funcionalidades são as mesmas da 0.11.0.

### ⚠️ Ao atualizar

- **Instalação:** o app passa de `erpnext_brazil` para `brazil_compliance`. Para o Frappe é outro app: instale-o num site novo. Não há atualização a partir da 0.11.0. [Instalar](index.md#instalacao)
- **Código e integrações:** troque `erpnext_brazil` por `brazil_compliance` nos imports, nos caminhos da API (`/api/method/...`) e nos comandos do `bench`. Campos, DocTypes e relatórios mantêm os nomes. [Ver as integrações](integrations.md)
- **Endereços:** o repositório e a documentação mudaram para `brazil-compliance`. Os links antigos do GitHub redirecionam; os da documentação, não.

## 0.11.0 - 24/12/2026

Acompanhe o Simples Nacional: alíquota efetiva, ISS retido, limites de receita e os valores para o PGDAS-D.

### ✨ Novidades

- **Alíquota efetiva de cada mês:** RBT12, Fator R, faixa, alíquota e ISS por anexo, a partir das faturas de venda. [Como usar](simples-nacional.md)
- **ISS retido calculado:** no Simples Nacional, a fatura com retenção recebe a alíquota certa, também na linha de imposto. Uma alíquota digitada é mantida. [Ver como funciona](simples-nacional.md#iss-retido-na-fatura)
- **Meses anteriores ao ERPNext:** a receita e a folha de até 14 meses são digitadas numa tela só. [Como preencher](simples-nacional.md#preencher-os-meses-anteriores)
- **Relatório para o PGDAS-D:** receita do mês por anexo, mercado, retenção e município do ISS e administração pública. [Usar o relatório](pgdas-d.md)
- **Avisos de limite:** o app avisa quando a receita do ano se aproxima do sublimite e do limite, ou passa deles. [Quando avisa](simples-nacional.md#avisos-de-limite)
- **Regras de 2027:** as tabelas até 2033 e a nova conta da RBT12 já estão no app e valem na data certa. [Ver as regras](simples-nacional-rules.md)
- **Anexo no serviço e administração pública no cliente:** dois campos novos separam a receita. [Anexo](simples-nacional.md#anexo-do-servico) · [Administração pública](pgdas-d.md#administracao-publica)
- **Modelos de impostos prontos:** a empresa nova já tem os modelos de ISS retido, a recolher e retido de terceiros. [Quando usar cada um](iss-taxes.md#modelos-prontos)

### 🐛 Correções

- **Fatura sem ICMS indevido:** numa empresa nova, a fatura não começa mais com o ICMS de 19% que o ERPNext somava ao preço. [Entenda](iss-taxes.md#modelos-prontos)
- **Totais com centavos:** uma fatura de R$ 965,70 não é mais arredondada para R$ 966,00, na cobrança e na impressão. [Entenda](company-defaults.md#arredondamento)
- **Endereço completo:** número e bairro aparecem nos endereços também quando o setup wizard rodou antes da instalação do app. [Ver o modelo](address-rules.md#modelo-de-endereco)
- **Meses anteriores pelo teclado:** a tecla Tab não perde mais a folha digitada nem leva o próximo valor para a coluna errada. [Como preencher](simples-nacional.md#preencher-os-meses-anteriores)
- **Impostos na instalação:** as empresas sem lançamentos deixam de ter o ICMS de 19% como padrão, que impedia salvar a fatura das outras empresas. [Entenda](iss-taxes.md#empresas-ja-cadastradas)
- **Municípios:** a busca mostra primeiro o nome exato, e todos aparecem com a UF, como `Campinas/SP`. A tabela do IBGE agora é só leitura. [Ver a tabela](municipalities.md)
- **Lista de alíquotas de ISS:** mostra a porcentagem e o município com a UF. [Alíquotas](iss-rates.md)
- **Fatura de venda:** a suspensão do ISS pode ser preenchida antes do primeiro salvamento. [Ver os campos](iss.md#na-fatura-de-venda)
- **Criação de clientes e fornecedores:** o aviso de endereço só aparece se você não o cadastrar, e um nome fantasia como `DIRECAO GERAL` não é mais sugerido como nome. [Como criar](customers-suppliers.md)

### ⚠️ Ao atualizar

- Rode `bench build --app erpnext_brazil` e depois `bench --site <site> migrate`.
- **Empresas do Simples Nacional:** escolha o anexo de cada serviço e preencha os meses anteriores. Sem eles, a alíquota do ISS retido continua sendo digitada. [Por onde começar](simples-nacional.md)
- **Empresas já cadastradas:** ao atualizar, desmarque **Padrão** no `Brazil ICMS 19%`, nos modelos de vendas e de compras. [Como fazer](iss-taxes.md#empresas-ja-cadastradas)
- **Totais em reais:** passam a ter centavos no site todo. Os documentos já enviados não mudam; os rascunhos são recalculados ao salvar. [Entenda](company-defaults.md#arredondamento)

## 0.10.0 - 23/12/2026

Cadastre empresas, clientes, fornecedores e endereços em telas curtas, preenchidas pelo CNPJ e pelo CEP.

### ✨ Novidades

- **Criação de empresa:** só aparecem os dados necessários, em seções; contas, compras e estoque aparecem depois de salvar. [Ver os campos](company.md)
- **Preenchimento automático:** a empresa nova recebe BRL, o plano de contas brasileiro, as contas padrão certas e os feriados nacionais. [Ver o que é preenchido](company.md#o-que-o-app-preenche)
- **Buscar CNPJ:** na Empresa, o botão fica ao lado do CNPJ e traz também a Inscrição Estadual, a data de fundação e o nome. [Como usar](lookups.md#buscar-os-dados-de-um-cnpj)
- **Clientes e fornecedores:** são criados em um diálogo com CNPJ, nome e dados fiscais, sem os dados contábeis. [Ver os campos](customers-suppliers.md)
- **Endereço sem sair da página:** abre depois de cada cadastro, já preenchido pelo CNPJ, e começa pelo CEP. Também cria e edita pela lista de endereços. [Como usar](address.md#cadastrar-um-endereco)
- **Alíquotas de ISS:** a importação e o cadastro à mão são feitos em diálogos, e a importação abre com o resultado. Os arquivos enviados são privados. [Como importar](iss-rates.md#importar-do-portal-da-nfs-e)
- **Impressão da fatura de venda:** modelo em português com razão social, CNPJ, inscrições, endereços completos, ISS e valor por extenso. [Ver o que aparece](invoice-print.md)
- **Resultado da importação de ISS:** mostra só o que importa, com as linhas recusadas em páginas. Ela e as tabelas de CNAE, municípios, serviços e NBS não têm mais comentários, curtida nem barra lateral. [Ver o resultado](iss-rates.md#importar-do-portal-da-nfs-e)
- **CNAEs secundários:** ocupam uma linha, com a quantidade; a lista abre quando você pede.
- **Código IBGE do endereço:** é preenchido pelo município e pela UF.
- **CNPJ com separadores:** aparecem enquanto você digita na Empresa e nos diálogos de criação.
- **BR na barra do ERPNext:** o último item reúne CNAE, municípios, serviços, NBS, alíquotas de ISS e as configurações de consultas.

### 🐛 Correções

- **Municípios sugeridos na importação de ISS:** incluem os dos endereços das empresas. [Como importar](iss-rates.md#importar-do-portal-da-nfs-e)
- A Inscrição Estadual pode ser salva na criação da empresa: a UF vem do município enquanto não há endereço.
- Um fornecedor com Inscrição Estadual pode ser salvo antes do endereço: o app avisa e valida depois.

### ⚠️ Ao atualizar

- Rode `bench build --app erpnext_brazil`, para carregar os diálogos novos, e depois `bench --site <site> migrate`, para reorganizar os formulários e converter os dados.
- O **Indicador de Contribuinte do ICMS** passa a gravar `Contribuinte`, `Contribuinte isento` ou `Não contribuinte` em Empresa, Cliente e Fornecedor. Ajuste relatórios, filtros e integrações que leem `1`, `2` ou `9`. [Obter o código](state-registration.md#indicador-de-contribuinte)
- **Impressão da Sales Invoice:** passa a usar o modelo do app, se o site ainda usa o padrão do ERPNext. [Trocar o modelo](invoice-print.md#trocar-o-modelo)
- Empresas já cadastradas não mudam. Confira as contas padrão delas: o ERPNext pode ter escolhido contas inadequadas. [O que conferir](company-defaults.md#empresas-ja-cadastradas)
- A consulta de CNPJ da Empresa também envia o CNPJ ao CNPJ.ws. Para evitar, escolha `Disabled` em **BR Lookup Settings**. [Provedores](lookups.md#provedores)

## 0.9.0 - 23/12/2026

Calcule o ISS na fatura de venda com a alíquota do município e confira os impostos.

### ✨ Novidades

- **Alíquotas de ISS:** importe o arquivo oficial do portal da NFS-e, só dos municípios que você usa, ou cadastre à mão. [Como importar](iss-rates.md#importar-do-portal-da-nfs-e)
- **ISS na fatura de venda:** o app define o município em que o imposto é devido, a alíquota e o valor. [Ver os campos](iss.md#na-fatura-de-venda)
- **Tributação, suspensão e retenção:** ficam registradas na fatura, e a retenção que a NFS-e não aceita é recusada. [Ver a regra](iss-calculation.md#retencao-recusada)
- **Conferência dos impostos:** a fatura avisa quando o modelo de impostos não bate com o ISS calculado. [Como ativar](iss-calculation.md#conferencia-dos-impostos)

### 🐛 Correções

- A matriz é encontrada mesmo quando o CNPJ dela foi gravado com um separador antes do primeiro dígito.

### ⚠️ Ao atualizar

- Rode `bench --site <site> migrate` para criar os campos e as tabelas.
- Importe ou cadastre as alíquotas: até lá, a fatura de serviço no regime normal avisa e é salva sem elas.
- Os lançamentos contábeis não mudam: continuam vindo dos seus modelos de impostos.

## 0.8.0 - 22/12/2026

Guarde no cliente os dados do cartão CNPJ e saiba qual é a matriz de cada filial.

### ✨ Novidades

- **Matriz e filial:** o Customer informa o tipo de estabelecimento, e o app liga a filial à matriz quando as duas são clientes. [Ver as regras](cnpj-registration.md#matriz-da-filial)
- **Situação cadastral e data de abertura:** ficam gravadas no Customer e podem ser lidas pela API. A situação não bloqueia vendas. [Ver os campos](cnpj-registration.md#campos)
- **Buscar CNPJ:** traz esses dados junto com os demais. [Como usar](lookups.md#buscar-os-dados-de-um-cnpj)

### ⚠️ Ao atualizar

- Rode `bench --site <site> migrate` para criar os campos.
- Clientes já cadastrados ficam com os campos vazios até uma nova consulta ou importação.

## 0.7.0 - 22/12/2026

Classifique os serviços que você vende com os códigos oficiais da NFS-e.

### ✨ Novidades

- **Código de tributação nacional:** escolha o serviço na lista oficial da NFS-e e o app preenche o item da LC 116. [Como preencher](services.md#no-item)
- **NBS:** escolha o código na tabela oficial, com os relacionados ao serviço no topo da busca. [Como preencher](services.md#no-item)
- **Local do ISS:** a tabela de serviços informa se o imposto é devido no município do prestador, da prestação ou do tomador. [Ver a regra](service-tables.md#local-em-que-o-iss-e-devido)

### ⚠️ Ao atualizar

- Rode `bench --site <site> migrate` para criar os campos e carregar as tabelas.
- O **Código de Serviço (LC 116)** do Item passa a ser só leitura. Valores já digitados continuam até você escolher o código nacional.
- A seção **Brasil** do Item aparece só quando **Maintain Stock** está desmarcado.

## 0.6.0 - 22/12/2026

Telefones brasileiros sempre no mesmo formato, sem precisar digitar o `+55`.

### ✨ Novidades

- **Telefones padronizados:** digite só o DDD e o número em Address, Company, Contact e Lead. O app confere o formato e grava como `+55 11 98765-4321`. [Como digitar](phone.md#como-digitar)
- **Nono dígito:** celulares antigos, sem o 9, são completados ao salvar, com um aviso no canto da tela.
- **Telefone no Buscar CNPJ:** o número da Receita pode ser aplicado na Company e já vem no endereço criado. [Como usar](lookups.md#buscar-os-dados-de-um-cnpj)

### ⚠️ Ao atualizar

- Um telefone brasileiro inválido, como um número sem DDD ou com ramal, passa a ser recusado quando for incluído ou alterado, também pela API e pela importação. [Exceções](phone.md#numero-invalido)
- Os telefones já cadastrados não mudam até serem alterados.

## 0.5.0 - 22/12/2026

Preencha cadastros a partir do CNPJ e do CEP, sem digitar tudo.

### ✨ Novidades

- **Buscar CNPJ:** traz razão social, nome fantasia, CNAEs e e-mail para Company, Customer e Supplier, e mostra a situação cadastral e a opção pelo Simples Nacional. Você compara com o que já está preenchido e escolhe o que aplicar. Também cria o endereço da empresa. [Como usar](lookups.md#buscar-os-dados-de-um-cnpj)
- **Buscar CEP:** preenche rua, bairro e município no endereço. [Como usar](lookups.md#buscar-o-endereco-de-um-cep)
- **Provedores configuráveis:** em **BR Lookup Settings**, escolha o serviço principal e o reserva, ou desative as consultas. [Provedores](lookups.md#provedores)
- **Origem registrada:** o cadastro guarda de onde vieram os dados e quando.

### ⚠️ Ao atualizar

- Rode `bench --site <site> migrate` para criar os campos e a tela de configuração.
- O servidor precisa acessar `opencep.com`, `brasilapi.com.br`, `minhareceita.org` e `api.opencnpj.org`. Sem acesso, o cadastro manual continua funcionando.

## 0.4.0 - 22/12/2026

Registre a atividade econômica de empresas, clientes e fornecedores.

### ✨ Novidades

- **Tabela de CNAE:** as 1.332 subclasses da CNAE 2.3, do IBGE, com busca por código ou descrição. [CNAE](cnae.md)
- **CNAE principal e secundários:** em Company, Customer e Supplier, sem repetição e sem obrigar o preenchimento.

### ⚠️ Ao atualizar

- Rode `bench --site <site> migrate` para carregar a tabela e criar os campos.

## 0.3.0 - 22/12/2026

Nomes, Inscrição Estadual e clientes validados pelo endereço.

### ✨ Novidades

- **Razão social e nome fantasia:** em Company, Customer e Supplier. O nome nativo continua sendo o nome do dia a dia. Um cadastro com CNPJ e sem razão social gera um aviso, sem bloquear. [Nomes](names.md)
- **Inscrição Estadual:** validada e formatada conforme a UF, com o indicador de contribuinte do ICMS. [Inscrição Estadual](state-registration.md)
- **Cliente validado pelo país do endereço:** vale o endereço principal ou outro vinculado. Sem endereço, o app avisa e salva. [Endereço do Customer](tax-id.md#endereco-do-customer)

### ⚠️ Ao atualizar

- Rode `bench --site <site> migrate` para criar os campos.
- Um cliente com endereço vinculado no Brasil passa a ter o CPF ou CNPJ conferido ao salvar, mesmo sem endereço principal definido.

## 0.2.0 - 21/12/2026

Endereços conferidos com a tabela oficial de municípios.

### ✨ Novidades

- **Municípios do IBGE:** os 5.571 municípios, com código e UF. [Municípios](municipalities.md)
- **Validação de endereço:** o código IBGE precisa existir e corresponder à cidade e à UF informadas. [Endereços](address.md)

### ⚠️ Ao atualizar

- Rode `bench --site <site> migrate` para carregar a tabela.
- Endereços com código IBGE incompatível com a cidade ou a UF são recusados quando forem salvos de novo.

## 0.1.0 - 17/12/2026

Primeira versão: a base dos cadastros brasileiros no ERPNext.

### ✨ Novidades

- **CPF e CNPJ:** validados e formatados ao salvar, inclusive o CNPJ alfanumérico. [CPF e CNPJ](tax-id.md)
- **Dados fiscais da empresa:** inscrição municipal, CRT, regime tributário e regime especial de tributação. [Regime tributário](tax-regime.md)
- **Clientes e fornecedores:** inscrição municipal, e-mail para documentos fiscais e, no fornecedor, a opção pelo Simples Nacional. [Campos customizados](custom-fields.md)
- **Endereços:** número, bairro e código IBGE, UF e CEP validados e modelo de endereço brasileiro. [Endereços](address.md)
- **Serviços:** código da LC 116 e código de tributação municipal no Item.
- **ISS:** guia de configuração com os modelos de impostos nativos. [Configurar os impostos](iss-taxes.md)
- **Interface em português:** rótulos e mensagens do app em pt-BR.
