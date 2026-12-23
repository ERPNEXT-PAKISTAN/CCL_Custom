import json

import frappe


def ensure_employee_checkin_monthly_matrix_workspace():
	workspace = frappe.get_doc("Workspace", "Shift & Attendance")
	changed = False
	shortcuts = [
		{
			"label": "Employee Check IN/OUT",
			"type": "URL",
			"url": "/desk/query-report/Employee%20Check%20IN%2FOUT",
		},
		{
			"label": "Employee Checkin with Present & Absent",
			"type": "Report",
			"link_to": "Employee Checkin with Present & Absent",
			"report_ref_doctype": "Employee Checkin",
		},
		{
			"label": "Employee Checkin Report",
			"type": "Report",
			"link_to": "Employee Checkin Report",
			"report_ref_doctype": "Employee Checkin",
		},
		{
			"label": "Employee Weekly Report",
			"type": "Report",
			"link_to": "Employee Weekly Report",
			"report_ref_doctype": "Employee Checkin",
		},
		{
			"label": "Employee Checkin Daily",
			"type": "Report",
			"link_to": "Employee Checkin Daily",
			"report_ref_doctype": "Employee Checkin",
		},
		{
			"label": "Employee Checkin Daily View",
			"type": "Page",
			"link_to": "employee-checkin-daily-view",
		},
		{
			"label": "Employee Checkin Monthly Matrix",
			"type": "Page",
			"link_to": "employee-checkin-monthly-matrix",
		},
	]
	for shortcut in shortcuts:
		if not any(item.label == shortcut["label"] for item in workspace.shortcuts):
			workspace.append("shortcuts", shortcut)
			changed = True

	content = json.loads(workspace.content or "[]")
	for index, shortcut in enumerate(shortcuts, 1):
		label = shortcut["label"]
		if not any(item.get("data", {}).get("shortcut_name") == label for item in content):
			content.append(
				{"id": f"attrep{index:04}", "type": "shortcut", "data": {"shortcut_name": label, "col": 3}}
			)
			workspace.content = json.dumps(content, separators=(",", ":"))
			changed = True

	if changed:
		workspace.flags.ignore_validate = True
		workspace.save(ignore_permissions=True, ignore_version=True)

	_sync_shift_attendance_sidebar(shortcuts[-2:])
	if changed:
		frappe.db.commit()

	return {
		"shortcuts": len(shortcuts),
		"pages": [shortcut["link_to"] for shortcut in shortcuts[-2:]],
	}


def _sync_shift_attendance_sidebar(pages):
	if not frappe.db.exists("Sidebar", "Shift & Attendance"):
		return
	sidebar = frappe.get_doc("Sidebar", "Shift & Attendance")
	changed = False
	for page in pages:
		if any(item.item_type == "Page" and item.link_to == page["link_to"] for item in sidebar.items):
			continue
		sidebar.append(
			"items",
			{
				"type": "Link",
				"item_type": "Page",
				"label": page["label"],
				"link_doctype": "Page",
				"link_type": "Page",
				"link_to": page["link_to"],
				"child": 1,
				"added": 0,
				"open_in_new_tab": 0,
			},
		)
		changed = True
	if changed:
		sidebar.flags.ignore_validate = True
		sidebar.save(ignore_permissions=True, ignore_version=True)
