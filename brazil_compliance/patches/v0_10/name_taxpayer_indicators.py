"""The taxpayer indicator stores its name instead of the fiscal code."""

import frappe

from brazil_compliance.validators.state_registration import TAXPAYER_INDICATORS


def execute():
	for doctype in ("Company", "Customer", "Supplier"):
		if not frappe.db.has_column(doctype, "br_taxpayer_indicator"):
			continue
		for name, code in TAXPAYER_INDICATORS.items():
			frappe.db.set_value(
				doctype,
				{"br_taxpayer_indicator": code},
				"br_taxpayer_indicator",
				name,
				update_modified=False,
			)
