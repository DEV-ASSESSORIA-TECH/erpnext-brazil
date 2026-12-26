import frappe
from frappe import _
from frappe.model.document import Document

from brazil_compliance.cnae import get_title, is_valid_cnae_format


class BRCNAE(Document):
	def validate(self):
		if not is_valid_cnae_format(self.cnae_code):
			frappe.throw(
				_("{0} is not a valid CNAE code: it must have 7 digits").format(frappe.bold(self.cnae_code)),
				title=_("Invalid CNAE"),
			)
		self.title = get_title(self.cnae_code, self.description)
