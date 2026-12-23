frappe.ui.form.on("Shift Type", {
	refresh(frm) {
		frm.toggle_display(
			["custom_break_time_minutes", "custom_net_shift_hours"],
			!!frm.doc.custom_deduct_break_time
		);
		calculate_net_shift_hours(frm);
	},

	custom_deduct_break_time(frm) {
		frm.toggle_display(
			["custom_break_time_minutes", "custom_net_shift_hours"],
			!!frm.doc.custom_deduct_break_time
		);
		calculate_net_shift_hours(frm);
	},

	start_time: calculate_net_shift_hours,
	end_time: calculate_net_shift_hours,
	custom_break_time_minutes: calculate_net_shift_hours,
});

function calculate_net_shift_hours(frm) {
	if (!frm.doc.custom_deduct_break_time || !frm.doc.start_time || !frm.doc.end_time) {
		return;
	}

	const to_minutes = (time) => {
		const [hours, minutes, seconds = 0] = time.split(":").map(Number);
		return hours * 60 + minutes + seconds / 60;
	};

	let shift_minutes = to_minutes(frm.doc.end_time) - to_minutes(frm.doc.start_time);
	if (shift_minutes <= 0) shift_minutes += 24 * 60;

	const break_minutes = Math.max(0, Number(frm.doc.custom_break_time_minutes) || 0);
	frm.set_value("custom_net_shift_hours", Math.max(0, shift_minutes - break_minutes) / 60);
}
