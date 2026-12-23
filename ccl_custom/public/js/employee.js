frappe.ui.form.on("Employee", {
	setup(frm) {
		frm.set_query("item", "custom_assets", () => ({
			filters: {
				is_fixed_asset: 1,
			},
		}));
	},
});
