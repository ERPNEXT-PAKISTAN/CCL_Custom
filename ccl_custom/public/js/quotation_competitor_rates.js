frappe.ui.form.on("Quotation", {
	refresh(frm) {
		render_competitor_matrix(frm);
		frm.add_custom_button(__("Update All Items"), () => frm.trigger("sync_competitor_rate_items"));
		frm.add_custom_button(__("Update Selected Item"), () => {
			const items = frm.doc.items || [];
			const competitors = (frm.doc.competitors || []).map(row => row.competitor).filter(Boolean);
			if (!items.length || !competitors.length) {
				frappe.msgprint(__("Add quotation items and select at least one competitor first."));
				return;
			}
			const itemOptions = items.map((row, index) => `${row.item_name || row.item_code}${index ? "\u200b".repeat(index) : ""}`);
			const dialog = new frappe.ui.Dialog({
				title: __("Update Selected Item"),
				fields: [
					{ fieldname: "item", fieldtype: "Select", label: __("Item"), options: itemOptions.join("\n"), reqd: 1 },
					{ fieldname: "competitor", fieldtype: "Link", label: __("Competitor"), options: "Competitor", get_query: () => ({ filters: { name: ["in", competitors] } }), reqd: 1 },
				],
				primary_action_label: __("Update"),
				primary_action(values) {
					const selectedItem = items[itemOptions.indexOf(values.item)];
					if (!selectedItem) return;
					const currentRows = frm.doc.competitor_rates || [];
					const existing = currentRows.find(row => row.item_idx === selectedItem.idx && row.item_code === selectedItem.item_code && row.competitor === values.competitor);
					if (existing) {
						frappe.msgprint(__("A comparison row for this item and competitor already exists."));
						return;
					}
				const row = frm.add_child("competitor_rates");
				row.item_idx = selectedItem.idx;
				row.item_code = selectedItem.item_code;
				row.item_name = selectedItem.item_name;
				row.our_rate = selectedItem.rate;
				row.competitor = values.competitor;
				row.response_status = "Price Waiting";
				frm.refresh_field("competitor_rates");
				render_competitor_matrix(frm);
					dialog.hide();
				},
			});
			dialog.show();
		});
		setTimeout(() => color_competitor_rates(frm), 250);
	},
	competitors_add(frm) {
		frm.trigger("sync_competitor_rate_items");
	},
	competitor(frm) {
		frm.trigger("sync_competitor_rate_items");
	},
	items_add(frm) {
		frm.trigger("sync_competitor_rate_items", frm.doc.items.at(-1)?.idx);
	},
	items_remove(frm) {
		frm.trigger("sync_competitor_rate_items");
	},
	items_on_form_rendered(frm) {
		frm.trigger("sync_competitor_rate_items");
	},
	sync_competitor_rate_items(frm, selection) {
		if (!frm.fields_dict.competitor_rates) return;
		const source = frm.doc.items || [];
		const rows = frm.doc.competitor_rates || [];
		const competitors = (frm.doc.competitors || []).map(row => row.competitor).filter(Boolean);
		const selectedItemIdx = selection?.itemIdx;
		for (const item of source) {
			if (selectedItemIdx && item.idx !== Number(selectedItemIdx)) continue;
			const selectedCompetitors = selection?.competitor ? [selection.competitor] : (competitors.length ? competitors : [""]);
			for (const competitor of selectedCompetitors) {
				const existing = rows.find(row => row.item_idx === item.idx && row.item_code === item.item_code && row.competitor === competitor);
				if (existing) {
					existing.item_name = item.item_name;
					existing.our_rate = item.rate;
					existing.rate_difference = flt(existing.competitor_rate) - flt(item.rate);
					continue;
				}
				const row = frm.add_child("competitor_rates");
				row.item_code = item.item_code;
				row.item_name = item.item_name;
				row.item_idx = item.idx;
				row.our_rate = item.rate;
				row.competitor = competitor;
				row.response_status = "Price Waiting";
			}
		}
		frm.refresh_field("competitor_rates");
		render_competitor_matrix(frm);
				setTimeout(() => color_competitor_rates(frm), 100);
	},
});

frappe.ui.form.on("Quotation Item", {
	rate(frm) {
		frm.trigger("sync_competitor_rate_items");
	},
	item_code(frm) {
		frm.trigger("sync_competitor_rate_items");
	},
});

