"""Tests for ReportService (reports.py), using mocks instead of a real database."""
import unittest
from unittest.mock import Mock

from models import Concert, Workshop
from repositories import EventRepository, RegistrationRepository
from reports import ReportService


class ReportServiceTests(unittest.TestCase):
    def setUp(self):
        self.event_repo = Mock(spec=EventRepository)
        self.registration_repo = Mock(spec=RegistrationRepository)
        self.service = ReportService(self.event_repo, self.registration_repo)

    def test_summary_row_has_seats_left_and_revenue(self):
        self.event_repo.list_all.return_value = [Workshop("Lab", "2026-12-20", 30, 200.0, event_id=1)]
        self.registration_repo.count_for_event.return_value = 4
        self.registration_repo.total_fees_for_event.return_value = 720.0

        rows = self.service.event_summaries()

        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["seats_left"], 26)
        self.assertEqual(rows[0]["revenue"], 720.0)
        self.assertEqual(rows[0]["kind"], "workshop")

    def test_no_events_gives_empty_report(self):
        self.event_repo.list_all.return_value = []
        rows = self.service.event_summaries()
        self.assertEqual(rows, [])
        self.assertEqual(self.service.totals(rows), {"events": 0, "registrations": 0, "revenue": 0})

    def test_totals_add_up_all_events(self):
        self.event_repo.list_all.return_value = [
            Workshop("Lab", "2026-12-20", 30, 200.0, event_id=1),
            Concert("Show", "2026-12-25", 300, 500.0, event_id=2),
        ]
        self.registration_repo.count_for_event.side_effect = [3, 10]
        self.registration_repo.total_fees_for_event.side_effect = [600.0, 5000.0]

        rows = self.service.event_summaries()
        totals = self.service.totals(rows)

        self.assertEqual(totals["events"], 2)
        self.assertEqual(totals["registrations"], 13)
        self.assertEqual(totals["revenue"], 5600.0)


if __name__ == "__main__":
    unittest.main()
