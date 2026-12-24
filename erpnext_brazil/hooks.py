app_name = "erpnext_brazil"
app_title = "ERPNext Brazil"
app_publisher = "ASSESSORIA TECNOLOGIA E GESTÃO"
app_description = "Brazilian localization for ERPNext"
app_email = "contato@assessoriatech.com"
app_license = "apache-2.0"

required_apps = ["frappe/erpnext"]

# frappe_provisioning is a Python dependency (pyproject.toml), not a required app.
after_install = [
	"erpnext_brazil.provisioning.apply",
	"erpnext_brazil.printing.set_default_print_format",
	"erpnext_brazil.site_defaults.set_site_defaults",
	"erpnext_brazil.site_defaults.unset_default_tax_templates",
]
after_migrate = "erpnext_brazil.provisioning.apply"

# Search of the municipalities in every link field: the exact name comes first.
standard_queries = {"BR Municipality": "erpnext_brazil.municipalities.search_municipalities"}

provisioning_manifests = ["manifests"]

# DocTypes the manifests may create with the `document` resource type.
# Property Setter: only for `field_order`, which the `property_setter` type does not accept.
provisioning_document_doctypes = ["Address Template", "Property Setter"]

# Icon of the app in the ERPNext rail, where `dock/` mounts it.
app_include_icons = ["/assets/erpnext_brazil/icons/icons.svg"]

# Available in print formats and other Jinja templates.
jinja = {
	"methods": [
		"erpnext_brazil.legal_name.get_legal_name",
		"erpnext_brazil.printing.get_amount_in_words",
	]
}

# Lookups and the creation dialogs of Address, Customer, Supplier and BR ISS Rate Import.
app_include_js = "erpnext_brazil.bundle.js"
app_include_css = "erpnext_brazil.bundle.css"

# The lookup buttons are shown when lookups are enabled in BR Lookup Settings.
extend_bootinfo = "erpnext_brazil.lookups.set_bootinfo"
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
			"erpnext_brazil.company_setup.set_defaults",
			"erpnext_brazil.validators.phone.validate_phones",
		],
		"validate": [
			"erpnext_brazil.validators.tax_id.validate_tax_id",
			"erpnext_brazil.validators.state_registration.validate_state_registration",
			"erpnext_brazil.validators.legal_name.warn_missing_legal_name",
			"erpnext_brazil.validators.cnae.validate_cnaes",
			"erpnext_brazil.lookups.cnpj.clear_outdated_lookup",
			"erpnext_brazil.validators.company.validate_company",
			"erpnext_brazil.simples_months.validate_cnpj_root",
		],
		"on_update": "erpnext_brazil.company_setup.set_up_company",
	},
	"Address": {
		"before_validate": "erpnext_brazil.validators.phone.validate_phones",
		"validate": "erpnext_brazil.validators.address.validate_address",
	},
	"Contact": {"before_validate": "erpnext_brazil.validators.phone.validate_contact_phones"},
	"Item": {"validate": "erpnext_brazil.services.set_service_item"},
	"Lead": {"before_validate": "erpnext_brazil.validators.phone.validate_phones"},
	"Sales Taxes and Charges Template": {
		"before_insert": "erpnext_brazil.company_setup.unset_default_template"
	},
	"Purchase Taxes and Charges Template": {
		"before_insert": "erpnext_brazil.company_setup.unset_default_template"
	},
	"Sales Invoice": {
		"before_validate": "erpnext_brazil.validators.iss.set_simples_withholding",
		"validate": "erpnext_brazil.validators.iss.validate_iss",
	},
	"Customer": {
		"before_validate": "erpnext_brazil.validators.phone.validate_party_phone",
		"validate": [
			"erpnext_brazil.validators.customer.warn_missing_address",
			"erpnext_brazil.validators.tax_id.validate_tax_id",
			"erpnext_brazil.validators.state_registration.validate_state_registration",
			"erpnext_brazil.validators.legal_name.warn_missing_legal_name",
			"erpnext_brazil.validators.cnae.validate_cnaes",
			"erpnext_brazil.lookups.cnpj.clear_outdated_lookup",
			"erpnext_brazil.validators.cnpj_registration.validate_registration",
		],
		"on_update": "erpnext_brazil.validators.cnpj_registration.link_branches",
	},
	"Supplier": {
		"before_validate": "erpnext_brazil.validators.phone.validate_party_phone",
		"validate": [
			"erpnext_brazil.validators.tax_id.validate_tax_id",
			"erpnext_brazil.validators.state_registration.validate_state_registration",
			"erpnext_brazil.validators.legal_name.warn_missing_legal_name",
			"erpnext_brazil.validators.cnae.validate_cnaes",
			"erpnext_brazil.lookups.cnpj.clear_outdated_lookup",
		],
	},
}

scheduler_events = {"daily_long": ["erpnext_brazil.simples_alerts.notify"]}
