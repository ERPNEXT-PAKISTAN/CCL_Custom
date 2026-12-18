"""Runtime overrides for narrow company customizations to upstream apps."""

from functools import wraps


def install_erpnext_overrides():
	"""Use the CCL rounding allowance without maintaining an ERPNext fork."""
	from erpnext.accounts import general_ledger

	original = general_ledger.get_debit_credit_allowance
	if getattr(original, "_ccl_custom_override", False):
		return

	@wraps(original)
	def get_debit_credit_allowance(voucher_type, precision):
		if voucher_type in ("Journal Entry", "Payment Entry"):
			return original(voucher_type, precision)
		return max(0.5, 1.0 / (10**precision))

	get_debit_credit_allowance._ccl_custom_override = True
	general_ledger.get_debit_credit_allowance = get_debit_credit_allowance
