import frappe


def setup_employee_checkin_time_index():
	if frappe.db.table_exists("Employee Checkin"):
		frappe.db.add_index("Employee Checkin", ["time"], "employee_checkin_time_idx")
