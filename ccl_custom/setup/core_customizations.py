"""Keep company-specific standard-document changes in CCL Customizations."""

import frappe


def sync_core_customizations():
	"""Reapply local workspace and dashboard preferences after app migrations."""
	_sync_flow_workspace_access()
	_sync_dashboard_charts()
	_sync_stock_sidebar()


def _sync_flow_workspace_access():
	if not frappe.db.exists("Workspace", "Flow") or not frappe.db.exists("Role", "Account Director"):
		return
	doc = frappe.get_doc("Workspace", "Flow")
	if any(row.role == "Account Director" for row in doc.roles):
		return
	doc.append("roles", {"role": "Account Director"})
	doc.flags.ignore_validate = True
	doc.save(ignore_permissions=True, ignore_version=True)


def _sync_dashboard_charts():
	updates = {
		"Profit and Loss": {"show_values_over_chart": 1},
		"Sales Order Analysis": {
			"filters_json": '{"status":["To Bill","To Deliver"],"group_by_so":0,"from_date":"2026-11-21"}',
			"type": "Bar",
			"show_values_over_chart": 1,
		},
		"Department Wise Employee Count": {"type": "Heatmap", "show_values_over_chart": 0},
	}
	for name, values in updates.items():
		if frappe.db.exists("Dashboard Chart", name):
			frappe.db.set_value("Dashboard Chart", name, values, update_modified=False)


def _sync_stock_sidebar():
	"""Keep the company-specific Warehouse and Sales Order links in Stock sidebar."""
	if not frappe.db.exists("Sidebar", "Stock"):
		return

	sidebar = frappe.get_doc("Sidebar", "Stock")
	items = list(sidebar.items)

	warehouse = next(
		(item for item in items if item.get("link_type") == "DocType" and item.get("link_to") == "Warehouse"),
		None,
	)
	if not warehouse:
		return

	sales_order = next(
		(item for item in items if item.get("link_type") == "DocType" and item.get("link_to") == "Sales Order"),
		None,
	)
	if not sales_order:
		sales_order = sidebar.append(
			"items",
			{
				"child": 0,
				"collapsible": 1,
				"hidden": 0,
				"icon": "tool",
				"indent": 0,
				"is_default_module": 0,
				"item_type": "DocType",
				"keep_closed": 0,
				"label": "Sales Order",
				"link_doctype": "DocType",
				"link_to": "Sales Order",
				"link_type": "DocType",
				"open_in_new_tab": 1,
				"show_arrow": 0,
				"type": "Link",
			},
		)
	else:
		sales_order.label = "Sales Order"
		sales_order.icon = "tool"
		sales_order.open_in_new_tab = 1
		sales_order.item_type = "DocType"
		sales_order.link_doctype = "DocType"

	others = [item for item in sidebar.items if item not in (warehouse, sales_order)]
	home = next(
		(item for item in others if item.get("link_type") == "Workspace" and item.get("link_to") == "Stock"),
		None,
	)
	item = next(
		(item for item in others if item.get("link_type") == "DocType" and item.get("link_to") == "Item"),
		None,
	)

	ordered = []
	for row in others:
		ordered.append(row)
		if row is home:
			ordered.append(warehouse)
		if row is item:
			ordered.append(sales_order)

	if ordered != sidebar.items:
		sidebar.set("items", ordered)
		for idx, row in enumerate(sidebar.items, start=1):
			row.idx = idx
		sidebar.flags.ignore_validate = True
		sidebar.save(ignore_permissions=True, ignore_version=True)
