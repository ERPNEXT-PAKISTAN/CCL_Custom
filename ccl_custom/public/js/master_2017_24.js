frappe.ui.form.on("Master 2017-24", {
	refresh(frm) {
		if (frm.is_new()) return;

		frm.add_custom_button(__("Export CSV"), () => {
			const url =
				"/api/method/ccl_custom.setup.master_2017_24.download_child_rows?name=" +
				encodeURIComponent(frm.doc.name);
			window.open(url);
		}, __("Actions"));
	},
});
