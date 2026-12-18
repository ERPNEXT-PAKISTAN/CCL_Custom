import csv
import io

import frappe
from frappe import _


@frappe.whitelist()
def export_child_rows(name: str) -> str:
	"""Export the child table rows for one Master 2017-24 record as CSV."""
	doc = frappe.get_doc("Master 2017-24", name)
	doc.check_permission("read")

	meta = frappe.get_meta("Master 2017-24")
	table_field = next(
		(
			field
			for field in meta.fields
			if field.fieldtype == "Table" and field.options == "Detail 2017-24"
			),
		None,
	)
	if not table_field:
		frappe.throw(_("No Detail 2017-24 child table is configured."))

	child_meta = frappe.get_meta(table_field.options)
	fields = [
		field
		for field in child_meta.fields
		if field.fieldtype not in ("Section Break", "Column Break", "Tab Break") and field.fieldname
	]
	rows = frappe.get_all(
		table_field.options,
		filters={
			"parent": doc.name,
			"parenttype": "Master 2017-24",
			"parentfield": table_field.fieldname,
		},
		fields=[field.fieldname for field in fields],
		order_by="idx asc",
		limit_page_length=0,
	)

	output = io.StringIO(newline="")
	writer = csv.writer(output)
	writer.writerow([field.label or field.fieldname for field in fields])
	for row in rows:
		writer.writerow([row.get(field.fieldname) for field in fields])
	return output.getvalue()


@frappe.whitelist()
def download_child_rows(name: str) -> None:
	"""Send the child table CSV as a browser download."""
	frappe.local.response.filecontent = export_child_rows(name)
	frappe.local.response.type = "download"
	frappe.local.response.filename = f"Master_2017-24_{frappe.scrub(name)}.csv"
