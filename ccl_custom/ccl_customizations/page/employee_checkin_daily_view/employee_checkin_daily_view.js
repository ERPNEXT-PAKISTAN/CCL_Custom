frappe.pages["employee-checkin-daily-view"].on_page_load = function (wrapper) {
	const page = frappe.ui.make_app_page({
		parent: wrapper,
		title: __("Employee Checkin Daily View"),
		single_column: true,
	});
	page.main.addClass("employee-checkin-daily-view");
	page.main.html(`
		<div class="ec-filter-panel ec-panel">
			<div class="ec-calendar">
				<div class="ec-calendar-heading">
					<button class="btn btn-default btn-xs ec-month-prev" aria-label="${__("Previous month")}">‹</button>
					<strong class="ec-calendar-month"></strong>
					<button class="btn btn-default btn-xs ec-month-next" aria-label="${__("Next month")}">›</button>
				</div>
				<div class="ec-day-grid"></div>
			</div>
			<div class="ec-filter-grid">
				<div class="ec-field" data-field="from_date"></div>
				<div class="ec-field" data-field="to_date"></div>
				<div class="ec-field" data-field="employee"></div>
				<div class="ec-field" data-field="department"></div>
				<div class="ec-field" data-field="branch"></div>
				<div class="ec-field" data-field="device_id"></div>
			</div>
		</div>
		<div class="ec-summary"></div>
		<div class="ec-table-wrap ec-panel"></div>
		<div class="ec-pagination"></div>
	`);

	const fields = [
		{ fieldname: "from_date", label: __("From Date"), fieldtype: "Date", reqd: 1 },
		{ fieldname: "to_date", label: __("To Date"), fieldtype: "Date", reqd: 1 },
		{ fieldname: "employee", label: __("Employee"), fieldtype: "Link", options: "Employee" },
		{ fieldname: "department", label: __("Department"), fieldtype: "Link", options: "Department" },
		{ fieldname: "branch", label: __("Branch"), fieldtype: "Link", options: "Branch" },
		{ fieldname: "device_id", label: __("Location / Device"), fieldtype: "Link", options: "Attendance Device" },
	];
	const controls = {};
	for (const df of fields) {
		const parent = page.main.find(`.ec-field[data-field="${df.fieldname}"]`);
		controls[df.fieldname] = frappe.ui.form.make_control({ df, parent, render_input: true });
	}

	const today = frappe.datetime.get_today();
	controls.from_date.set_value(today);
	controls.to_date.set_value(today);
	page.ec_calendar_month = `${today.slice(0, 7)}-01`;
	page.ec_selected_day = Number(today.slice(8, 10));
	render_day_calendar(page, controls);
	page.set_primary_action(__("Apply Filters"), () => {
		page.ec_start = 0;
		sync_calendar_to_date(page, controls.to_date.get_value());
		load_daily_checkins(page, controls);
	});

	page.main.on("click", ".ec-month-prev, .ec-month-next", function () {
		const shift = $(this).hasClass("ec-month-prev") ? -1 : 1;
		const currentMonth = new Date(`${page.ec_calendar_month}T00:00:00`);
		currentMonth.setMonth(currentMonth.getMonth() + shift);
		page.ec_calendar_month = calendar_date(currentMonth.getFullYear(), currentMonth.getMonth() + 1, 1);
		page.ec_selected_day = Math.min(page.ec_selected_day, days_in_calendar_month(page.ec_calendar_month));
		set_calendar_day(page, controls, page.ec_selected_day);
	});

	page.main.on("click", ".ec-day-button", function () {
		set_calendar_day(page, controls, Number($(this).data("day")));
	});

	page.main.on("click", ".ec-page-prev, .ec-page-next", function () {
		page.ec_start = Number($(this).data("start")) || 0;
		load_daily_checkins(page, controls);
	});

	page.ec_start = 0;
	load_daily_checkins(page, controls);
};

function calendar_date(year, month, day) {
	return `${year}-${String(month).padStart(2, "0")}-${String(day).padStart(2, "0")}`;
}

function days_in_calendar_month(monthDate) {
	const date = new Date(`${monthDate}T00:00:00`);
	return new Date(date.getFullYear(), date.getMonth() + 1, 0).getDate();
}

function sync_calendar_to_date(page, dateValue) {
	if (!dateValue) return;
	page.ec_calendar_month = `${dateValue.slice(0, 7)}-01`;
	page.ec_selected_day = Number(dateValue.slice(8, 10));
	render_day_calendar(page);
}

function set_calendar_day(page, controls, day) {
	page.ec_selected_day = day;
	const month = new Date(`${page.ec_calendar_month}T00:00:00`);
	const selectedDate = calendar_date(month.getFullYear(), month.getMonth() + 1, day);
	controls.from_date.set_value(selectedDate);
	controls.to_date.set_value(selectedDate);
	page.ec_start = 0;
	render_day_calendar(page);
	load_daily_checkins(page, controls);
}

function render_day_calendar(page) {
	const monthDate = new Date(`${page.ec_calendar_month}T00:00:00`);
	const year = monthDate.getFullYear();
	const month = monthDate.getMonth();
	const days = new Date(year, month + 1, 0).getDate();
	let grid = "";
	for (let day = 1; day <= days; day++) {
		const selected = day === page.ec_selected_day ? " active" : "";
		grid += `<button class="ec-day-button${selected}" data-day="${day}">${day}</button>`;
	}
	grid += Array.from({ length: 31 - days }, () => `<span class="ec-day-spacer"></span>`).join("");
	page.main.find(".ec-calendar-month").text(monthDate.toLocaleDateString(undefined, { month: "long", year: "numeric" }));
	page.main.find(".ec-day-grid").html(grid);
}

