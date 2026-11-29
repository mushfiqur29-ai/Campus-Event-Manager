"""Plain classes that describe the data in our app."""


class Student:
    def __init__(self, name, email, is_member=False, student_id=None):
        self.id = student_id
        self.name = name
        self.email = email
        self.is_member = is_member  # True if the student is a club member


class Event:
    """Base class for every event. The child classes only change the default values."""

    kind = "event"
    default_capacity = 50
    default_fee = 0.0

    def __init__(self, title, event_date, capacity=None, base_fee=None, event_id=None):
        self.id = event_id
        self.title = title
        self.event_date = event_date  # text like "2026-12-20"
        # Use the default for this kind of event unless a value was given
        self.capacity = self.default_capacity if capacity is None else capacity
        self.base_fee = self.default_fee if base_fee is None else base_fee


class Seminar(Event):
    kind = "seminar"
    default_capacity = 100
    default_fee = 0.0  # seminars are free


class Workshop(Event):
    kind = "workshop"
    default_capacity = 30
    default_fee = 200.0


class Concert(Event):
    kind = "concert"
    default_capacity = 300
    default_fee = 500.0


class Registration:
    """The result of a successful registration (used to show a message to the user)."""

    def __init__(self, student, event, fee_paid, discount_name, registered_on):
        self.student = student
        self.event = event
        self.fee_paid = fee_paid
        self.discount_name = discount_name
        self.registered_on = registered_on
