# Provisionamento

Os [campos customizados](custom-fields.md) são declarados em JSON, em `brazil_compliance/manifests/`, e aplicados pelo [frappe-provisioning](https://github.com/DEV-ASSESSORIA-TECH/frappe-provisioning). Ele é uma dependência Python do app, declarada no `pyproject.toml` (modo embutido): não é preciso instalá-lo como app.

<div class="admonition tip" markdown>
<p class="admonition-title">Em resumo</p>

A instalação e todo `bench migrate` aplicam os manifestos deste app. Não há comando extra para rodar depois de atualizar o app.

</div>

## Quando os manifestos são aplicados

| Momento                                             | Hook            | O que acontece                                                                                                                                                                                                                                                                                                                                                                                     |
| --------------------------------------------------- | --------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `bench --site <site> install-app brazil_compliance` | `after_install` | Cria os campos, carrega os snapshots versionados de municípios, CNAE, serviços, NBS e Simples Nacional e define a [impressão da fatura](invoice-print.md#trocar-o-modelo), o [arredondamento em reais](company-defaults.md#arredondamento), o [modelo de endereço](address-rules.md#modelo-de-endereco) e os [impostos padrão](iss-taxes.md#empresas-ja-cadastradas) das empresas sem lançamentos. |
| `bench --site <site> migrate`                       | `after_migrate` | Sincroniza os campos com os manifestos e converge as tabelas de municípios, CNAE, serviços, NBS e Simples Nacional com os snapshots. Num site já atualizado, não grava alterações. Veja [Municípios IBGE](municipalities.md), [CNAE](cnae.md), [serviços](service-tables.md#tabelas) e [Simples Nacional](simples-nacional-rules.md#tabelas).                                                      |

Cada aplicação:

- lê só os manifestos do `brazil_compliance`; manifestos de outros apps não são tocados;
- usa o lock de execução do frappe-provisioning e espera até 60 segundos por outra execução no mesmo site;
- sincroniza as tabelas de referência na mesma execução;
- faz commit no fim e rollback em caso de erro;
- imprime o plano aplicado (`Plan: 0 to create, 0 to update, 10 unchanged, 0 violations.`).

<div class="admonition warning" markdown>
<p class="admonition-title">Falhas interrompem a instalação ou a migração</p>

Violações, um site que não converge ou um erro do Frappe interrompem o comando. O MariaDB confirma alterações de schema no momento em que as executa, então o rollback não desfaz campos já criados. Veja [solução de problemas](troubleshooting.md#bench-migrate-falha-no-brazil_compliance).

</div>

## Comandos

| Ação                                                         | Comando                                                            |
| ------------------------------------------------------------ | ------------------------------------------------------------------ |
| Ver as diferenças entre os manifestos e o site, sem escrever | `bench --site <site> execute brazil_compliance.provisioning.plan`  |
| Aplicar sem rodar o `migrate`                                | `bench --site <site> execute brazil_compliance.provisioning.apply` |

## Com o frappe-provisioning instalado como app

O app coordenador do frappe-provisioning lê os mesmos manifestos, pelo hook `provisioning_manifests`. Os comandos `bench --site <site> provisioning plan` e `provisioning apply` incluem os campos deste app junto com os de outros apps.

- O dono dos recursos é o mesmo (`brazil_compliance`) nos dois modos, e o lock de execução serializa as duas formas de aplicar.
- Num site igual aos manifestos, aplicar de novo não escreve nada.
- O app instalado precisa ter uma versão dentro da faixa do `pyproject.toml` (ver [compatibilidade](compatibility.md)). Fora dela, `bench setup requirements` não falha, e a versão que fica instalada depende da ordem dos apps. Para conferir: `env/bin/pip check`.

## Registro de dono

Com o registro de dono ativo (`provisioning_state_backend` igual a `frappe`, que exige o app coordenador instalado), cada campo criado fica registrado com o dono `brazil_compliance`.

Campos que já existiam sem dono registrado bloqueiam a aplicação, e o `bench migrate` falha sem alterar nada. Para adotá-los, sem mudar os valores:

```bash
bench --site <site> provisioning adopt --app brazil_compliance --pending
bench --site <site> provisioning adopt --app brazil_compliance --pending --apply
bench --site <site> migrate
```

O primeiro comando só mostra o que será adotado. Veja [adoção explícita](https://dev-assessoria-tech.github.io/frappe-provisioning/recipes/#adopt-an-existing-resource).

## Manifestos

Cada campo é um recurso `custom_field` com política `managed`, um `id` no formato `<doctype>.<fieldname>` e `depends_on` quando o campo é posicionado após outro campo do app.

A organização do [formulário da Company](company.md) usa Property Setters com política `default`: são criados quando não existem, e o que o site mudar depois é mantido. Um Property Setter com a mesma política mostra os [modelos de impressão](invoice-print.md) com o nome traduzido. A ordem dos campos (`field_order`) é um recurso `document`, porque o tipo `property_setter` só aceita propriedades da definição do DocType.

```json title="brazil_compliance/manifests/address.json"
{
	"$schema": "https://raw.githubusercontent.com/DEV-ASSESSORIA-TECH/frappe-provisioning/v0.6.0/frappe_provisioning/schemas/manifest-v1.schema.json",
	"policy": "managed",
	"resources": [
		{
			"type": "custom_field",
			"id": "address.br_address_number",
			"spec": {
				"dt": "Address",
				"fieldname": "br_address_number",
				"fieldtype": "Data",
				"label": "Number",
				"insert_after": "address_line1",
				"depends_on": "eval:doc.country == 'Brazil'"
			}
		},
		{
			"type": "custom_field",
			"id": "address.br_neighborhood",
			"depends_on": ["address.br_address_number"],
			"spec": {
				"dt": "Address",
				"fieldname": "br_neighborhood",
				"fieldtype": "Data",
				"label": "Neighborhood",
				"insert_after": "br_address_number",
				"depends_on": "eval:doc.country == 'Brazil'"
			}
		}
	]
}
```

O `depends_on` do recurso define a ordem de aplicação; o `depends_on` dentro de `spec` é o atributo do Frappe que controla quando o campo aparece. O formato completo está no [formato de manifesto](https://dev-assessoria-tech.github.io/frappe-provisioning/manifest-format/) do frappe-provisioning.
