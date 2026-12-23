frappe.pages["employee-checkin-monthly-matrix"].on_page_load = function (wrapper) {
	const page = frappe.ui.make_app_page({
		parent: wrapper,
		title: __("Employee Checkin Monthly Matrix"),
		single_column: true,
	});
	page.main.addClass("employee-checkin-monthly-matrix");
	page.main.html(`
		<div class="ecm-filter-panel">
			<div class="ecm-filter-grid">
				<div class="ecm-month-field"><label>${__("Month")}</label><input class="form-control ecm-month" type="month"></div>
				<div class="ecm-field" data-field="employee"></div>
				<div class="ecm-field" data-field="department"></div>
				<div class="ecm-field" data-field="branch"></div>
				<div class="ecm-field" data-field="device_id"></div>
			</div>
			<div class="ecm-actions"><span class="ecm-count text-muted"></span></div>
		</div>
		<div class="ecm-table-wrap"></div>
	`);

	const controls = {};
	for (const df of [
		{ fieldname: "employee", label: __("Employee"), fieldtype: "Link", options: "Employee" },
		{ fieldname: "department", label: __("Department"), fieldtype: "Link", options: "Department" },
		{ fieldname: "branch", label: __("Branch"), fieldtype: "Link", options: "Branch" },
		{ fieldname: "device_id", label: __("Location / Device"), fieldtype: "Link", options: "Attendance Device" },
	]) {
		controls[df.fieldname] = frappe.ui.form.make_control({
			df,
			parent: page.main.find(`.ecm-field[data-field="${df.fieldname}"]`),
			render_input: true,
		});
	}

	const today = frappe.datetime.get_today();
	page.main.find(".ecm-month").val(today.slice(0, 7));
	page.set_primary_action(__("Apply Filters"), () => load_monthly_matrix(page, controls));
	page.ecm_controls = controls;
	load_monthly_matrix(page, controls);
};

async function load_monthly_matrix(page, controls) {
	const filters = { month: page.main.find(".ecm-month").val() };
	for (const fieldname of ["employee", "department", "branch", "device_id"]) {
		filters[fieldname] = controls[fieldname].get_value() || "";
	}
	if (!filters.month) return;

	page.main.find(".ecm-table-wrap").html(`<div class="text-muted text-center p-4">${__("Loading attendance...")}</div>`);
	try {
		const response = await frappe.call({
			method: "ccl_custom.ccl_customizations.page.employee_checkin_monthly_matrix.employee_checkin_monthly_matrix.get_month_data",
			args: filters,
		});
		render_monthly_matrix(page, response.message || { rows: [], employees: 0, days_in_month: 31 });
	} catch (error) {
		page.main.find(".ecm-table-wrap").html(`<div class="text-danger text-center p-4">${frappe.utils.escape_html(error.message || __("Could not load attendance."))}</div>`);
	}
}

function render_monthly_matrix(page, payload) {
	const rowsByEmployee = new Map();
	for (const row of payload.rows || []) {
		if (!rowsByEmployee.has(row.employee)) {
			rowsByEmployee.set(row.employee, {
				employee: row.employee,
				employee_name: row.employee_name,
				department: row.department || "",
				attendance_device_id: row.attendance_device_id || "",
				days: {},
			});
		}
		const employee = rowsByEmployee.get(row.employee);
		employee.days[Number(row.day_number)] = row;
	}
	const employees = [...rowsByEmployee.values()];
	const departments = new Map();
	for (const employee of employees) {
		const department = employee.department || __("No Department");
		if (!departments.has(department)) departments.set(department, []);
		departments.get(department).push(employee);
	}
	const monthLabel = new Date(`${payload.month}-01T00:00:00`).toLocaleDateString(undefined, {
		month: "long",
		year: "numeric",
	});
	page.main.find(".ecm-count").text(
		__("{0} employees · {1}", [employees.length, monthLabel])
	);

	let table = `<table class="table table-bordered ecm-table"><thead><tr><th class="ecm-employee-head">${__("Employee")}</th><th class="ecm-device-head">${__("Device ID")}</th>`;
	for (let day = 1; day <= 31; day++) {
		table += `<th class="ecm-day-head${day > payload.days_in_month ? " ecm-invalid-day" : ""}">${day}</th>`;
	}
	table += `</tr></thead><tbody>`;
	if (!employees.length) {
		table += `<tr><td colspan="33" class="text-center text-muted p-4">${__("No check-ins found for these filters.")}</td></tr>`;
	} else {
		for (const [department, departmentEmployees] of [...departments.entries()].sort(([a], [b]) => a.localeCompare(b))) {
			table += `<tr class="ecm-department-row"><th colspan="33">${frappe.utils.escape_html(department)} <span>${departmentEmployees.length}</span></th></tr>`;
			for (const employee of departmentEmployees.sort((a, b) => (a.employee_name || a.employee).localeCompare(b.employee_name || b.employee))) {
				const name = frappe.utils.escape_html(employee.employee_name || employee.employee);
				const deviceId = frappe.utils.escape_html(employee.attendance_device_id || "—");
				table += `<tr><th class="ecm-employee-cell"><a href="/app/employee/${encodeURIComponent(employee.employee)}" target="_blank" rel="noopener noreferrer">${name}</a></th><td class="ecm-device-cell" title="${deviceId}">${deviceId}</td>`;
				for (let day = 1; day <= 31; day++) {
					const row = employee.days[day];
					if (!row || day > payload.days_in_month) {
						table += `<td class="ecm-day-cell${day > payload.days_in_month ? " ecm-invalid-day" : ""}"></td>`;
						continue;
					}
					const punch = (time, voucher, style) => time && voucher
						? `<span class="${style}"><a href="/app/employee-checkin/${encodeURIComponent(voucher)}" target="_blank" rel="noopener noreferrer" title="${frappe.utils.escape_html(voucher)}">${frappe.utils.escape_html(String(time))}</a></span>`
						: "";
					const inPunch = punch(row.in_time, row.last_in_voucher, "ecm-in");
					const outPunch = punch(row.out_time, row.last_out_voucher, "ecm-out");
					table += `<td class="ecm-day-cell"><div class="ecm-punches">${inPunch}${outPunch}</div></td>`;
				}
				table += `</tr>`;
			}
		}
	}
	table += `</tbody></table>`;
	page.main.find(".ecm-table-wrap").html(table);
}
