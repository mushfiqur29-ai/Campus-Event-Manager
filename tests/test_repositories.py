"""Tests for the SQL repositories (repositories.py) using a temporary in-memory SQLite database."""
import os
import tempfile
import unittest

from database import get_connection
from models import Student, Workshop
from repositories import EventRepository, RegistrationRepository, StudentRepository


class RepositoryTestCase(unittest.TestCase):
    def setUp(self):
        self.connection = get_connection(":memory:")  # a fresh empty database for every test
        self.students = StudentRepository(self.connection)
        self.events = EventRepository(self.connection)
        self.registrations = RegistrationRepository(self.connection)

    def tearDown(self):
        self.connection.close()

    def add_sample_student(self, email="asha@example.com"):
        return self.students.add(Student("Asha", email, True))

    def add_sample_event(self, title="Lab", event_date="2026-12-20"):
        return self.events.add(Workshop(title, event_date))


class StudentRepositoryTests(RepositoryTestCase):
    def test_add_gives_the_student_an_id(self):
        self.assertIsNotNone(self.add_sample_student().id)

    def test_get_returns_saved_student(self):
        saved = self.add_sample_student()
        found = self.students.get(saved.id)
        self.assertEqual(found.name, "Asha")
        self.assertTrue(found.is_member)

    def test_get_unknown_id_returns_none(self):
        self.assertIsNone(self.students.get(999))

    def test_find_by_email(self):
        self.add_sample_student()
        self.assertIsNotNone(self.students.find_by_email("asha@example.com"))
        self.assertIsNone(self.students.find_by_email("nobody@example.com"))

    def test_list_is_sorted_by_name(self):
        self.students.add(Student("Zara", "z@example.com"))
        self.students.add(Student("Amina", "a@example.com"))
        self.assertEqual([s.name for s in self.students.list_all()], ["Amina", "Zara"])


class EventRepositoryTests(RepositoryTestCase):
    def test_saved_event_comes_back_as_the_right_class(self):
        saved = self.add_sample_event()
        found = self.events.get(saved.id)
        self.assertIsInstance(found, Workshop)
        self.assertEqual(found.capacity, 30)

    def test_get_unknown_id_returns_none(self):
        self.assertIsNone(self.events.get(999))

    def test_list_is_sorted_by_date(self):
        self.add_sample_event("Later", "2026-12-30")
        self.add_sample_event("Sooner", "2026-12-10")
        self.assertEqual([e.title for e in self.events.list_all()], ["Sooner", "Later"])


class RegistrationRepositoryTests(RepositoryTestCase):
    def setUp(self):
        super().setUp()
        self.student = self.add_sample_student()
        self.event = self.add_sample_event()

    def register(self, fee=160.0):
        self.registrations.add(self.student.id, self.event.id, fee, "2026-12-01")

    def test_add_then_find(self):
        self.register()
        found = self.registrations.find(self.student.id, self.event.id)
        self.assertEqual(found["fee_paid"], 160.0)
        self.assertIsNone(self.registrations.find(self.student.id, 999))

    def test_count_and_total_fees(self):
        other = self.add_sample_student("other@example.com")
        self.register(160.0)
        self.registrations.add(other.id, self.event.id, 200.0, "2026-12-02")
        self.assertEqual(self.registrations.count_for_event(self.event.id), 2)
        self.assertEqual(self.registrations.total_fees_for_event(self.event.id), 360.0)

    def test_total_fees_is_zero_with_no_registrations(self):
        self.assertEqual(self.registrations.total_fees_for_event(self.event.id), 0)

    def test_delete_removes_and_reports_result(self):
        self.register()
        self.assertTrue(self.registrations.delete(self.student.id, self.event.id))
        self.assertFalse(self.registrations.delete(self.student.id, self.event.id))
        self.assertEqual(self.registrations.count_for_event(self.event.id), 0)

    def test_list_all_includes_names(self):
        self.register()
        rows = self.registrations.list_all()
        self.assertEqual(rows[0]["student_name"], "Asha")
        self.assertEqual(rows[0]["event_title"], "Lab")


class PersistenceTests(unittest.TestCase):
    def test_data_is_still_there_after_closing_and_reopening_the_database(self):
        with tempfile.TemporaryDirectory() as folder:
            db_file = os.path.join(folder, "test.db")

            first = get_connection(db_file)
            StudentRepository(first).add(Student("Asha", "asha@example.com"))
            first.close()  # the program "stops" here

            second = get_connection(db_file)  # the program "starts again"
            names = [s.name for s in StudentRepository(second).list_all()]
            second.close()

            self.assertEqual(names, ["Asha"])


if __name__ == "__main__":
    unittest.main()
