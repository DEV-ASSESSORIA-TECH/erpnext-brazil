"""Round totals in reais to the cent and replace the generic Address Template of Brazil."""

from brazil_compliance.site_defaults import set_site_defaults


def execute():
	set_site_defaults()
