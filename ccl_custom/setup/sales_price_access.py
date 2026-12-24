"""Field-level access controls for prices on Sales Orders and Delivery Notes."""

import frappe
from frappe.custom.doctype.custom_field.custom_field import create_custom_fields
from frappe.permissions import add_permission, update_permission_property

ROLE = "CCL Sales Price Viewer"
TARGET_EMAIL = "zeeshansadiq1280@gmail.com"

PRICE_FIELDS = {
	"Sales Order": [
		"base_discount_amount",
		"base_grand_total",
		"base_in_words",
		"base_net_total",
		"base_rounded_total",
		"base_total_taxes_and_charges",
		"base_total",
		"additional_discount_percentage",
		"advance_paid",
		"amount_eligible_for_commission",
		"discount_amount",
		"grand_total",
		"in_words",
		"item_wise_tax_details",
		"loyalty_amount",
		"net_total",
		"other_charges_calculation",
		"rounded_total",
		"sec_tax_breakup",
		"taxes_section",
		"total",
		"total_commission",
		"total_taxes_and_charges",
		"totals_section",
		"base_totals_section",
		"taxes",
	],
	"Sales Order Item": [
		"base_amount",
		"base_price_list_rate",
		"base_rate",
		"base_rate_with_margin",
		"base_net_amount",
		"base_net_rate",
		"billed_amt",
		"blanket_order_rate",
		"discount_amount",
		"discount_percentage",
		"distributed_discount_amount",
		"gross_profit",
		"incoming_rate",
		"item_tax_rate",
		"mapped_additional_discount_amount",
		"amount",
		"net_amount",
		"net_rate",
		"price_list_rate",
		"rate",
		"rate_with_margin",
		"stock_uom_rate",
		"valuation_rate",
		"margin_rate_or_amount",
	],
	"Delivery Note": [
		"base_discount_amount",
		"base_grand_total",
		"base_in_words",
		"base_net_total",
		"base_rounded_total",
		"base_total_taxes_and_charges",
		"base_total",
		"additional_discount_percentage",
		"amount_eligible_for_commission",
		"discount_amount",
		"grand_total",
		"in_words",
		"item_wise_tax_details",
		"net_total",
		"other_charges_calculation",
		"rounded_total",
		"sec_tax_breakup",
		"taxes_section",
		"total",
		"total_commission",
		"total_taxes_and_charges",
		"totals_section",
		"base_totals_section",
		"taxes",
	],
	"Delivery Note Item": [
		"base_amount",
		"base_price_list_rate",
		"base_rate",
		"base_rate_with_margin",
		"base_net_amount",
		"base_net_rate",
		"billed_amt",
		"discount_amount",
		"discount_percentage",
		"distributed_discount_amount",
		"incoming_rate",
		"item_tax_rate",
		"mapped_additional_discount_amount",
		"amount",
		"net_amount",
		"net_rate",
		"price_list_rate",
		"rate",
		"rate_with_margin",
		"stock_uom_rate",
		"margin_rate_or_amount",
	],
}


def setup_sales_price_access():
	"""Install the opt-in role and protect price fields on sales documents."""
	_create_role()
	seed_user_access = not frappe.db.exists(
		"Custom Field", {"dt": "User", "fieldname": "ccl_can_view_sales_prices"}
	)
	create_custom_fields(
		{
			"User": [
				{
					"fieldname": "ccl_can_view_sales_prices",
					"label": "Can View Sales Prices",
					"fieldtype": "Check",
					"default": "1",
					"insert_after": "user_type",
					"description": "Controls visibility of rates, discounts, taxes, and totals on Sales Orders and Delivery Notes.",
				},
			]
		}
	)

	for doctype, fields in PRICE_FIELDS.items():
		for fieldname in fields:
			if frappe.get_meta(doctype).has_field(fieldname):
				_set_field_permlevel(doctype, fieldname)
	for doctype in ("Sales Order", "Delivery Note"):
		_setup_role_permission(doctype)

	frappe.clear_cache()
	_sync_existing_users(seed_user_access=seed_user_access)


def _set_field_permlevel(doctype, fieldname):
	filters = {
		"doc_type": doctype,
		"doctype_or_field": "DocField",
		"field_name": fieldname,
		"property": "permlevel",
	}
	setter_name = frappe.db.get_value("Property Setter", filters, "name")
	if setter_name:
		setter = frappe.get_doc("Property Setter", setter_name)
		if setter.value != "1":
			setter.value = "1"
			setter.property_type = "Int"
			setter.save(ignore_permissions=True)
		return

	frappe.make_property_setter(
		{
			"doctype": doctype,
			"doctype_or_field": "DocField",
			"fieldname": fieldname,
			"property": "permlevel",
			"value": 1,
			"property_type": "Int",
		},
		is_system_generated=True,
	)


