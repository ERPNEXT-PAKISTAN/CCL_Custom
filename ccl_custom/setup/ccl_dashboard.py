import frappe


def setup_ccl_dashboard():
	if not frappe.db.exists("Page", "ccl-dashboard"):
		frappe.get_doc({
			"doctype": "Page",
			"page_name": "ccl-dashboard",
			"title": "CCL",
			"module": "CCL Customizations",
			"standard": "Yes",
		}).insert(ignore_permissions=True)
	workspace_data = {
			"doctype": "Workspace",
			"name": "CCL",
			"label": "CCL",
			"title": "CCL",
			"module": "CCL Customizations",
			"public": 1,
			"is_default": 0,
			"icon": "chart-line",
			"content": '[{"id":"ccl-dashboard","type":"shortcut","data":{"shortcut_name":"CCL Dashboard","type":"Page","link_to":"ccl-dashboard","icon":"chart-line"}}]',
			"roles": [],
		}
	if frappe.db.exists("Workspace", "CCL"):
		workspace = frappe.get_doc("Workspace", "CCL")
		workspace.update(workspace_data)
		workspace.save(ignore_permissions=True)
	else:
		frappe.get_doc(workspace_data).insert(ignore_permissions=True)


def has_ccl_dashboard_permission():
	return frappe.has_permission("Quotation", "read")


@frappe.whitelist()
def get_competitor_matrix(from_date=None, to_date=None, customer=None, quotation=None, document_status="All", quotation_status="All"):
	filters = {"docstatus": 1 if document_status == "Submitted" else 0 if document_status == "Draft" else ["<", 2]}
	if from_date:
		filters["transaction_date"] = [">=", from_date]
	if quotation_status != "All":
		filters["status"] = quotation_status
	quotations = frappe.get_all("Quotation", filters=filters, fields=["name", "transaction_date", "customer_name", "currency"], order_by="transaction_date desc", limit_page_length=500)
	if to_date:
		quotations = [quote for quote in quotations if quote.transaction_date and str(quote.transaction_date) <= str(to_date)]
	if customer:
		quotations = [quote for quote in quotations if quote.customer_name == customer]
	if quotation:
		quotations = [quote for quote in quotations if quote.name == quotation]
	result = []
	for quote in quotations:
		doc = frappe.get_doc("Quotation", quote.name)
		rows_by_pair = {(row.item_idx, row.competitor): row for row in doc.competitor_rates}
		competitors = {row.competitor for row in doc.competitors if row.competitor}
		competitors.update(row.competitor for row in doc.competitor_rates if row.competitor)
		for item in doc.items:
			for competitor in competitors:
				row = rows_by_pair.get((item.idx, competitor))
				result.append({
					"quotation": quote.name,
					"transaction_date": quote.transaction_date,
					"customer": quote.customer_name,
					"currency": quote.currency,
					"item_code": item.item_code,
					"item_idx": item.idx,
					"item_name": item.item_name,
					"our_rate": item.rate,
					"competitor": competitor,
					"response_status": row.response_status if row else "Price Waiting",
					"competitor_rate": row.competitor_rate if row else None,
					"reason": row.reason if row else None,
				})
	return result
