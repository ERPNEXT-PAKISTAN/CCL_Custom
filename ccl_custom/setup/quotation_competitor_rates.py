import frappe
from frappe.custom.doctype.custom_field.custom_field import create_custom_fields


def setup_quotation_competitor_rates():
	if not frappe.db.exists("DocType", "Quotation Competitor Rate"):
		frappe.get_doc(
			{
				"doctype": "DocType",
				"name": "Quotation Competitor Rate",
				"module": "CCL Customizations",
				"custom": 1,
				"istable": 1,
				"editable_grid": 1,
				"field_order": ["item_idx", "item_code", "item_name", "our_rate", "competitor", "response_status", "reason", "competitor_rate", "rate_difference", "remarks"],
				"fields": [
					{"fieldname": "item_idx", "label": "Quotation Item Row", "fieldtype": "Int", "hidden": 1},
					{"fieldname": "item_code", "label": "Item", "fieldtype": "Link", "options": "Item", "hidden": 1, "read_only": 1},
					{"fieldname": "item_name", "label": "Item Name", "fieldtype": "Data", "in_list_view": 1, "read_only": 1},
					{"fieldname": "our_rate", "label": "Our Quoted Rate", "fieldtype": "Currency", "in_list_view": 1, "read_only": 1},
					{"fieldname": "competitor", "label": "Competitor", "fieldtype": "Link", "options": "Competitor", "in_list_view": 1, "reqd": 1, "allow_on_submit": 1},
					{"fieldname": "response_status", "label": "Response Status", "fieldtype": "Select", "options": "Quoted\nNot Quoted\nNon Response\nObjection\nRejected\nPrice Waiting\nOther", "default": "Price Waiting", "in_list_view": 1, "allow_on_submit": 1},
					{"fieldname": "reason", "label": "Reason", "fieldtype": "Small Text", "allow_on_submit": 1},
					{"fieldname": "competitor_rate", "label": "Competitor Rate", "fieldtype": "Currency", "in_list_view": 1, "allow_on_submit": 1},
					{"fieldname": "rate_difference", "label": "Difference", "fieldtype": "Currency", "in_list_view": 1, "read_only": 1, "allow_on_submit": 1},
					{"fieldname": "remarks", "label": "Remarks / Source", "fieldtype": "Small Text", "allow_on_submit": 1},
				],
			}
		).insert(ignore_permissions=True)
	else:
		frappe.db.set_value(
			"DocField",
			{"parent": "Quotation Competitor Rate", "fieldname": "item_code"},
			"hidden",
			1,
		)
		for fieldname in ("competitor", "response_status", "reason", "competitor_rate", "rate_difference", "remarks"):
			frappe.db.set_value(
				"DocField",
				{"parent": "Quotation Competitor Rate", "fieldname": fieldname},
				"allow_on_submit",
				1,
			)
		frappe.db.set_value(
			"DocField",
			{"parent": "Quotation Competitor Rate", "fieldname": "competitor_rate"},
			"reqd",
			0,
		)
		frappe.db.set_value(
			"DocField",
			{"parent": "Quotation Competitor Rate", "fieldname": "response_status"},
			{"in_list_view": 1, "columns": 1},
		)
		child_table = frappe.get_doc("DocType", "Quotation Competitor Rate")
		new_fields = [
			{"fieldname": "response_status", "label": "Response Status", "fieldtype": "Select", "options": "Quoted\nNot Quoted\nNon Response\nObjection\nRejected\nPrice Waiting\nOther", "default": "Price Waiting", "in_list_view": 1},
			{"fieldname": "reason", "label": "Reason", "fieldtype": "Small Text"},
		]
		for field in new_fields:
			if not any(existing.fieldname == field["fieldname"] for existing in child_table.fields):
				child_table.append("fields", field)
		child_table.save(ignore_permissions=True)
	create_custom_fields(
		{
			"Quotation": [
				{"fieldname": "competitor_rates_tab", "label": "Competitor Rates", "fieldtype": "Tab Break", "insert_after": "competitors"},
				{"fieldname": "competitor_rates", "label": "Competitor Item Rates", "fieldtype": "Table", "options": "Quotation Competitor Rate", "insert_after": "competitor_rates_tab", "allow_on_submit": 1},
				{"fieldname": "competitor_rates_report_tab", "label": "Reports", "fieldtype": "Tab Break", "insert_after": "competitor_rates"},
				{"fieldname": "competitor_rates_report", "label": "Competitor Rate Matrix", "fieldtype": "HTML", "insert_after": "competitor_rates_report_tab"},
			]
		},
		update=True,
	)
