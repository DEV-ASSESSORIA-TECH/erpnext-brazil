import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils.background_jobs import is_job_enqueued

from brazil_compliance.iss_rates import get_state, import_rates, read_rows, suggest_municipalities

PENDING, IN_PROGRESS, COMPLETED, FAILED = "Pending", "In Progress", "Completed", "Failed"
# More municipalities than this are imported in the background.
MAX_IN_REQUEST = 20
JOB_TIMEOUT_SECONDS = 30 * 60


class BRISSRateImport(Document):
	"""Import of the ISS rates of a state, from a CSV file of the NFS-e portal."""

	def validate(self):
		before = self.get_doc_before_save()
		if before and before.status not in (PENDING, FAILED):
			frappe.throw(_("This import has already started. Create another one."))
		self.status = before.status if before else PENDING
		if not before or before.file != self.file or not self.state:
			self.state = get_state(read_rows(get_content(self.file)))
		chosen = list(dict.fromkeys(row.municipality for row in self.municipalities if row.municipality))
		valid = frappe.get_all("BR Municipality", {"name": ["in", chosen], "state": self.state}, pluck="name")
		if not self.all_municipalities and len(valid) != len(chosen):
			frappe.throw(_("Choose only municipalities of {0}, the state of the file").format(self.state))
		self.set("municipalities", [{"municipality": code} for code in chosen if code in valid])

	@frappe.whitelist()
	def start(self):
		"""Import now, or in the background when there are many municipalities."""
		self.check_permission("write")
		status = frappe.db.get_value(self.doctype, self.name, "status", for_update=True)
		job_id = f"iss_rate_import::{self.name}"
		if status == IN_PROGRESS and is_job_enqueued(job_id):
			frappe.throw(_("This import is still running. Wait for it to end."))
		# In progress without a job: the queue lost it, and nothing was imported.
		if status not in (PENDING, FAILED, IN_PROGRESS):
			frappe.throw(_("This import has already started. Create another one."))
		if not self.all_municipalities and not self.municipalities:
			frappe.throw(_("Choose at least one municipality"))
		if not self.all_municipalities and len(self.municipalities) <= MAX_IN_REQUEST:
			self.run()
			return
		self.db_set("status", IN_PROGRESS)
		frappe.enqueue(
			run_in_background,
			queue="long",
			timeout=JOB_TIMEOUT_SECONDS,
			enqueue_after_commit=True,
			job_id=job_id,
			deduplicate=True,
			name=self.name,
		)

	def run(self):
		chosen = None if self.all_municipalities else [row.municipality for row in self.municipalities]
		result = import_rates(read_rows(get_content(self.file)), chosen)
		self.db_set(
			{
				"status": COMPLETED,
				"imported_rows": result["imported"],
				"rejected_rows": result["rejected"],
				"result": frappe.as_json(result, indent=None),
			}
		)
		self.notify_update()


def run_in_background(name: str):
	doc = frappe.get_doc("BR ISS Rate Import", name)
	try:
		doc.run()
	except Exception:
		frappe.db.rollback()
		doc.log_error("ISS rate import failed")
		doc.db_set("status", FAILED)
		doc.notify_update()


def get_content(file_url: str) -> str | bytes:
	"""Content of an uploaded file the user can read."""
	for name in frappe.get_all("File", {"file_url": file_url}, pluck="name"):
		file = frappe.get_doc("File", name)
		if file.has_permission("read"):
			return file.get_content()
	frappe.throw(_("File not found: {0}").format(file_url), title=_("Invalid File"))


@frappe.whitelist()
def read_file(file_url: str) -> dict:
	"""State of an uploaded file and the municipalities suggested for it."""
	frappe.has_permission("BR ISS Rate Import", "create", throw=True)
	state = get_state(read_rows(get_content(file_url)))
	return {"state": state, "municipalities": suggest_municipalities(state)}