frappe.ui.form.on("Quotation Competitor Rate", {
	response_status(frm, cdt, cdn) {
		const row = locals[cdt][cdn];
		const gridRow = frm.fields_dict.competitor_rates.grid.grid_rows_by_docname[cdn];
		gridRow?.toggle_reqd("competitor_rate", row.response_status === "Quoted");
	},
	competitor_rate(frm, cdt, cdn) {
		const row = locals[cdt][cdn];
		if (row.competitor_rate != null && row.competitor_rate !== "" && row.response_status !== "Quoted") {
			frappe.model.set_value(cdt, cdn, "response_status", "Quoted");
		}
		row.rate_difference = row.competitor_rate == null || row.competitor_rate === "" ? null : flt(row.competitor_rate) - flt(row.our_rate);
		frm.refresh_field("competitor_rates");
		render_competitor_matrix(frm);
		setTimeout(() => color_competitor_rates(frm), 100);
	},
});

frappe.ui.form.on("Quotation", {
	validate(frm) {
		for (const row of frm.doc.competitor_rates || []) {
			if (row.response_status === "Quoted" && (row.competitor_rate == null || row.competitor_rate === "")) {
				frappe.throw(__("Competitor Rate is required when Response Status is Quoted."));
			}
		}
	},
});

function color_competitor_rates(frm) {
	const rows = frm.doc.competitor_rates || [];
	const lowestByItem = new Map();
	for (const row of rows) {
		const key = `${row.item_idx}:${row.item_code}`;
		const prices = [flt(row.our_rate)];
		if (row.response_status === "Quoted" && row.competitor_rate != null && row.competitor_rate !== "") prices.push(flt(row.competitor_rate));
		const itemMinimum = Math.min(...prices);
		const current = lowestByItem.get(key);
		if (current == null || itemMinimum < current) lowestByItem.set(key, itemMinimum);
	}
	const field = frm.fields_dict.competitor_rates;
	if (!field?.grid) return;
	for (const row of rows) {
		const gridRow = field.grid.grid_rows_by_docname[row.name];
		const element = gridRow?.row?.[0] || gridRow?.row;
		if (!element) continue;
		const key = `${row.item_idx}:${row.item_code}`;
		const lowRate = lowestByItem.get(key);
		const ourWinner = lowRate != null && flt(row.our_rate) === lowRate;
		const competitorWinner = row.response_status === "Quoted" && row.competitor_rate != null && row.competitor_rate !== "" && lowRate != null && flt(row.competitor_rate) === lowRate;
		const paint = (fieldname, background, color) => {
			const cell = element.querySelector(`[data-fieldname="${fieldname}"]`);
			if (!cell) return;
			cell.style.backgroundColor = background || "";
			cell.style.color = color || "";
			cell.style.fontWeight = background ? "600" : "";
		};
		paint("our_rate", ourWinner ? "#d1fae5" : "", ourWinner ? "#065f46" : "");
		paint("competitor_rate", competitorWinner ? "#d1fae5" : "", competitorWinner ? "#065f46" : "");
		paint("rate_difference", "", "");
		paint("competitor", competitorWinner ? "#d1fae5" : "", competitorWinner ? "#065f46" : "");
		if (ourWinner) element.setAttribute("title", __("Lowest price for this item"));
		else if (competitorWinner) element.setAttribute("title", __("Lowest price for this item"));
		else element.removeAttribute("title");
	}
}

