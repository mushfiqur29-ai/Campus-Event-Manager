"""Tests for CampusEventFacade (services.py).

All outside things (database repositories and the notifier) are replaced with MOCKS,
so these tests are fast and never touch a real database or send a real message.
Mock(spec=SomeClass) makes a fake object that only allows the real class's methods.
"""
import unittest
from datetime import date, timedelta
from unittest.mock import Mock

from models import Student, Workshop
from notifier import Notifier
from repositories import EventRepository, RegistrationRepository, StudentRepository
from services import CampusEventFacade

TODAY = date(2026, 12, 1)  # a fixed "today" so the tests give the same result every day


class FacadeTestCase(unittest.TestCase):
    """Common setup: a facade built from mocks."""

    def setUp(self):
        self.student_repo = Mock(spec=StudentRepository)
        self.event_repo = Mock(spec=EventRepository)
        self.registration_repo = Mock(spec=RegistrationRepository)
        self.notifier = Mock(spec=Notifier)

        # Safe defaults: no student with that email, nobody registered yet
        self.student_repo.find_by_email.return_value = None
        self.registration_repo.find.return_value = None
        self.registration_repo.count_for_event.return_value = 0

        self.facade = CampusEventFacade(
            self.student_repo, self.event_repo, self.registration_repo, self.notifier, today_func=lambda: TODAY
        )

    def make_event(self, days_from_today, capacity=30, fee=200.0):
        event_date = (TODAY + timedelta(days=days_from_today)).isoformat()
        return Workshop("Python Workshop", event_date, capacity, fee, event_id=1)


class AddStudentTests(FacadeTestCase):
    def test_adds_a_valid_student(self):
        self.student_repo.add.side_effect = lambda student: student  # return what it was given
        student = self.facade.add_student("  Asha Rahman ", "ASHA@Example.com", True)
        self.assertEqual(student.name, "Asha Rahman")
        self.assertEqual(student.email, "asha@example.com")
        self.assertTrue(student.is_member)
        self.student_repo.add.assert_called_once()

    def test_rejects_empty_name(self):
        with self.assertRaises(ValueError):
            self.facade.add_student("   ", "asha@example.com")
        self.student_repo.add.assert_not_called()

    def test_rejects_bad_email(self):
        for bad_email in ["asha", "asha@", "asha@example"]:
            with self.assertRaises(ValueError):
                self.facade.add_student("Asha", bad_email)

    def test_rejects_duplicate_email(self):
        self.student_repo.find_by_email.return_value = Student("Old", "asha@example.com", False, 5)
        with self.assertRaises(ValueError):
            self.facade.add_student("Asha", "asha@example.com")
        self.student_repo.add.assert_not_called()

    def test_lists_students_from_repository(self):
        self.student_repo.list_all.return_value = ["a", "b"]
        self.assertEqual(self.facade.list_students(), ["a", "b"])


class CreateEventTests(FacadeTestCase):
    def setUp(self):
        super().setUp()
        self.event_repo.add.side_effect = lambda event: event

    def test_creates_workshop_with_default_values(self):
        event = self.facade.create_event("workshop", "Python Workshop", "2026-12-20")
        self.assertEqual(event.capacity, 30)
        self.assertEqual(event.base_fee, 200.0)
        self.event_repo.add.assert_called_once()

    def test_event_today_is_allowed(self):
        self.facade.create_event("seminar", "Talk", TODAY.isoformat())
        self.event_repo.add.assert_called_once()

    def test_rejects_date_in_the_past(self):
        with self.assertRaises(ValueError):
            self.facade.create_event("workshop", "Old", "2026-11-30")

    def test_rejects_wrongly_written_date(self):
        with self.assertRaises(ValueError):
            self.facade.create_event("workshop", "Lab", "20-12-2026")

    def test_rejects_empty_title(self):
        with self.assertRaises(ValueError):
            self.facade.create_event("workshop", "  ", "2026-12-20")

    def test_rejects_unknown_kind(self):
        with self.assertRaises(ValueError):
            self.facade.create_event("picnic", "Lunch", "2026-12-20")

    def test_rejects_zero_capacity(self):
        with self.assertRaises(ValueError):
            self.facade.create_event("workshop", "Lab", "2026-12-20", capacity=0)

    def test_rejects_negative_fee(self):
        with self.assertRaises(ValueError):
            self.facade.create_event("workshop", "Lab", "2026-12-20", base_fee=-5)
        self.event_repo.add.assert_not_called()

    def test_lists_events_from_repository(self):
        self.event_repo.list_all.return_value = ["x"]
        self.assertEqual(self.facade.list_events(), ["x"])


