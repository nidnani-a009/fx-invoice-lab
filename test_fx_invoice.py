from decimal import Decimal
from unittest import TestCase

from fx_invoice import compare


class ComparisonTests(TestCase):
    def test_india_uae_case(self):
        result = compare(*map(Decimal, ("100000", "88.44", "8870000", "15000", "4000", "93")))
        self.assertEqual(result["hedged"], Decimal("8859000"))
        self.assertEqual(result["fixed"], Decimal("8874000"))
        self.assertEqual(result["unhedged"], Decimal("9315000"))
        self.assertEqual(result["fixed_less_hedged"], Decimal("15000"))
        self.assertEqual(result["break_even_forward"], Decimal("88.59"))

    def test_equal_cost_and_no_spot_scenario(self):
        result = compare(Decimal(100), Decimal("1.25"), Decimal(125),
                         Decimal(5), Decimal(5), None)
        self.assertEqual(result["fixed_less_hedged"], Decimal(0))
        self.assertEqual(result["break_even_forward"], Decimal("1.25"))
        self.assertIsNone(result["unhedged"])

    def test_no_positive_break_even(self):
        result = compare(Decimal(100), Decimal(1), Decimal(25),
                         Decimal(35), Decimal(0), None)
        self.assertLess(result["break_even_forward"], 0)