function render_competitor_matrix(frm) {
	const wrapper = frm.fields_dict.competitor_rates_report?.$wrapper;
	if (!wrapper) return;
	const competitors = [...new Set((frm.doc.competitor_rates || []).map(row => row.competitor).filter(Boolean))];
	const format = value => value == null || value === "" ? "—" : format_currency(value, frm.doc.currency);
	let html = `<div style="display:flex;justify-content:flex-end;margin-bottom:10px"><button class="btn btn-primary btn-sm" data-action="save-competitor-matrix">${__("Save Competitor Prices")}</button></div><div style="overflow:auto;border:1px solid #9aa8b5;border-radius:10px"><table class="table" style="table-layout:fixed;min-width:720px;margin:0;border-collapse:collapse;color:#243746"><thead><tr style="background:#176b68;color:#fff"><th style="width:320px;white-space:normal;padding:12px 14px;border:1px solid #547d7b;text-align:center;vertical-align:middle">${__("Item")}</th><th style="width:105px;white-space:normal;padding:12px 10px;border:1px solid #547d7b;text-align:center;vertical-align:middle;background:#125452">${__("Our Rate")}</th>${competitors.map(name => `<th style="width:120px;white-space:normal;overflow-wrap:anywhere;line-height:1.25;padding:12px 10px;border:1px solid #547d7b;text-align:center;vertical-align:middle">${frappe.utils.escape_html(name)}</th>`).join("")}</tr></thead><tbody>`;
	for (const item of frm.doc.items || []) {
		const itemRows = (frm.doc.competitor_rates || []).filter(row => row.item_idx === item.idx && row.item_code === item.item_code);
		const quoted = itemRows.filter(row => row.response_status === "Quoted" && row.competitor_rate != null && row.competitor_rate !== "");
		const minimum = Math.min(flt(item.rate), ...quoted.map(row => flt(row.competitor_rate)));
		const competitorUnderOurRate = quoted.some(row => flt(row.competitor_rate) < flt(item.rate));
		const ourRateLowest = quoted.length > 0 && flt(item.rate) <= Math.min(...quoted.map(row => flt(row.competitor_rate)));
		const winnerStyle = "color:#16803c;font-weight:700";
		html += `<tr style="background:#fff"><th style="white-space:normal;overflow-wrap:anywhere;padding:10px 14px;background:#fff;color:#263b53;border:1px solid #b8c2cc">${frappe.utils.escape_html(item.item_name || item.item_code)}</th><td style="white-space:nowrap;padding:10px;border:1px solid #b8c2cc;background:#e8f1fb;color:${ourRateLowest ? "#16803c" : competitorUnderOurRate ? "#c0392b" : "#1d4ed8"};font-weight:700">${format(item.rate)}</td>`;
		for (const competitor of competitors) {
			const row = itemRows.find(rate => rate.competitor === competitor);
			const hasPrice = row?.response_status === "Quoted" && row.competitor_rate != null && row.competitor_rate !== "";
			const statuses = ["Quoted", "Not Quoted", "Non Response", "Objection", "Rejected", "Price Waiting", "Other"];
			html += `<td style="white-space:normal;overflow-wrap:anywhere;padding:8px;border:1px solid #b8c2cc;${hasPrice && flt(row.competitor_rate) === minimum ? winnerStyle : ""}">${row ? `<div style="display:grid;gap:5px"><select class="form-control input-sm competitor-matrix-status" data-row="${row.name}" style="background:#f3f4f6">${statuses.map(status => `<option value="${status}" ${row.response_status === status ? "selected" : ""}>${__(status)}</option>`).join("")}</select><input type="number" min="0" step="any" class="form-control input-sm competitor-matrix-rate" data-row="${row.name}" value="${row.competitor_rate ?? ""}" placeholder="${__("Rate")}" style="min-width:90px;background:#f3f4f6"></div>` : `<span style="color:#778b8a;font-size:12px">—</span>`}</td>`;
		}
		html += "</tr>";
	}
	html += "</tbody></table></div>";
	wrapper.html(html);
	wrapper.off("click", '[data-action="save-competitor-matrix"]');
	wrapper.on("click", '[data-action="save-competitor-matrix"]', async () => {
		for (const input of wrapper.find(".competitor-matrix-rate")) {
			const row = (frm.doc.competitor_rates || []).find(rate => rate.name === input.dataset.row);
			if (!row) continue;
			const value = input.value;
			const hasEnteredRate = value !== "" && Number.isFinite(Number(value));
			const statusInput = wrapper.find(`.competitor-matrix-status[data-row="${row.name}"]`);
			const selectedStatus = statusInput.val() || row.response_status;
			const status = hasEnteredRate && selectedStatus === "Price Waiting" ? "Quoted" : selectedStatus;
			await frappe.model.set_value(row.doctype, row.name, "competitor_rate", hasEnteredRate ? Number(value) : null);
			await frappe.model.set_value(row.doctype, row.name, "response_status", status);
			await frappe.model.set_value(row.doctype, row.name, "rate_difference", hasEnteredRate ? Number(value) - flt(row.our_rate) : null);
		}
		frm.refresh_field("competitor_rates");
		await frm.save();
		frappe.show_alert({ message: __("Competitor prices saved"), indicator: "green" });
		render_competitor_matrix(frm);
	});
}
