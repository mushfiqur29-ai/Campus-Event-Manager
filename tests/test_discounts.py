"""Tests for the Strategy pattern (discounts.py)."""
import unittest

from discounts import EarlyBirdDiscount, MemberDiscount, NoDiscount, DiscountStrategy, choose_discount


class DiscountTests(unittest.TestCase):
    def test_no_discount_keeps_the_fee(self):
        self.assertEqual(NoDiscount().calculate_fee(200.0), 200.0)

    def test_member_discount_is_20_percent(self):
        self.assertEqual(MemberDiscount().calculate_fee(200.0), 160.0)

    def test_early_bird_discount_is_10_percent(self):
        self.assertEqual(EarlyBirdDiscount().calculate_fee(200.0), 180.0)

    def test_free_event_stays_free(self):
        self.assertEqual(MemberDiscount().calculate_fee(0.0), 0.0)

    def test_base_class_must_be_extended(self):
        with self.assertRaises(NotImplementedError):
            DiscountStrategy().calculate_fee(100.0)


class ChooseDiscountTests(unittest.TestCase):
    def test_member_gets_member_discount(self):
        self.assertIsInstance(choose_discount(True, 3), MemberDiscount)

    def test_member_wins_over_early_bird(self):
        self.assertIsInstance(choose_discount(True, 30), MemberDiscount)

    def test_non_member_far_from_event_gets_early_bird(self):
        self.assertIsInstance(choose_discount(False, 7), EarlyBirdDiscount)

    def test_non_member_close_to_event_pays_full_price(self):
        self.assertIsInstance(choose_discount(False, 6), NoDiscount)


if __name__ == "__main__":
    unittest.main()
