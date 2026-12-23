import frappe
from frappe import _
from frappe.utils import getdate


@frappe.whitelist()
def get_data(
	from_date: str,
	to_date: str,
	employee: str | None = None,
	department: str | None = None,
	branch: str | None = None,
	device_id: str | None = None,
	start: int = 0,
	page_length: int = 100,
):
	if not frappe.has_permission("Employee Checkin", "read"):
		frappe.throw(_("You do not have permission to view Employee Checkins"), frappe.PermissionError)

	from_date = getdate(from_date)
	to_date = getdate(to_date)
	if from_date > to_date:
		frappe.throw(_("From Date must be on or before To Date"))
	if (to_date - from_date).days > 92:
		frappe.throw(_("Choose a date range of 93 days or less"))

	start = max(int(start or 0), 0)
	page_length = min(max(int(page_length or 100), 1), 200)
	where = [
		"ec.time >= %(from_date)s",
		"ec.time < DATE_ADD(%(to_date)s, INTERVAL 1 DAY)",
	]
	values = {"from_date": from_date, "to_date": to_date}
	for field, value, column in (
		("employee", employee, "ec.employee"),
		("department", department, "e.department"),
		("branch", branch, "e.branch"),
		("device_id", device_id, "ec.device_id"),
	):
		if value:
			where.append(f"{column} = %({field})s")
			values[field] = value
	where_sql = " AND ".join(where)

	daily_rows = (
		"SELECT ec.employee, ec.employee_name, e.department, DATE(ec.time) AS checkin_date, "
		"MAX(CASE WHEN ec.log_type = 'IN' THEN ec.time END) AS last_in, "
		"MAX(CASE WHEN ec.log_type = 'OUT' THEN ec.time END) AS last_out, "
		"SUBSTRING_INDEX(MAX(CASE WHEN ec.log_type = 'IN' THEN "
		"CONCAT(DATE_FORMAT(ec.time, '%%Y%%m%%d%%H%%i%%s'), '|', ec.name) END), '|', -1) AS last_in_voucher, "
		"SUBSTRING_INDEX(MAX(CASE WHEN ec.log_type = 'OUT' THEN "
		"CONCAT(DATE_FORMAT(ec.time, '%%Y%%m%%d%%H%%i%%s'), '|', ec.name) END), '|', -1) AS last_out_voucher, "
		"MAX(ec.shift) AS shift, "
		"MIN(ec.shift_start) AS shift_start, MAX(ec.shift_end) AS shift_end, "
		"MAX(st.custom_net_shift_hours) AS net_shift_hours, "
		"MAX(st.custom_break_time_minutes) AS break_time_minutes, "
		"MAX(st.holiday_list) AS holiday_list "
		"FROM `tabEmployee Checkin` ec "
		"INNER JOIN `tabEmployee` e ON e.name = ec.employee "
		"LEFT JOIN `tabShift Type` st ON st.name = ec.shift "
		f"WHERE {where_sql} "
		"GROUP BY ec.employee, ec.employee_name, e.department, DATE(ec.time)"
	)
	page_values = {**values, "limit": page_length, "offset": start}
	rows = frappe.db.sql(
		"SELECT daily.employee, daily.employee_name, daily.department, daily.checkin_date, "
		"TIME(daily.last_in) AS in_time, TIME(daily.last_out) AS out_time, "
		"daily.last_in_voucher, daily.last_out_voucher, daily.shift, "
		"TIME(daily.shift_start) AS shift_start_time, "
		"TIME(daily.shift_end) AS shift_end_time, daily.net_shift_hours, "
		"daily.break_time_minutes, daily.holiday_list, "
		"CASE WHEN daily.last_in IS NOT NULL AND daily.last_out IS NOT NULL "
		"THEN ROUND(TIMESTAMPDIFF(MINUTE, daily.last_in, daily.last_out) / 60, 2) END AS hours "
		f"FROM ({daily_rows}) daily "
		"ORDER BY daily.checkin_date DESC, daily.employee_name ASC "
		"LIMIT %(limit)s OFFSET %(offset)s",
		page_values,
		as_dict=True,
	)
	stats = frappe.db.sql(
		"SELECT COUNT(DISTINCT ec.employee, DATE(ec.time)) AS total_days, "
		"COUNT(DISTINCT ec.employee) AS employees, "
		"COUNT(DISTINCT CASE WHEN e.gender = 'Male' THEN ec.employee END) AS male_employees, "
		"COUNT(DISTINCT CASE WHEN e.gender = 'Female' THEN ec.employee END) AS female_employees, "
		"COUNT(DISTINCT IF(ec.log_type = 'OUT', ec.employee, NULL), "
		"IF(ec.log_type = 'OUT', DATE(ec.time), NULL)) AS with_out "
		"FROM `tabEmployee Checkin` ec "
		"INNER JOIN `tabEmployee` e ON e.name = ec.employee "
		f"WHERE {where_sql}",
		values,
		as_dict=True,
	)[0]
	stats.missing_out = (stats.total_days or 0) - (stats.with_out or 0)
	active_employee_filters = {"status": "Active"}
	for field in ("employee", "department", "branch"):
		if values.get(field):
			active_employee_filters["name" if field == "employee" else field] = values[field]
	stats.active_employees = frappe.db.count("Employee", active_employee_filters)

	return {"rows": rows, "total": stats.total_days or 0, "summary": stats}
