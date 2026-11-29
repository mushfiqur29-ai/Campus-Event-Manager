"""PATTERN 1 - Factory (creational).

The rest of the program never writes "Workshop(...)" or "Concert(...)" directly.
It just asks the factory for an event of a given kind.
To add a new kind of event: write a new class in models.py and add one line below.
"""
from models import Concert, Seminar, Workshop


class EventFactory:
    _kinds = {
        "seminar": Seminar,
        "workshop": Workshop,
        "concert": Concert,
    }

    @classmethod
    def create(cls, kind, title, event_date, capacity=None, base_fee=None, event_id=None):
        kind = kind.strip().lower()
        if kind not in cls._kinds:
            raise ValueError("Unknown event type: " + kind)
        event_class = cls._kinds[kind]
        return event_class(title, event_date, capacity, base_fee, event_id)

    @classmethod
    def available_kinds(cls):
        return list(cls._kinds)
