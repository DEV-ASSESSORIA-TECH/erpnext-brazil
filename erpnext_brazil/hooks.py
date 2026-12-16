app_name = "erpnext_brazil"
app_title = "ERPNext Brazil"
app_publisher = "ASSESSORIA TECNOLOGIA E GESTÃO"
app_description = "Brazilian localization for ERPNext"
app_email = "contato@assessoriatech.com"
app_license = "Proprietary"

required_apps = ["frappe/erpnext"]

# frappe_provisioning is a Python dependency (pyproject.toml), not a required app.
after_install = "erpnext_brazil.provisioning.apply"
after_migrate = "erpnext_brazil.provisioning.apply"

provisioning_manifests = ["manifests"]

doc_events = {
	"Company": {"validate": "erpnext_brazil.validators.tax_id.validate_tax_id"},
	"Customer": {"validate": "erpnext_brazil.validators.tax_id.validate_tax_id"},
	"Supplier": {"validate": "erpnext_brazil.validators.tax_id.validate_tax_id"},
}
