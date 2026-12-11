from decimal import Decimal
from io import StringIO
from unittest import TestCase

from fx_invoice_batch import results


class BatchTests(TestCase):
    def test_comparison_and_metadata(self):
        sample = StringIO(
            "quote,foreign_amount,forward_rate,fixed_invoice,forward_fee\n"
            "example,100000,88.44,8870000,15000\n"
        )
        headers, rows = results(sample)
        self.assertEqual(headers[0], "quote")
        self.assertEqual(rows[0]["quote"], "example")
        self.assertEqual(rows[0]["hedged"], Decimal("8859000"))
        self.assertEqual(rows[0]["fixed_less_hedged"], Decimal("11000"))
        self.assertIsNone(rows[0]["unhedged"])

    def test_invalid_row_reports_line(self):
        sample = StringIO("foreign_amount,forward_rate,fixed_invoice\n0,88.44,8870000\n")
        with self.assertRaisesRegex(ValueError, "CSV line 2"):
            results(sample)

    def test_missing_required_header(self):
        with self.assertRaisesRegex(ValueError, "missing required columns: forward_rate"):
            results(StringIO("foreign_amount,fixed_invoice\n100,120\n"))

    def test_extra_columns_in_row_are_rejected(self):
        sample = StringIO("foreign_amount,forward_rate,fixed_invoice\n100,1,120,99\n")
        with self.assertRaisesRegex(ValueError, "different number of fields"):
            results(sample)