async function load_daily_checkins(page, controls) {
	const filters = {};
	for (const fieldname of ["from_date", "to_date", "employee", "department", "branch", "device_id"]) {
		filters[fieldname] = controls[fieldname].get_value() || "";
	}
	if (!filters.from_date || !filters.to_date) return;

	page.main.find(".ec-table-wrap").html(`<div class="text-muted text-center p-4">${__("Loading attendance...")}</div>`);
	try {
		const response = await frappe.call({
			method: "ccl_custom.ccl_customizations.page.employee_checkin_daily_view.employee_checkin_daily_view.get_data",
			args: { ...filters, start: page.ec_start || 0, page_length: 100 },
		});
		render_daily_checkins(page, response.message || { rows: [], total: 0, summary: {} });
	} catch (error) {
		page.main.find(".ec-table-wrap").html(`<div class="text-danger text-center p-4">${frappe.utils.escape_html(error.message || __("Could not load attendance."))}</div>`);
	}
}

function render_daily_checkins(page, payload) {
	const rows = payload.rows || [];
	const summary = payload.summary || {};
	const total = Number(payload.total || 0);
	const start = Number(page.ec_start || 0);
	const pageLength = 100;
	const number = (value) => frappe.format(Number(value || 0), { fieldtype: "Int" });
	const cards = [
		[__("Present"), summary.employees],
		[__("Male Present"), summary.male_employees],
		[__("Female Present"), summary.female_employees],
		[__("Total Active"), summary.active_employees],
		[__("With OUT Punch"), summary.with_out],
		[__("Missing OUT"), summary.missing_out],
	];
	page.main.find(".ec-summary").html(cards.map(([label, value]) => `
		<div class="ec-stat ec-panel">
			<div class="ec-stat-label">${label}</div>
			<div class="ec-stat-value">${number(value)}</div>
		</div>
	`).join(""));

	let table = `<table class="table table-hover ec-table"><thead><tr>
		<th>${__("Employee")}</th><th>${__("Date")}</th><th>${__("IN")}</th><th>${__("OUT")}</th><th>${__("Hours")}</th><th>${__("Shift H")}</th><th>${__("Department")}</th><th>${__("Shift Details")}</th><th>${__("Holiday List")}</th>
	</tr></thead><tbody>`;
	if (!rows.length) {
		table += `<tr><td colspan="9" class="text-center text-muted p-4">${__("No check-ins found for these filters.")}</td></tr>`;
	} else {
		for (const row of rows) {
			const employee = frappe.utils.escape_html(row.employee_name || row.employee || "");
			const employeeRoute = `/app/employee/${encodeURIComponent(row.employee)}`;
			const checkinDate = frappe.datetime.str_to_user(row.checkin_date);
			const text = (value) => value ? frappe.utils.escape_html(String(value)) : "—";
			const inValue = row.in_time
				? `<a class="ec-time-in" href="/app/employee-checkin/${encodeURIComponent(row.last_in_voucher)}" target="_blank" rel="noopener noreferrer" title="${frappe.utils.escape_html(row.last_in_voucher || "")}">${frappe.utils.escape_html(String(row.in_time))}</a>`
				: `<span class="ec-missing">—</span>`;
			const outValue = row.out_time
				? `<a class="ec-time-out" href="/app/employee-checkin/${encodeURIComponent(row.last_out_voucher)}" target="_blank" rel="noopener noreferrer" title="${frappe.utils.escape_html(row.last_out_voucher || "")}">${frappe.utils.escape_html(String(row.out_time))}</a>`
				: `<span class="ec-missing">—</span>`;
			const hours = row.hours == null
				? `<span class="ec-missing">—</span>`
				: `<span class="ec-hours">${frappe.utils.escape_html(String(row.hours))} h</span>`;
			const netShiftHours = row.net_shift_hours == null
				? "—"
				: `<span class="ec-shift-hours">${Number(row.net_shift_hours).toLocaleString(undefined, { maximumFractionDigits: 2 })}-H</span>`;
			const shiftDetails = [
				text(row.shift),
				row.shift_start_time && row.shift_end_time ? `${text(row.shift_start_time)}–${text(row.shift_end_time)}` : "",
				row.break_time_minutes == null ? "" : `${text(row.break_time_minutes)} min break`,
			].filter((value) => value && value !== "—").join(" · ") || "—";
			table += `<tr>
				<td><a class="ec-employee-link" href="${employeeRoute}">${employee}</a></td>
				<td><span class="text-muted">${frappe.utils.escape_html(checkinDate)}</span></td>
				<td>${inValue}</td><td>${outValue}</td><td>${hours}</td><td>${netShiftHours}</td>
				<td>${text(row.department)}</td><td class="ec-shift-details">${shiftDetails}</td><td>${text(row.holiday_list)}</td>
			</tr>`;
		}
	}
	table += `</tbody></table>`;
	page.main.find(".ec-table-wrap").html(table);

	const to = Math.min(start + pageLength, total);
	const from = total ? start + 1 : 0;
	page.main.find(".ec-pagination").html(`
		<span>${__("Showing {0}–{1} of {2} daily records", [from, to, total])}</span>
		<div>
			<button class="btn btn-default btn-xs ec-page-prev" data-start="${Math.max(0, start - pageLength)}" ${start <= 0 ? "disabled" : ""}>${__("Previous")}</button>
			<button class="btn btn-default btn-xs ec-page-next" data-start="${start + pageLength}" ${start + pageLength >= total ? "disabled" : ""}>${__("Next")}</button>
		</div>
	`);
}
