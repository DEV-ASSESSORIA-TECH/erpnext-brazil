// Dialog to import the ISS rates of a state: file, municipalities and result, without leaving the page.
frappe.provide("erpnext_brazil");

// The page, not the file: the name of the file has its date and changes at each update.
const OFFICIAL_PAGE = "https://www.gov.br/nfse/pt-br/biblioteca/aliquotas";
const POLL_MILLISECONDS = 3000;
const RETRY_MILLISECONDS = 15000;

// What the import did, as HTML, for the dialog and for the form that keeps the history.
erpnext_brazil.get_iss_import_result = function (doc) {
	if (doc.status === "In Progress") {
		return `<p>${__(
			"Importing in the background. You can close this page and open the import later."
		)}</p>`;
	}
	if (doc.status === "Failed") {
		return `<p>${__(
			"The import failed and no rate was changed. Try again; the cause is in the Error Log."
		)}</p>`;
	}
	if (doc.status !== "Completed" || !doc.result) return "";

	const escape = frappe.utils.escape_html;
	const { missing, all_rejected, reasons, rejections, rejected } = JSON.parse(doc.result);
	const parts = [];
	if (missing.length) {
		parts.push(
			`<h5>${__("Municipalities that are not in the file")}</h5>`,
			`<p>${missing.map(escape).join(", ")}</p>`,
			`<p class="text-muted">${__(
				"Their rates were not changed. Add the rates of the services you use by hand."
			)}</p>`
		);
	}
	if (all_rejected.length) {
		parts.push(
			`<h5>${__("Municipalities with every row rejected")}</h5>`,
			`<p>${all_rejected.map(escape).join(", ")}</p>`,
			`<p class="text-muted">${__("The rates they had were kept.")}</p>`
		);
	}
	if (rejected) {
		parts.push(
			`<h5>${__("Rejected Rows")}</h5>`,
			`<ul>${Object.entries(reasons)
				.map(([reason, count]) => `<li>${escape(reason)}: ${count}</li>`)
				.join("")}</ul>`,
			`<table class="table table-bordered table-condensed"><thead><tr>${[
				__("Line"),
				__("Municipality"),
				__("Service"),
				__("Reason"),
			]
				.map((label) => `<th>${label}</th>`)
				.join("")}</tr></thead><tbody>${rejections
				.map(
					(row) =>
						`<tr>${[row.line, row.municipality, row.service, row.reason]
							.map((value) => `<td>${escape(String(value))}</td>`)
							.join("")}</tr>`
				)
				.join("")}</tbody></table>`
		);
		if (rejected > rejections.length) {
			parts.push(`<p class="text-muted">${__("Only the first {0} rows are shown.", [rejections.length])}</p>`);
		}
	}
	return parts.join("");
};

