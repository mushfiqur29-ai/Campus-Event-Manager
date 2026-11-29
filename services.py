"""PATTERN 3 - Facade (structural).

CampusEventFacade is the ONE class the website talks to. Behind it are the repositories,
the factory, the discount strategies, the notifier and the report service.
The website only calls simple methods like register_student(), and this class
coordinates the rest. It also holds the business rules (no double registration, etc).
"""
from datetime import date

from discounts import choose_discount
from factory import EventFactory
from models import Registration, Student
from reports import ReportService


class CampusEventFacade:
    def __init__(self, student_repo, event_repo, registration_repo, notifier, today_func=date.today):
        # The parts are passed in (not created here) so tests can give us mocks instead.
        self.student_repo = student_repo
        self.event_repo = event_repo
        self.registration_repo = registration_repo
        self.notifier = notifier
        self.today = today_func  # tests can pass a fixed date so results never change
        self.report_service = ReportService(event_repo, registration_repo)

    # ---------- Module 1: students ----------
    def add_student(self, name, email, is_member=False):
        name = name.strip()
        email = email.strip().lower()
        if not name:
            raise ValueError("Student name is required.")
        if "@" not in email or "." not in email.split("@")[-1]:
            raise ValueError("Please enter a valid email address.")
        if self.student_repo.find_by_email(email) is not None:
            raise ValueError("A student with this email already exists.")
        return self.student_repo.add(Student(name, email, is_member))

    def list_students(self):
        return self.student_repo.list_all()

    # ---------- Module 2: events ----------
    def create_event(self, kind, title, event_date, capacity=None, base_fee=None):
        title = title.strip()
        if not title:
            raise ValueError("Event title is required.")
        try:
            parsed_date = date.fromisoformat(event_date.strip())
        except ValueError:
            raise ValueError("Event date must look like YYYY-MM-DD, for example 2026-12-20.")
        if parsed_date < self.today():
            raise ValueError("Event date cannot be in the past.")

        event = EventFactory.create(kind, title, event_date.strip(), capacity, base_fee)
        if event.capacity < 1:
            raise ValueError("Capacity must be at least 1.")
        if event.base_fee < 0:
            raise ValueError("Fee cannot be negative.")
        return self.event_repo.add(event)

    def list_events(self):
        return self.event_repo.list_all()

    # ---------- Module 3: registrations ----------
    def register_student(self, student_id, event_id):
        student = self.student_repo.get(student_id)
        if student is None:
            raise ValueError("Student not found.")
        event = self.event_repo.get(event_id)
        if event is None:
            raise ValueError("Event not found.")

        today = self.today()
        days_until_event = (date.fromisoformat(event.event_date) - today).days
        if days_until_event < 0:
            raise ValueError("This event has already happened.")
        if self.registration_repo.find(student.id, event.id) is not None:
            raise ValueError("This student is already registered for this event.")
        if self.registration_repo.count_for_event(event.id) >= event.capacity:
            raise ValueError("This event is full.")

        # Strategy pattern: pick a discount rule, then ask it for the final fee
        discount = choose_discount(student.is_member, days_until_event)
        fee = discount.calculate_fee(event.base_fee)

        self.registration_repo.add(student.id, event.id, fee, today.isoformat())
        registration = Registration(student, event, fee, discount.name, today.isoformat())

        self._notify(
            student.email,
            "Registration confirmed",
            f"You are registered for {event.title} on {event.event_date}. Fee: {fee:.2f} Tk.",
        )
        return registration

    def cancel_registration(self, student_id, event_id):
        was_removed = self.registration_repo.delete(student_id, event_id)
        if not was_removed:
            raise ValueError("Registration not found.")
        student = self.student_repo.get(student_id)
        event = self.event_repo.get(event_id)
        if student is not None and event is not None:
            self._notify(student.email, "Registration cancelled", f"Your registration for {event.title} was cancelled.")

    def list_registrations(self):
        return self.registration_repo.list_all()

    # ---------- Module 4: notifications ----------
    def _notify(self, to_email, subject, message):
        try:
            self.notifier.send(to_email, subject, message)
        except Exception as error:
            # A broken email service must not undo a registration that already succeeded.
            print("Warning: could not send notification:", error)

    def list_notifications(self):
        return self.notifier.read_all()

    # ---------- Module 5: reports ----------
    def get_report(self):
        rows = self.report_service.event_summaries()
        return rows, self.report_service.totals(rows)