def _create_role():
	if not frappe.db.exists("Role", ROLE):
		frappe.get_doc(
			{"doctype": "Role", "role_name": ROLE, "desk_access": 0, "is_custom": 1}
		).insert(ignore_permissions=True)


def _setup_role_permission(doctype):
	if not frappe.db.exists("Custom DocPerm", {"parent": doctype, "role": ROLE, "permlevel": 1}):
		add_permission(doctype, ROLE, permlevel=1, ptype="read")
	update_permission_property(doctype, ROLE, 1, "read", 1)
	update_permission_property(doctype, ROLE, 1, "write", 1)


def sync_sales_price_role(doc, method=None):
	"""Make the saved User checkbox the source of truth for the viewer role."""
	if doc.doctype != "User" or doc.name in ("Administrator", "Guest"):
		return

	can_view = (
		doc.user_type == "System User"
		and doc.enabled
		and bool(doc.get("ccl_can_view_sales_prices"))
	)
	role_row = frappe.db.get_value(
		"Has Role",
		{
			"parent": doc.name,
			"parenttype": "User",
			"parentfield": "roles",
			"role": ROLE,
		},
		"name",
	)

	if can_view and not role_row:
		frappe.get_doc(
			{
				"doctype": "Has Role",
				"parent": doc.name,
				"parenttype": "User",
				"parentfield": "roles",
				"role": ROLE,
			}
		).insert(ignore_permissions=True)
	elif not can_view and role_row:
		frappe.delete_doc("Has Role", role_row, ignore_permissions=True, force=True)

	frappe.clear_cache(user=doc.name)


@frappe.whitelist()
def get_number_card_result(doc, filters, to_date=None):
	"""Avoid errors and hide values when a Number Card aggregates a protected field."""
	card = frappe._dict(frappe.parse_json(doc))
	if not _can_read_number_card_aggregate(card, frappe.session.user):
		return None

	from frappe.desk.doctype.number_card.number_card import get_result

	return get_result(doc, filters, to_date)


@frappe.whitelist()
def get_number_card_percentage_difference(doc, filters, result=None):
	"""Do not calculate historical values for an inaccessible Number Card field."""
	card = frappe._dict(frappe.parse_json(doc))
	if not _can_read_number_card_aggregate(card, frappe.session.user):
		return None

	from frappe.desk.doctype.number_card.number_card import get_percentage_difference, get_result

	if result is None:
		result = get_result(doc, filters)

	return get_percentage_difference(doc, filters, result)


def _can_read_number_card_aggregate(card, user):
	if user == "Administrator":
		return True

	if card.get("type") != "Document Type" or card.get("function") == "Count":
		return True

	doctype = card.get("document_type")
	fieldname = card.get("aggregate_function_based_on")
	if not doctype or not fieldname:
		return True

	meta = frappe.get_meta(doctype)
	field = meta.get_field(fieldname)
	if not field or not field.permlevel:
		return True

	parenttype = card.get("parent_document_type") if meta.istable else None
	accessible_levels = meta.get_permlevel_access("read", parenttype=parenttype, user=user)
	return field.permlevel in accessible_levels


def _sync_existing_users(seed_user_access=False):
	users = frappe.get_all(
		"User",
		filters={"user_type": "System User", "enabled": 1},
		pluck="name",
	)
	for user_name in users:
		if seed_user_access:
			email = frappe.db.get_value("User", user_name, "email") or ""
			can_view = email.lower() != TARGET_EMAIL
			frappe.db.set_value(
				"User", user_name, "ccl_can_view_sales_prices", int(can_view), update_modified=False
			)
		else:
			can_view = bool(
				frappe.db.get_value("User", user_name, "ccl_can_view_sales_prices")
			)
		role_row = frappe.db.get_value(
			"Has Role", {"parent": user_name, "parenttype": "User", "parentfield": "roles", "role": ROLE}, "name"
		)
		if can_view:
			if not role_row:
				frappe.get_doc(
					{
						"doctype": "Has Role",
						"parent": user_name,
						"parenttype": "User",
						"parentfield": "roles",
						"role": ROLE,
					}
				).insert(ignore_permissions=True)
		elif role_row:
			frappe.delete_doc("Has Role", role_row, ignore_permissions=True, force=True)
		frappe.clear_cache(user=user_name)
