frappe.ui.form.on("BR ISS Rate", {
	refresh(frm) {
		// The title field is a link: show the municipality instead of its code.
		const title = frappe.utils.get_link_title("BR Municipality", frm.doc.municipality);
		if (title) frm.page.set_title(title);
	},
});
