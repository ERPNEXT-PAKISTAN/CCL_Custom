"""Keep company-specific standard-document changes in CCL Customizations."""

import frappe


def sync_core_customizations():
	"""Reapply local workspace and dashboard preferences after app migrations."""
	_sync_flow_workspace_access()
	_sync_dashboard_charts()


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
			"filters_json": '{"status":["To Bill","To Deliver"],"group_by_so":0,"from_date":"2026-11-15"}',
			"type": "Line",
			"show_values_over_chart": 1,
		},
		"Department Wise Employee Count": {"type": "Heatmap", "show_values_over_chart": 0},
	}
	for name, values in updates.items():
		if frappe.db.exists("Dashboard Chart", name):
			frappe.db.set_value("Dashboard Chart", name, values, update_modified=False)
