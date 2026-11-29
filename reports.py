"""Reports module: turns the saved data into simple summary numbers."""


class ReportService:
    def __init__(self, event_repo, registration_repo):
        self.event_repo = event_repo
        self.registration_repo = registration_repo

    def event_summaries(self):
        """One row per event: how many people registered, seats left, money collected."""
        rows = []
        for event in self.event_repo.list_all():
            registered = self.registration_repo.count_for_event(event.id)
            rows.append(
                {
                    "title": event.title,
                    "kind": event.kind,
                    "event_date": event.event_date,
                    "capacity": event.capacity,
                    "registered": registered,
                    "seats_left": event.capacity - registered,
                    "revenue": self.registration_repo.total_fees_for_event(event.id),
                }
            )
        return rows

    def totals(self, rows):
        return {
            "events": len(rows),
            "registrations": sum(row["registered"] for row in rows),
            "revenue": sum(row["revenue"] for row in rows),
        }
