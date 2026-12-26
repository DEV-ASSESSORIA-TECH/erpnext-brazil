import frappe
from frappe.tests import IntegrationTestCase

from brazil_compliance import provisioning

FIELDS = {
	"Company": [
		"br_lookup_source",
		"br_lookup_date",
		"br_main_cnae",
		"br_secondary_cnaes",
		"br_legal_name",
		"br_trade_name",
		"br_municipal_registration",
		"br_state_registration",
		"br_taxpayer_indicator",
		"br_crt",
		"br_tax_regime",
		"br_ibge_municipality_code",
		"br_special_tax_regime",
		"br_iss_expense_account",
		"br_iss_payable_account",
		"br_lookup_cnpj",
	],
	"Sales Invoice": [
		"br_iss_section",
		"br_iss_taxation",
		"br_service_municipality",
		"br_default_service_municipality",
		"br_iss_municipality",
		"br_iss_suspension",
		"br_iss_suspension_process",
		"br_iss_withheld",
		"br_iss_rate",
		"br_iss_rate_from_table",
		"br_iss_base",
		"br_iss_amount",
	],
	"Sales Invoice Item": ["br_national_service", "br_simples_annex"],
	"Address": [
		"br_address_number",
		"br_neighborhood",
		"br_ibge_municipality_code",
		"br_lookup_source",
		"br_lookup_date",
	],
	"Item": [
		"br_section",
		"br_national_service",
		"br_simples_annex",
		"br_service_code",
		"br_nbs",
		"br_municipal_tax_code",
	],
	"Customer": [
		"br_lookup_source",
		"br_lookup_date",
		"br_main_cnae",
		"br_secondary_cnaes",
		"br_establishment_type",
		"br_head_office",
		"br_opening_date",
		"br_registration_status",
		"br_registration_status_date",
		"br_public_administration",
		"br_legal_name",
		"br_trade_name",
		"br_municipal_registration",
		"br_state_registration",
		"br_taxpayer_indicator",
		"br_fiscal_email",
	],
	"Supplier": [
		"br_lookup_source",
		"br_lookup_date",
		"br_main_cnae",
		"br_secondary_cnaes",
		"br_legal_name",
		"br_trade_name",
		"br_municipal_registration",
		"br_state_registration",
		"br_taxpayer_indicator",
		"br_fiscal_email",
		"br_simples_nacional_option",
	],
}


class TestManifests(IntegrationTestCase):
	def test_fields_exist_after_install(self):
		for doctype, fieldnames in FIELDS.items():
			meta = frappe.get_meta(doctype)
			for fieldname in fieldnames:
				self.assertTrue(meta.has_field(fieldname), f"{doctype}.{fieldname}")

	def test_company_layout(self):
		fields = [field.fieldname for field in frappe.get_meta("Company").fields]
		self.assertLess(fields.index("tax_id"), fields.index("company_name"))
		self.assertEqual(fields[fields.index("tax_id") + 1], "br_lookup_cnpj")
		self.assertEqual(fields[fields.index("default_finance_book") + 1], "br_iss_accounts_section")
		# The other tabs keep the native order.
		native = [field.fieldname for field in frappe.get_doc("DocType", "Company").fields]
		tabs = [name for name in fields[fields.index("accounts_tab") :] if name in native]
		self.assertEqual(tabs, native[native.index("accounts_tab") :])

	def test_fiscal_sections_stay_in_the_tax_tab(self):
		for doctype in ("Customer", "Supplier"):
			fields = [field.fieldname for field in frappe.get_meta(doctype).fields]
			tab = fields[fields.index("tax_tab") : fields.index("items_tab")]
			self.assertLess(tab.index("br_fiscal_details_section"), tab.index("br_main_cnae"))
			self.assertEqual(tab[tab.index("br_main_cnae") + 1], "br_secondary_cnaes")

	def test_company_layout_customized_on_the_site_is_kept(self):
		name = "Company-stock_tab-depends_on"
		frappe.db.set_value("Property Setter", name, "value", "eval:false")
		self.assertEqual(provisioning.provisioner().plan().writes, [])

	def test_brazil_is_the_last_entry_of_the_erpnext_rail(self):
		from frappe.desk.doctype.dock.dock import get_app_entry_set

		entry = get_app_entry_set("erpnext")[-1]
		self.assertEqual((entry["link_type"], entry["link_to"]), ("Sidebar", "Brazil"))

	def test_fiscal_document_is_in_the_sidebar_only_with_its_app(self):
		from frappe.boot import get_module_sidebars

		# Administrator sees every item, even one whose DocType does not exist.
		user = frappe.get_doc(
			{
				"doctype": "User",
				"email": "sidebar@example.com",
				"first_name": "Sidebar",
				"send_welcome_email": 0,
				"roles": [{"role": "System Manager"}],
			}
		).insert()
		self.addCleanup(frappe.db.rollback)
		self.addCleanup(frappe.set_user, "Administrator")
		frappe.set_user(user.name)
		labels = [item["label"] for item in get_module_sidebars()["Brazil"]["items"]]
		self.assertIn("BR Municipality", labels)
		installed = bool(frappe.db.exists("DocType", "BR Fiscal Document"))
		# The desk does not draw a section without items.
		self.assertEqual("BR Fiscal Document" in labels, installed)

	def test_brazilian_address_template_exists(self):
		template = frappe.db.get_value("Address Template", "Brazil", "template")
		self.assertIn("br_neighborhood", template)

	def test_manifests_match_the_site(self):
		plan = provisioning.provisioner().plan()
		self.assertEqual(plan.writes, [])
		self.assertEqual(plan.violations, [])

	def test_provisioner_reads_only_this_app(self):
		apps = {source.app for source in provisioning.provisioner().manifests}
		self.assertEqual(apps, {"brazil_compliance"})

	def test_hooks_apply_on_install_and_migrate(self):
		for hook in ("after_install", "after_migrate"):
			self.assertIn(
				"brazil_compliance.provisioning.apply", frappe.get_hooks(hook, app_name="brazil_compliance")
			)
		self.assertTrue(frappe.db.exists("DocType", "BR Municipality"))
		self.assertEqual(frappe.db.count("BR Municipality"), 5571)

	def test_apply_restores_drift(self):
		# `apply` commits, so the test leaves the site as the manifests declare it.
		name = "Company-br_municipal_registration"
		frappe.db.set_value("Custom Field", name, "label", "Changed")
		self.assertEqual(len(provisioning.provisioner().plan().writes), 1)

		provisioning.apply()

		self.assertEqual(frappe.db.get_value("Custom Field", name, "label"), "Municipal Registration")
		self.assertEqual(provisioning.provisioner().plan().writes, [])
