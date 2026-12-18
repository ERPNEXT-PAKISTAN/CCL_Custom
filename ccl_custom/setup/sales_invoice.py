import frappe


def setup_sales_invoice_territory():
	"""Allow Territory to be changed on submitted Sales Invoices."""
	filters = {
		"doc_type": "Sales Invoice",
		"doctype_or_field": "DocField",
		"field_name": "territory",
		"property": "allow_on_submit",
	}
	setter_name = frappe.db.get_value("Property Setter", filters, "name")
	if setter_name:
		setter = frappe.get_doc("Property Setter", setter_name)
		if setter.value != "1":
			setter.value = "1"
			setter.property_type = "Check"
			setter.save(ignore_permissions=True)
		return

	frappe.make_property_setter(
		{
			"doctype": "Sales Invoice",
			"doctype_or_field": "DocField",
			"fieldname": "territory",
			"property": "allow_on_submit",
			"value": 1,
			"property_type": "Check",
		},
		is_system_generated=True,
	)
