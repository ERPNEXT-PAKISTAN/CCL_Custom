frappe.pages["ccl-dashboard"].on_page_load = function (wrapper) {
	const page = frappe.ui.make_app_page({ parent: wrapper, title: __("CCL Competitor Dashboard"), single_column: true });
	page.main.addClass("ccl-dashboard");
	page.main.html(`<div class="ccl-report-filters" style="display:flex;gap:12px;align-items:end;margin:16px 0;flex-wrap:wrap"></div><div class="ccl-matrix" style="overflow:auto"></div>`);
	const filters = [
		{ fieldname: "from_date", label: __("From Date"), fieldtype: "Date" },
		{ fieldname: "to_date", label: __("To Date"), fieldtype: "Date" },
		{ fieldname: "customer", label: __("Customer"), fieldtype: "Link", options: "Customer" },
		{ fieldname: "quotation", label: __("Quotation No."), fieldtype: "Link", options: "Quotation" },
		{ fieldname: "document_status", label: __("Document Status"), fieldtype: "Select", options: "All\nDraft\nSubmitted" },
		{ fieldname: "quotation_status", label: __("Quotation Status"), fieldtype: "Select", options: "All\nDraft\nOpen\nReplied\nPartially Ordered\nOrdered\nLost\nCancelled\nExpired" },
	];
	const controls = {};
	for (const df of filters) {
		const control = frappe.ui.form.make_control({ df, parent: page.main.find(".ccl-report-filters").append("<div style='min-width:180px'></div>").children().last(), render_input: true });
		controls[df.fieldname] = control;
	}
	controls.from_date.set_value(frappe.datetime.add_days(frappe.datetime.get_today(), -60));
	controls.to_date.set_value(frappe.datetime.get_today());
	controls.document_status.set_value("All");
	controls.quotation_status.set_value("All");
	page.set_primary_action(__("Refresh Report"), () => load_matrix(page, controls));
	load_matrix(page, controls);
};

async function load_matrix(page, controls) {
	const result = await frappe.call({ method: "ccl_custom.setup.ccl_dashboard.get_competitor_matrix", args: { from_date: controls.from_date.get_value(), to_date: controls.to_date.get_value(), customer: controls.customer.get_value(), quotation: controls.quotation.get_value(), document_status: controls.document_status.get_value(), quotation_status: controls.quotation_status.get_value() } });
	const rows = result.message || [];
	const competitors = [...new Set(rows.map(row => row.competitor).filter(Boolean))];
	const items = [...new Map(rows.map(row => [`${row.quotation}|${row.item_code}|${row.item_idx}`, row])).values()];
	const headingStyle = "text-align:center;vertical-align:middle;padding:12px 8px";
	let html = `<table class="table table-bordered" style="table-layout:fixed;min-width:900px;background:#fff"><colgroup><col style="width:280px"><col style="width:105px">${competitors.map(() => '<col style="width:105px">').join("")}</colgroup><thead><tr style="background:#263e56;color:#fff"><th style="${headingStyle}">${__("Item")}</th><th style="${headingStyle};background:#1d4ed8">${__("Our Rate")}</th>${competitors.map(name => `<th style="${headingStyle}">${frappe.utils.escape_html(name)}</th>`).join("")}</tr></thead><tbody>`;
	const customers = [...new Set(items.map(row => row.customer || __("No Customer")))];
	for (const customer of customers) {
		html += `<tr style="background:#e6eef5"><th colspan="${competitors.length + 2}" style="padding:12px;color:#203b52">${frappe.utils.escape_html(customer)}</th></tr>`;
		const customerItems = items.filter(row => (row.customer || __("No Customer")) === customer);
		const quotations = [...new Set(customerItems.map(row => row.quotation))];
		for (const quotation of quotations) {
			const quoteItems = customerItems.filter(row => row.quotation === quotation);
			html += `<tr style="background:#f1f5f9"><th colspan="${competitors.length + 2}" style="padding:9px 18px"><a href="/app/quotation/${encodeURIComponent(quotation)}">${frappe.utils.escape_html(quotation)}</a> <small style="color:#64748b">${frappe.utils.escape_html(quoteItems[0].transaction_date || "")}</small></th></tr>`;
			for (const item of quoteItems) {
				const match = rows.filter(row => row.quotation === item.quotation && row.item_idx === item.item_idx);
				const prices = match.filter(row => row.response_status === "Quoted" && row.competitor_rate != null).map(row => Number(row.competitor_rate));
				const min = Math.min(Number(item.our_rate) || 0, ...prices);
				html += `<tr><td style="padding-left:38px">${frappe.utils.escape_html(item.item_name || item.item_code)}</td><td style="background:#e8f1fb;color:${Number(item.our_rate) === min ? "#16803c" : prices.some(price => price < Number(item.our_rate)) ? "#c0392b" : "#1d4ed8"};font-weight:700">${format_currency(item.our_rate, item.currency)}</td>`;
				for (const competitor of competitors) {
					const row = match.find(entry => entry.competitor === competitor);
					const quoted = row?.response_status === "Quoted" && row.competitor_rate != null;
					const winner = quoted && Number(row.competitor_rate) === min;
					html += `<td style="background:#fff;color:${winner ? "#16803c" : "#334155"};font-weight:${winner ? "700" : "400"}">${quoted ? format_currency(row.competitor_rate, item.currency) : frappe.utils.escape_html(row?.response_status || "—")}</td>`;
				}
				html += "</tr>";
			}
		}
	}
	html += "</tbody></table>";
	page.main.find(".ccl-matrix").html(rows.length ? html : `<p class="text-muted">${__("No competitor rate rows found for these filters.")}</p>`);
}
