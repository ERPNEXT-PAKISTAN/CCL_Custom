from unittest import TestCase
from unittest.mock import patch

import frappe

from erpnext.accounts import general_ledger


class TestDebitCreditRounding(TestCase):
	def test_allowance_respects_currency_precision(self):
		self.assertEqual(general_ledger.get_debit_credit_allowance("Purchase Receipt", 0), 1)
		self.assertEqual(general_ledger.get_debit_credit_allowance("Purchase Receipt", 2), 0.5)
		for voucher_type in ("Journal Entry", "Payment Entry"):
			self.assertEqual(general_ledger.get_debit_credit_allowance(voucher_type, 2), 0.05)

	def test_whole_unit_rounding_and_larger_difference(self):
		for stock_debit, expected_rounding in ((20549.32, 1), (20550.68, -1), (20548, None)):
			with self.subTest(stock_debit=stock_debit):
				entries = [
					frappe._dict(
						company="Test Company",
						voucher_type="Purchase Receipt",
						voucher_no="Test Receipt",
						posting_date="2026-01-01",
						remarks="Test",
						account=account,
						debit=debit,
						credit=credit,
						debit_in_transaction_currency=debit,
						credit_in_transaction_currency=credit,
					)
					for account, debit, credit in (("Stock", stock_debit, 0), ("Received", 0, 20550))
				]
				with (
					patch.object(frappe, "get_system_settings", return_value="Commercial Rounding"),
					patch.object(frappe, "get_meta"),
					patch.object(frappe, "get_cached_value", return_value="PKR"),
					patch.object(general_ledger, "get_field_precision", return_value=0),
					patch.object(general_ledger, "get_transaction_currency_precision", return_value=0),
					patch.object(
						general_ledger,
						"get_round_off_account_and_cost_center",
						return_value=("Round Off", "Main", None),
					),
					patch.object(general_ledger, "update_accounting_dimensions"),
					patch.object(
						general_ledger, "raise_debit_credit_not_equal_error", side_effect=ValueError
					),
				):
					if expected_rounding is None:
						with self.assertRaises(ValueError):
							general_ledger.process_debit_credit_difference(entries)
					else:
						general_ledger.process_debit_credit_difference(entries)
						self.assertEqual(entries[-1].account, "Round Off")
						self.assertEqual(entries[-1].debit - entries[-1].credit, expected_rounding)
						self.assertEqual(sum(entry.debit - entry.credit for entry in entries), 0)
