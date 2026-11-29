"""The web part of the project. Each function below handles one page of the website.
Run it with:  python app.py   and open http://127.0.0.1:5000
"""
from flask import Flask, flash, redirect, render_template, request, url_for

from database import get_connection
from factory import EventFactory
from notifier import FileNotifier
from repositories import EventRepository, RegistrationRepository, StudentRepository
from services import CampusEventFacade


def read_optional_number(text, number_type):
    """Turn form text into a number. Empty text means 'use the default' (None)."""
    text = text.strip()
    if text == "":
        return None
    try:
        return number_type(text)
    except ValueError:
        raise ValueError("Capacity and fee must be numbers.")


def read_id(text):
    """Turn the chosen dropdown value into a number."""
    try:
        return int(text)
    except ValueError:
        raise ValueError("Please choose both a student and an event.")


def create_app(db_path="campus_events.db", notifier=None):
    app = Flask(__name__)
    app.secret_key = "change-this-secret-key"  # Flask needs a key to show flash messages

    # Build the facade once and use it in every page
    connection = get_connection(db_path)
    if notifier is None:
        notifier = FileNotifier("notifications.log")
    facade = CampusEventFacade(
        StudentRepository(connection),
        EventRepository(connection),
        RegistrationRepository(connection),
        notifier,
    )

    @app.route("/")
    def home():
        return render_template("index.html")

    @app.route("/students", methods=["GET", "POST"])
    def students():
        if request.method == "POST":
            try:
                facade.add_student(
                    request.form["name"],
                    request.form["email"],
                    is_member="is_member" in request.form,
                )
                flash("Student added.", "success")
            except ValueError as error:
                flash(str(error), "error")
            return redirect(url_for("students"))  # redirect so a refresh does not resubmit
        return render_template("students.html", students=facade.list_students())

    @app.route("/events", methods=["GET", "POST"])
    def events():
        if request.method == "POST":
            try:
                capacity = read_optional_number(request.form["capacity"], int)
                base_fee = read_optional_number(request.form["base_fee"], float)
                facade.create_event(
                    request.form["kind"], request.form["title"], request.form["event_date"], capacity, base_fee
                )
                flash("Event created.", "success")
            except ValueError as error:
                flash(str(error), "error")
            return redirect(url_for("events"))
        return render_template("events.html", events=facade.list_events(), kinds=EventFactory.available_kinds())

    @app.route("/registrations", methods=["GET", "POST"])
    def registrations():
        if request.method == "POST":
            try:
                student_id = read_id(request.form.get("student_id", ""))
                event_id = read_id(request.form.get("event_id", ""))
                result = facade.register_student(student_id, event_id)
                flash(
                    f"Registration successful. {result.student.name} pays "
                    f"{result.fee_paid:.2f} Tk ({result.discount_name}).",
                    "success",
                )
            except ValueError as error:
                flash(str(error), "error")
            return redirect(url_for("registrations"))
        return render_template(
            "registrations.html",
            students=facade.list_students(),
            events=facade.list_events(),
            registrations=facade.list_registrations(),
        )

    @app.route("/registrations/cancel", methods=["POST"])
    def cancel_registration():
        try:
            facade.cancel_registration(
                read_id(request.form.get("student_id", "")), read_id(request.form.get("event_id", ""))
            )
            flash("Registration cancelled.", "success")
        except ValueError as error:
            flash(str(error), "error")
        return redirect(url_for("registrations"))

    @app.route("/reports")
    def reports():
        rows, totals = facade.get_report()
        return render_template("reports.html", rows=rows, totals=totals)

    @app.route("/notifications")
    def notifications():
        return render_template("notifications.html", lines=facade.list_notifications())

    return app


if __name__ == "__main__":
    # debug=True reloads the site when you edit code. Turn it off for real deployment.
    create_app().run(debug=True)
