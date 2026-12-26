import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt, fmt_money, formatdate, get_link_to_form, getdate

from brazil_compliance.iss_rates import MANUAL, MAX_RATE, MIN_RATE, is_valid_rate


class BRISSRate(Document):
	"""ISS rate of a service in a municipality, typed by the user or imported from the NFS-e portal."""

	def validate(self):
		# Imports write directly to the table: what is saved here was typed or changed by a user.
		self.source = MANUAL
		if not is_valid_rate(self.national_service, flt(self.rate)):
			frappe.throw(
				_(
					"The ISS rate must be between {0}% and {1}%. Only items 07.02, 07.05 and 16.01 of LC 116 can be below the minimum."
				).format(MIN_RATE, MAX_RATE),
				title=_("Invalid ISS Rate"),
			)
		if self.to_date and getdate(self.to_date) < getdate(self.from_date):
			frappe.throw(_("The period ends before it starts"), title=_("Invalid Period"))
		self.validate_overlap()

	def validate_overlap(self):
		"""Manual rates of the same municipality and service cannot overlap."""
		# One save at a time for the municipality; the locking read sees what the previous one committed.
		frappe.db.get_value("BR Municipality", self.municipality, "name", for_update=True)
		rate = frappe.qb.DocType(self.doctype)
		others = (
			frappe.qb.from_(rate)
			.select(rate.name, rate.rate, rate.from_date, rate.to_date)
			.where(rate.municipality == self.municipality)
			.where(rate.national_service == self.national_service)
			.where(rate.source == MANUAL)
			.where(rate.name != (self.name or ""))
			.for_update()
			.run(as_dict=True)
		)
		for other in others:
			starts_before_other_ends = not other.to_date or getdate(self.from_date) <= other.to_date
			ends_after_other_starts = not self.to_date or getdate(self.to_date) >= other.from_date
			if starts_before_other_ends and ends_after_other_starts:
				frappe.throw(
					_("The period overlaps the one of {0}. End that rate before this one starts.").format(
						get_link_to_form(self.doctype, other.name, get_label(other))
					),
					title=_("Overlapping Period"),
				)


def get_label(rate) -> str:
	"""Rate and period, which identify it for the user; its name is random."""
	value = f"{fmt_money(rate.rate, precision=2)}%"
	if rate.to_date:
		return _("{0} from {1} to {2}").format(value, formatdate(rate.from_date), formatdate(rate.to_date))
	return _("{0} since {1}").format(value, formatdate(rate.from_date))


def on_doctype_update():
	frappe.db.add_index("BR ISS Rate", ["municipality", "national_service", "from_date"])
