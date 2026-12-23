import calendar
from datetime import datetime

import frappe
from frappe import _
from frappe.utils import add_months, getdate


@frappe.whitelist()
def get_month_data(
	month: str,
	employee: str | None = None,
	department: str | None = None,
	branch: str | None = None,
	device_id: str | None = None,
):
	if not frappe.has_permission("Employee Checkin", "read"):
		frappe.throw(_("You do not have permission to view Employee Checkins"), frappe.PermissionError)

	try:
		month_start = getdate(datetime.strptime(month, "%Y-%m").strftime("%Y-%m-01"))
	except (TypeError, ValueError):
		frappe.throw(_("Choose a valid month"))
	month_end = add_months(month_start, 1)

	where = ["ec.time >= %(month_start)s", "ec.time < %(month_end)s"]
	values = {"month_start": month_start, "month_end": month_end}
	for field, value, column in (
		("employee", employee, "ec.employee"),
		("department", department, "e.department"),
		("branch", branch, "e.branch"),
		("device_id", device_id, "ec.device_id"),
	):
		if value:
			where.append(f"{column} = %({field})s")
			values[field] = value

	rows = frappe.db.sql(
		"SELECT ec.employee, ec.employee_name, e.department, DAY(ec.time) AS day_number, "
		"MAX(e.attendance_device_id) AS attendance_device_id, "
		"TIME(MAX(CASE WHEN ec.log_type = 'IN' THEN ec.time END)) AS in_time, "
		"TIME(MAX(CASE WHEN ec.log_type = 'OUT' THEN ec.time END)) AS out_time, "
		"SUBSTRING_INDEX(MAX(CASE WHEN ec.log_type = 'IN' THEN "
		"CONCAT(DATE_FORMAT(ec.time, '%%Y%%m%%d%%H%%i%%s'), '|', ec.name) END), '|', -1) AS last_in_voucher, "
		"SUBSTRING_INDEX(MAX(CASE WHEN ec.log_type = 'OUT' THEN "
		"CONCAT(DATE_FORMAT(ec.time, '%%Y%%m%%d%%H%%i%%s'), '|', ec.name) END), '|', -1) AS last_out_voucher "
		"FROM `tabEmployee Checkin` ec "
		"INNER JOIN `tabEmployee` e ON e.name = ec.employee "
		f"WHERE {' AND '.join(where)} "
		"GROUP BY ec.employee, ec.employee_name, e.department, DAY(ec.time) "
		"ORDER BY ec.employee_name ASC, DAY(ec.time) ASC",
		values,
		as_dict=True,
	)
	return {
		"month": month_start.strftime("%Y-%m"),
		"days_in_month": calendar.monthrange(month_start.year, month_start.month)[1],
		"rows": rows,
		"employees": len({row.employee for row in rows}),
	}
