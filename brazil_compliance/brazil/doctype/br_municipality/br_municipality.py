import frappe
from frappe import _
from frappe.model.document import Document

from brazil_compliance.municipalities import get_title
from brazil_compliance.validators.address import UF_BY_IBGE_CODE, normalize_ibge_municipality_code


class BRMunicipality(Document):
	def validate(self):
		self.title = get_title(self.municipality_name, self.state)
		code = self.municipality_code
		if not isinstance(code, str) or normalize_ibge_municipality_code(code) != code:
			frappe.throw(
				_("{0} is not a valid IBGE municipality code").format(frappe.bold(code)),
				title=_("Invalid IBGE Municipality Code"),
			)
		if code[:2] not in UF_BY_IBGE_CODE or not self.state:
			frappe.throw(
				_("{0} is not a valid IBGE municipality code").format(frappe.bold(code)),
				title=_("Invalid IBGE Municipality Code"),
			)
		if UF_BY_IBGE_CODE[code[:2]] != self.state:
			frappe.throw(
				_("IBGE municipality code {0} does not belong to state {1}").format(
					frappe.bold(code), frappe.bold(self.state)
				),
				title=_("Invalid IBGE Municipality Code"),
			)
