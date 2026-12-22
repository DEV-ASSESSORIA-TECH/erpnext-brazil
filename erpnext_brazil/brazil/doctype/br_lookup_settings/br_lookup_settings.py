import frappe
from frappe import _
from frappe.model.document import Document


class BRLookupSettings(Document):
	def validate(self):
		for kind in ("cep", "cnpj"):
			fallback = self.get(f"{kind}_fallback")
			if fallback and fallback == self.get(f"{kind}_provider"):
				frappe.throw(_("The fallback provider must be different from the main provider"))

	def on_update(self):
		# The forms read `enabled` from the boot data.
		frappe.cache.delete_key("bootinfo")
