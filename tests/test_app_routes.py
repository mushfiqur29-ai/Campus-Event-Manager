"""Tests for the website routes using Flask's built-in test client (no browser needed).
The notifier is a mock and the database lives only in memory."""
import unittest
from datetime import date, timedelta
from unittest.mock import Mock

from app import create_app
from notifier import Notifier


class RouteTests(unittest.TestCase):
    def setUp(self):
        self.notifier = Mock(spec=Notifier)
        self.notifier.read_all.return_value = []
        app = create_app(db_path=":memory:", notifier=self.notifier)
        self.client = app.test_client()

    def post(self, url, data):
        return self.client.post(url, data=data, follow_redirects=True)

    def add_student(self, name="Asha Rahman", email="asha@example.com", member=False):
        data = {"name": name, "email": email}
        if member:
            data["is_member"] = "on"
        return self.post("/students", data)

    def add_event(self, title="Python Workshop", days=10):
        event_date = (date.today() + timedelta(days=days)).isoformat()
        return self.post(
            "/events", {"kind": "workshop", "title": title, "event_date": event_date, "capacity": "", "base_fee": ""}
        )

    def test_every_page_loads(self):
        for url in ["/", "/students", "/events", "/registrations", "/reports", "/notifications"]:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_adding_a_student_shows_it_in_the_list(self):
        response = self.add_student()
        self.assertIn(b"Student added.", response.data)
        self.assertIn(b"Asha Rahman", response.data)

    def test_bad_email_shows_an_error(self):
        response = self.add_student(email="not-an-email")
        self.assertIn(b"valid email", response.data)

    def test_adding_an_event_shows_it_in_the_list(self):
        response = self.add_event()
        self.assertIn(b"Event created.", response.data)
        self.assertIn(b"Python Workshop", response.data)

    def test_event_with_text_instead_of_number_shows_an_error(self):
        response = self.post(
            "/events", {"kind": "workshop", "title": "Lab", "event_date": "2099-01-01", "capacity": "many", "base_fee": ""}
        )
        self.assertIn(b"must be numbers", response.data)

    def test_full_flow_register_report_and_cancel(self):
        self.add_student(member=True)
        self.add_event(days=10)

        response = self.post("/registrations", {"student_id": "1", "event_id": "1"})
        self.assertIn(b"Registration successful", response.data)
        self.assertIn(b"160.00", response.data)  # member price: 200 - 20%
        self.notifier.send.assert_called_once()

        report = self.client.get("/reports")
        self.assertIn(b"Python Workshop", report.data)
        self.assertIn(b"Registrations: 1", report.data)

        cancelled = self.post("/registrations/cancel", {"student_id": "1", "event_id": "1"})
        self.assertIn(b"Registration cancelled.", cancelled.data)

    def test_registering_twice_shows_an_error(self):
        self.add_student()
        self.add_event()
        self.post("/registrations", {"student_id": "1", "event_id": "1"})
        response = self.post("/registrations", {"student_id": "1", "event_id": "1"})
        self.assertIn(b"already registered", response.data)

    def test_registering_with_nothing_chosen_shows_an_error(self):
        response = self.post("/registrations", {})
        self.assertIn(b"choose both", response.data)

    def test_cancelling_a_missing_registration_shows_an_error(self):
        response = self.post("/registrations/cancel", {"student_id": "1", "event_id": "1"})
        self.assertIn(b"Registration not found", response.data)

    def test_notifications_page_shows_messages(self):
        self.notifier.read_all.return_value = ["[2026-12-01 10:00] To: a@example.com | Hello | Hi"]
        response = self.client.get("/notifications")
        self.assertIn(b"To: a@example.com", response.data)


if __name__ == "__main__":
    unittest.main()
