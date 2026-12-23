// Dialog to import the ISS rates of a state: the file, then its municipalities. The import it creates shows
// the result.

// The page, not the file: the name of the file has its date and changes at each update.
const OFFICIAL_PAGE = "https://www.gov.br/nfse/pt-br/biblioteca/aliquotas";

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
		]);
	}

	get_title() {
		return __("Import ISS Rates");
	}

	render_dialog() {
		super.render_dialog();
		this.$wrapper.addClass("br-dialog");
		this.set_secondary_action(() => this.hide());
		this.set_secondary_action_label(__("Cancel"));
		this.onhide = () => {
			frappe.quick_entry = null;
			erpnext_brazil.clear_quick_entry_fields(this, this.original_name);
		};
		this.show_uploader();
	}

	show_uploader() {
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
		const uploader = new frappe.ui.FileUploader({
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
		// In the footer, for both sources. The framework shows why a file was not sent.
		this.set_primary_action(__("Upload File"), () => uploader.upload_files().catch(() => null));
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
			this.hide();
			frappe.set_route("Form", this.doctype, saved.name);
		} catch {
			// The framework already shows the error, and the dialog stays open to try again.
		} finally {
			this.working = false;
		}
	}
};
