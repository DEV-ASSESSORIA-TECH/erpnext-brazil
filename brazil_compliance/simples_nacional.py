"""Simples Nacional situation of a Company, derived from its CRT."""

from dataclasses import dataclass

import frappe

# Values of the Select `br_simples_nacional_option`, also used on Supplier.
NOT_OPTED = "Não optante"
ME_EPP = "ME/EPP"
MEI = "MEI"

SIMPLES_NACIONAL = "Simples Nacional"


@dataclass(frozen=True)
class SimplesNacionalSituation:
	option: str
	"""`Não optante`, `ME/EPP` or `MEI`."""
	federal_taxes_in_simples: bool
	"""Federal taxes are paid in the DAS."""
	iss_in_simples: bool
	"""ISS is paid in the DAS; otherwise it follows the municipality's general rules."""


# First character of `br_crt` -> situation
SITUATIONS = {
	"1": SimplesNacionalSituation(ME_EPP, federal_taxes_in_simples=True, iss_in_simples=True),
	"2": SimplesNacionalSituation(ME_EPP, federal_taxes_in_simples=True, iss_in_simples=False),
	"3": SimplesNacionalSituation(NOT_OPTED, federal_taxes_in_simples=False, iss_in_simples=False),
	"4": SimplesNacionalSituation(MEI, federal_taxes_in_simples=True, iss_in_simples=True),
}


def situation_from_crt(crt: str | None) -> SimplesNacionalSituation | None:
	"""Situation for a `br_crt` value such as `1 - Simples Nacional`; None when the CRT is empty or unknown."""
	return SITUATIONS.get((crt or "").strip()[:1])


def get_simples_nacional_situation(company: str) -> SimplesNacionalSituation | None:
	"""Situation of `company`; None when it has no CRT. The caller checks permissions."""
	return situation_from_crt(frappe.db.get_value("Company", company, "br_crt"))
