app_name = "brazil_compliance"
app_title = "Brazil Compliance"
app_publisher = "ASSESSORIA TECNOLOGIA E GESTÃO"
app_description = "Brazilian localization for ERPNext"
app_email = "contato@assessoriatech.com"
app_license = "apache-2.0"

required_apps = ["frappe/erpnext"]

# frappe_provisioning is a Python dependency (pyproject.toml), not a required app.
after_install = [
	"brazil_compliance.provisioning.apply",
	"brazil_compliance.printing.set_default_print_format",
	"brazil_compliance.site_defaults.set_site_defaults",
	"brazil_compliance.site_defaults.unset_default_tax_templates",
]
after_migrate = ["brazil_compliance.provisioning.apply", "brazil_compliance.menu.sync_menu"]

# Other apps add items to the BR menu with the `brazil_menu_items` hook. These also run for this app.
after_app_install = "brazil_compliance.menu.sync_menu"
after_app_uninstall = "brazil_compliance.menu.sync_menu_after_uninstall"

# Search of the municipalities in every link field: the exact name comes first.
standard_queries = {"BR Municipality": "brazil_compliance.municipalities.search_municipalities"}

provisioning_manifests = ["manifests"]

# DocTypes the manifests may create with the `document` resource type.
# Property Setter: only for `field_order`, which the `property_setter` type does not accept.
provisioning_document_doctypes = ["Address Template", "Property Setter"]

# Icon of the app in the ERPNext rail, where `dock/` mounts it.
app_include_icons = ["/assets/brazil_compliance/icons/icons.svg"]

# Available in print formats and other Jinja templates.
jinja = {
	"methods": [
		"brazil_compliance.legal_name.get_legal_name",
		"brazil_compliance.printing.get_amount_in_words",
	]
}

# Lookups and the creation dialogs of Address, Customer, Supplier and BR ISS Rate Import.
app_include_js = "brazil_compliance.bundle.js"
app_include_css = "brazil_compliance.bundle.css"

# The lookup buttons are shown when lookups are enabled in BR Lookup Settings.
extend_bootinfo = "brazil_compliance.lookups.set_bootinfo"
doctype_js = {
	"Address": "public/js/address.js",
	"Company": ["public/js/cnpj_form.js", "public/js/company.js"],
	"Customer": ["public/js/cnpj_form.js", "public/js/customer.js"],
	"Item": "public/js/item.js",
	"Supplier": "public/js/cnpj_form.js",
}

doc_events = {
	"Company": {
		"before_validate": [
			"brazil_compliance.company_setup.set_defaults",
			"brazil_compliance.validators.phone.validate_phones",
		],
		"validate": [
			"brazil_compliance.validators.tax_id.validate_tax_id",
			"brazil_compliance.validators.state_registration.validate_state_registration",
			"brazil_compliance.validators.legal_name.warn_missing_legal_name",
			"brazil_compliance.validators.cnae.validate_cnaes",
			"brazil_compliance.lookups.cnpj.clear_outdated_lookup",
			"brazil_compliance.validators.company.validate_company",
			"brazil_compliance.simples_months.validate_cnpj_root",
		],
		"on_update": "brazil_compliance.company_setup.set_up_company",
	},
	"Address": {
		"before_validate": "brazil_compliance.validators.phone.validate_phones",
		"validate": "brazil_compliance.validators.address.validate_address",
	},
	"Contact": {"before_validate": "brazil_compliance.validators.phone.validate_contact_phones"},
	"Item": {"validate": "brazil_compliance.services.set_service_item"},
	"Lead": {"before_validate": "brazil_compliance.validators.phone.validate_phones"},
	"Sales Taxes and Charges Template": {
		"before_insert": "brazil_compliance.company_setup.unset_default_template"
	},
	"Purchase Taxes and Charges Template": {
		"before_insert": "brazil_compliance.company_setup.unset_default_template"
	},
	"Sales Invoice": {
		"before_validate": "brazil_compliance.validators.iss.set_simples_withholding",
		"validate": "brazil_compliance.validators.iss.validate_iss",
	},
	"Customer": {
		"before_validate": "brazil_compliance.validators.phone.validate_party_phone",
		"validate": [
			"brazil_compliance.validators.customer.warn_missing_address",
			"brazil_compliance.validators.tax_id.validate_tax_id",
			"brazil_compliance.validators.state_registration.validate_state_registration",
			"brazil_compliance.validators.legal_name.warn_missing_legal_name",
			"brazil_compliance.validators.cnae.validate_cnaes",
			"brazil_compliance.lookups.cnpj.clear_outdated_lookup",
			"brazil_compliance.validators.cnpj_registration.validate_registration",
		],
		"on_update": "brazil_compliance.validators.cnpj_registration.link_branches",
	},
	"Supplier": {
		"before_validate": "brazil_compliance.validators.phone.validate_party_phone",
		"validate": [
			"brazil_compliance.validators.tax_id.validate_tax_id",
			"brazil_compliance.validators.state_registration.validate_state_registration",
			"brazil_compliance.validators.legal_name.warn_missing_legal_name",
			"brazil_compliance.validators.cnae.validate_cnaes",
			"brazil_compliance.lookups.cnpj.clear_outdated_lookup",
		],
	},
}

scheduler_events = {"daily_long": ["brazil_compliance.simples_alerts.notify"]}