frappe.ui.form.BRISSRateImportQuickEntryForm = class extends frappe.ui.form.QuickEntryForm {
	constructor(...args) {
		super(...args);
		this.skip_redirect_on_error = true;
		this.hide_full_form_button = true;
	}

	set_meta_and_mandatory_fields() {
		super.set_meta_and_mandatory_fields();
		this.original_name = this.doc.name;
		// The uploader takes the place of the native field; the ones the site made mandatory stay.
		this.docfields = this.docfields.filter(({ fieldname }) => fieldname !== "file");
		const hidden = { hidden: 1, depends_on: "", read_only_depends_on: "" };
		this.docfields = erpnext_brazil.get_quick_entry_fields(this, [
			{ fieldname: "file_html", fieldtype: "HTML" },
			{
				fieldname: "municipalities",
				...hidden,
				get_query: () => ({ filters: { state: this.doc.state } }),
			},
			{ fieldname: "all_municipalities", ...hidden, onchange: () => this.toggle_municipalities() },
			{ fieldname: "result_html", fieldtype: "HTML" },
		]);
	}

	get_title() {
		return __("Import ISS Rates");
	}

	render_dialog() {
		super.render_dialog();
		this.set_secondary_action(() => this.hide());
		this.set_secondary_action_label(__("Cancel"));
		this.onhide = () => {
			frappe.quick_entry = null;
			erpnext_brazil.clear_quick_entry_fields(this, this.original_name);
			clearTimeout(this.poll);
		};
		this.show_uploader();
	}

	show_uploader() {
		this.get_primary_btn().addClass("hide");
		const link = `<a href="${OFFICIAL_PAGE}" target="_blank" rel="noopener noreferrer">${__(
			"ISS rates page of the NFS-e portal"
		)}</a>`;
		const wrapper = this.get_field("file_html").$wrapper.html(
			`<p class="text-muted">${__(
				"Download the ZIP file from the {0}, extract it and upload the CSV of the state.",
				[link]
			)}</p><div class="br-uploader"></div>`
		);
		// From the device or the library. New files are always private.
		new frappe.ui.FileUploader({
			wrapper: wrapper.find(".br-uploader"),
			folder: "Home/Attachments",
			allow_multiple: false,
			allow_toggle_private: false,
			allow_web_link: false,
			allow_take_photo: false,
			allow_google_drive: false,
			make_attachments_public: false,
			restrictions: { allowed_file_types: [".csv"], max_number_of_files: 1 },
			on_success: (file) => this.read_file(file),
		});
	}

	async read_file(file) {
		const response = await frappe
			.call({
				method: "erpnext_brazil.brazil.doctype.br_iss_rate_import.br_iss_rate_import.read_file",
				args: { file_url: file.file_url },
				freeze: true,
				freeze_message: __("Reading the file"),
			})
			.catch(() => null);
		if (!this.display) return;
		if (!response?.message) {
			this.show_uploader();
			return;
		}
		const { state, municipalities } = response.message;
		municipalities.forEach(({ name, municipality_name }) =>
			frappe.utils.add_link_title("BR Municipality", name, municipality_name)
		);
		const wrapper = this.get_field("file_html").$wrapper.html(
			`<p>${__("File")}: <b>${frappe.utils.escape_html(file.file_name || file.file_url)}</b>
			· ${__("State (UF)")}: <b>${frappe.utils.escape_html(state)}</b>
			· <a href="#" class="text-underline">${__("Change File")}</a></p>`
		);
		wrapper.find("a").on("click", (event) => {
			event.preventDefault();
			this.toggle_display(["municipalities", "all_municipalities"], false);
			this.show_uploader();
		});
		this.doc.file = file.file_url;
		this.toggle_display(["municipalities", "all_municipalities"], true);
		this.doc.state = state;
		await this.set_values({
			all_municipalities: 0,
			municipalities: municipalities.map(({ name }) => ({ municipality: name })),
		});
		this.set_primary_action(__("Import"), () => this.start_import());
		this.get_primary_btn().removeClass("hide");
	}

	toggle_municipalities() {
		this.toggle_display("municipalities", !this.get_value("all_municipalities"));
	}

	async start_import() {
		if (this.working) return;
		// Shows which mandatory fields are empty.
		const values = this.get_values();
		if (!values) return;
		const all_municipalities = this.get_value("all_municipalities");
		const municipalities = (this.get_value("municipalities") || []).map(({ municipality }) => ({
			municipality,
		}));
		if (!all_municipalities && !municipalities.length) {
			frappe.msgprint(__("Choose at least one municipality"));
			return;
		}
		this.working = true;
		try {
			// Saved by an attempt that did not start: change it instead of creating another one.
			const { message: saved } = await frappe.call({
				method: "frappe.client.save",
				args: { doc: { ...this.doc, ...values, all_municipalities, municipalities } },
			});
			this.doc = saved;
			await frappe.call({
				method: "run_doc_method",
				args: { dt: this.doctype, dn: saved.name, method: "start" },
				freeze: true,
				freeze_message: __("Importing"),
			});
			await this.show_result();
		} catch {
			// The framework already shows the error, and the dialog stays open to try again.
		} finally {
			this.working = false;
		}
	}

	async show_result() {
		const doc = await frappe.db.get_doc(this.doctype, this.doc.name).catch(() => null);
		if (!this.display) return;
		if (!doc) {
			// The import goes on in the server: ask again after a failure of the network.
			this.poll = setTimeout(() => this.show_result(), RETRY_MILLISECONDS);
			return;
		}
		const inputs = this.fields_list.filter(({ df }) => df.fieldname && df.fieldtype !== "HTML");
		this.toggle_display(
			inputs.map(({ df }) => df.fieldname),
			false
		);
		this.get_field("file_html").$wrapper.empty();
		const summary =
			doc.status === "Completed"
				? `<p>${__("{0}: {1} rates imported, {2} rows rejected.", [
						frappe.utils.escape_html(doc.state).bold(),
						doc.imported_rows,
						doc.rejected_rows,
				  ])}</p>`
				: "";
		this.get_field("result_html").$wrapper.html(summary + erpnext_brazil.get_iss_import_result(doc));
		this.set_primary_action(__("Close"), () => this.hide());
		this.set_secondary_action_label(__("Open Import"));
		this.set_secondary_action(() => {
			this.hide();
			frappe.set_route("Form", this.doctype, doc.name);
		});
		if (cur_list && ["BR ISS Rate", this.doctype].includes(cur_list.doctype)) cur_list.refresh();
		if (doc.status === "In Progress") {
			this.poll = setTimeout(() => this.show_result(), POLL_MILLISECONDS);
		}
	}
};