class RegisterStudentTests(FacadeTestCase):
    def setUp(self):
        super().setUp()
        self.student = Student("Asha Rahman", "asha@example.com", False, 1)
        self.student_repo.get.return_value = self.student

    def use_event(self, days_from_today, capacity=30, fee=200.0):
        self.event_repo.get.return_value = self.make_event(days_from_today, capacity, fee)

    def test_regular_student_close_to_event_pays_full_fee(self):
        self.use_event(days_from_today=3)
        result = self.facade.register_student(1, 1)
        self.assertEqual(result.fee_paid, 200.0)
        self.registration_repo.add.assert_called_once_with(1, 1, 200.0, "2026-12-01")

    def test_confirmation_is_sent_to_the_student(self):
        self.use_event(days_from_today=3)
        self.facade.register_student(1, 1)
        self.notifier.send.assert_called_once()
        self.assertEqual(self.notifier.send.call_args[0][0], "asha@example.com")

    def test_member_gets_20_percent_off(self):
        self.student.is_member = True
        self.use_event(days_from_today=3)
        self.assertEqual(self.facade.register_student(1, 1).fee_paid, 160.0)

    def test_early_bird_gets_10_percent_off(self):
        self.use_event(days_from_today=10)
        result = self.facade.register_student(1, 1)
        self.assertEqual(result.fee_paid, 180.0)
        self.assertIn("Early bird", result.discount_name)

    def test_member_discount_beats_early_bird(self):
        self.student.is_member = True
        self.use_event(days_from_today=10)
        self.assertEqual(self.facade.register_student(1, 1).fee_paid, 160.0)

    def test_unknown_student_is_rejected(self):
        self.student_repo.get.return_value = None
        with self.assertRaises(ValueError):
            self.facade.register_student(99, 1)

    def test_unknown_event_is_rejected(self):
        self.event_repo.get.return_value = None
        with self.assertRaises(ValueError):
            self.facade.register_student(1, 99)

    def test_past_event_is_rejected(self):
        self.use_event(days_from_today=-1)
        with self.assertRaises(ValueError):
            self.facade.register_student(1, 1)

    def test_double_registration_is_rejected(self):
        self.use_event(days_from_today=3)
        self.registration_repo.find.return_value = {"student_id": 1, "event_id": 1}
        with self.assertRaises(ValueError):
            self.facade.register_student(1, 1)
        self.registration_repo.add.assert_not_called()

    def test_full_event_is_rejected(self):
        self.use_event(days_from_today=3, capacity=30)
        self.registration_repo.count_for_event.return_value = 30
        with self.assertRaises(ValueError):
            self.facade.register_student(1, 1)
        self.registration_repo.add.assert_not_called()

    def test_registration_still_works_if_the_notifier_breaks(self):
        self.use_event(days_from_today=3)
        self.notifier.send.side_effect = Exception("mail server is down")  # simulate a network failure
        result = self.facade.register_student(1, 1)
        self.assertEqual(result.fee_paid, 200.0)
        self.registration_repo.add.assert_called_once()


class CancelRegistrationTests(FacadeTestCase):
    def test_cancel_removes_registration_and_notifies(self):
        self.registration_repo.delete.return_value = True
        self.student_repo.get.return_value = Student("Asha", "asha@example.com", False, 1)
        self.event_repo.get.return_value = self.make_event(5)
        self.facade.cancel_registration(1, 1)
        self.registration_repo.delete.assert_called_once_with(1, 1)
        self.notifier.send.assert_called_once()

    def test_cancel_of_missing_registration_is_rejected(self):
        self.registration_repo.delete.return_value = False
        with self.assertRaises(ValueError):
            self.facade.cancel_registration(1, 1)
        self.notifier.send.assert_not_called()

    def test_lists_registrations_from_repository(self):
        self.registration_repo.list_all.return_value = [{"x": 1}]
        self.assertEqual(self.facade.list_registrations(), [{"x": 1}])


class NotificationAndReportTests(FacadeTestCase):
    def test_lists_notifications_from_notifier(self):
        self.notifier.read_all.return_value = ["message one"]
        self.assertEqual(self.facade.list_notifications(), ["message one"])

    def test_get_report_returns_rows_and_totals(self):
        self.event_repo.list_all.return_value = [self.make_event(5, capacity=30)]
        self.registration_repo.count_for_event.return_value = 2
        self.registration_repo.total_fees_for_event.return_value = 360.0
        rows, totals = self.facade.get_report()
        self.assertEqual(rows[0]["registered"], 2)
        self.assertEqual(totals["revenue"], 360.0)


if __name__ == "__main__":
    unittest.main()
