"""Tests for the Factory pattern (factory.py)."""
import unittest

from factory import EventFactory
from models import Concert, Seminar, Workshop


class EventFactoryTests(unittest.TestCase):
    def test_creates_the_right_class_for_each_kind(self):
        self.assertIsInstance(EventFactory.create("seminar", "Talk", "2026-12-20"), Seminar)
        self.assertIsInstance(EventFactory.create("workshop", "Lab", "2026-12-20"), Workshop)
        self.assertIsInstance(EventFactory.create("concert", "Show", "2026-12-20"), Concert)

    def test_kind_is_not_case_sensitive(self):
        self.assertIsInstance(EventFactory.create("  WorkShop ", "Lab", "2026-12-20"), Workshop)

    def test_uses_default_capacity_and_fee_for_the_kind(self):
        workshop = EventFactory.create("workshop", "Lab", "2026-12-20")
        self.assertEqual(workshop.capacity, 30)
        self.assertEqual(workshop.base_fee, 200.0)

    def test_given_values_replace_the_defaults(self):
        workshop = EventFactory.create("workshop", "Lab", "2026-12-20", capacity=10, base_fee=50.0)
        self.assertEqual(workshop.capacity, 10)
        self.assertEqual(workshop.base_fee, 50.0)

    def test_zero_is_a_real_value_not_a_missing_one(self):
        free_workshop = EventFactory.create("workshop", "Free Lab", "2026-12-20", base_fee=0)
        self.assertEqual(free_workshop.base_fee, 0)

    def test_unknown_kind_is_rejected(self):
        with self.assertRaises(ValueError):
            EventFactory.create("picnic", "Lunch", "2026-12-20")

    def test_lists_available_kinds(self):
        self.assertEqual(EventFactory.available_kinds(), ["seminar", "workshop", "concert"])


if __name__ == "__main__":
    unittest.main()
