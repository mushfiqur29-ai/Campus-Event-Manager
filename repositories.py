"""All SQL lives here. Each class talks to one table.
The rest of the program never writes SQL, so tests can replace these classes with mocks."""
from factory import EventFactory
from models import Student


class StudentRepository:
    def __init__(self, connection):
        self.connection = connection

    def _to_student(self, row):
        return Student(row["name"], row["email"], bool(row["is_member"]), row["id"])

    def add(self, student):
        cursor = self.connection.execute(
            "INSERT INTO students (name, email, is_member) VALUES (?, ?, ?)",
            (student.name, student.email, int(student.is_member)),
        )
        self.connection.commit()
        student.id = cursor.lastrowid
        return student

    def get(self, student_id):
        row = self.connection.execute("SELECT * FROM students WHERE id = ?", (student_id,)).fetchone()
        return self._to_student(row) if row else None

    def find_by_email(self, email):
        row = self.connection.execute("SELECT * FROM students WHERE email = ?", (email,)).fetchone()
        return self._to_student(row) if row else None

    def list_all(self):
        rows = self.connection.execute("SELECT * FROM students ORDER BY name").fetchall()
        return [self._to_student(row) for row in rows]


class EventRepository:
    def __init__(self, connection):
        self.connection = connection

    def _to_event(self, row):
        # The factory rebuilds the right class (Workshop, Concert...) from the saved kind
        return EventFactory.create(
            row["kind"], row["title"], row["event_date"], row["capacity"], row["base_fee"], row["id"]
        )

    def add(self, event):
        cursor = self.connection.execute(
            "INSERT INTO events (title, kind, event_date, capacity, base_fee) VALUES (?, ?, ?, ?, ?)",
            (event.title, event.kind, event.event_date, event.capacity, event.base_fee),
        )
        self.connection.commit()
        event.id = cursor.lastrowid
        return event

    def get(self, event_id):
        row = self.connection.execute("SELECT * FROM events WHERE id = ?", (event_id,)).fetchone()
        return self._to_event(row) if row else None

    def list_all(self):
        rows = self.connection.execute("SELECT * FROM events ORDER BY event_date, title").fetchall()
        return [self._to_event(row) for row in rows]


class RegistrationRepository:
    def __init__(self, connection):
        self.connection = connection

    def add(self, student_id, event_id, fee_paid, registered_on):
        self.connection.execute(
            "INSERT INTO registrations (student_id, event_id, fee_paid, registered_on) VALUES (?, ?, ?, ?)",
            (student_id, event_id, fee_paid, registered_on),
        )
        self.connection.commit()

    def find(self, student_id, event_id):
        row = self.connection.execute(
            "SELECT * FROM registrations WHERE student_id = ? AND event_id = ?", (student_id, event_id)
        ).fetchone()
        return dict(row) if row else None

    def count_for_event(self, event_id):
        row = self.connection.execute(
            "SELECT COUNT(*) AS total FROM registrations WHERE event_id = ?", (event_id,)
        ).fetchone()
        return row["total"]

    def total_fees_for_event(self, event_id):
        row = self.connection.execute(
            "SELECT COALESCE(SUM(fee_paid), 0) AS total FROM registrations WHERE event_id = ?", (event_id,)
        ).fetchone()
        return row["total"]

    def delete(self, student_id, event_id):
        """Returns True if a registration was removed, False if there was none."""
        cursor = self.connection.execute(
            "DELETE FROM registrations WHERE student_id = ? AND event_id = ?", (student_id, event_id)
        )
        self.connection.commit()
        return cursor.rowcount > 0

    def list_all(self):
        rows = self.connection.execute(
            """SELECT r.student_id, r.event_id, s.name AS student_name, e.title AS event_title,
                      r.fee_paid, r.registered_on
               FROM registrations r
               JOIN students s ON s.id = r.student_id
               JOIN events e ON e.id = r.event_id
               ORDER BY r.id"""
        ).fetchall()
        return [dict(row) for row in rows]
