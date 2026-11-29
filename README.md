# Campus Event Manager

A small web application for managing campus events. Built for **CSE 3206 - Software Engineering Sessional (CO4)**
at Rajshahi University of Engineering & Technology.

**Author:** [Your Name], Roll/ID [Your Student ID]

![CI](https://github.com/[your-username]/[your-repo-name]/actions/workflows/ci.yml/badge.svg)

## What it does

You can add students, create events (seminar, workshop or concert), register students for events, cancel registrations,
and see a report of seats and money collected. Discounts are applied automatically. Confirmation messages are written to a
log file that pretends to be an email service. All data is saved in a SQLite database file, so it is still there after a restart.

## The five modules

| # | Module | Page | Main code |
|---|--------|------|-----------|
| 1 | Student management | `/students` | `services.py`, `StudentRepository` |
| 2 | Event management | `/events` | `services.py`, `factory.py`, `EventRepository` |
| 3 | Registration (capacity, duplicates, fees) | `/registrations` | `services.py`, `discounts.py`, `RegistrationRepository` |
| 4 | Notifications | `/notifications` | `notifier.py` |
| 5 | Reports | `/reports` | `reports.py` |

## Business rules

- A workshop costs 200 Tk, a concert 500 Tk, a seminar is free (you can type a different fee).
- Club members get 20% off. Non-members who register 7 or more days before the event get 10% off. Discounts do not stack.
- A student can register for an event only once, only if seats are left, and only if the event has not already happened.

## How to run it

```bash
# 1. (once) create a virtual environment and install the libraries
python -m venv venv
venv\Scripts\activate          # Windows      (on Mac/Linux:  source venv/bin/activate)
pip install -r requirements.txt

# 2. start the website
python app.py
```
Open http://127.0.0.1:5000 in your browser. Press Ctrl+C in the terminal to stop it.

## How to run the tests

```bash
pytest                                        # run all tests
pytest --cov=. --cov-report=term-missing      # run tests and show the coverage table
```
The Selenium test needs Google Chrome. If Chrome is missing, that test is skipped (not failed).

## Project layout

```
app.py             web pages (Flask routes)
services.py        CampusEventFacade - the business rules          (Facade pattern)
factory.py         EventFactory - builds the right kind of event   (Factory pattern)
discounts.py       discount rules                                  (Strategy pattern)
models.py          Student, Event (Seminar/Workshop/Concert), Registration
repositories.py    all SQL code, one class per table
database.py        creates the SQLite file and tables
notifier.py        Notifier / FileNotifier
reports.py         ReportService
templates/         HTML pages
tests/             unit tests (with mocks), route tests, Selenium test
docs/              UML class diagram, mock-ups, learning log
.github/workflows/ ci.yml - runs the tests on GitHub automatically
```

## Design patterns

| Pattern | Category | Problem it solves | Alternative I rejected |
|---------|----------|-------------------|------------------------|
| Factory (`EventFactory`) | Creational | The code that creates events should not need to know every event class. A new event type should need one new class and one new line. | A long `if kind == ...` chain in every place that makes events. It would have to be edited in many places. |
| Strategy (`discounts.py`) | Behavioral | Discount rules change often. Each rule is a separate class, so adding one does not touch the registration code. | One big function with many `if` statements. It gets messy and is hard to test one rule at a time. |
| Facade (`CampusEventFacade`) | Structural | The web pages need a simple way to use five or six different classes without knowing how they fit together. | Letting each web route call repositories, notifier and discount code directly. The business rules would be copied into many routes. |

UML class diagram: see [docs/class_diagram.md](docs/class_diagram.md).

## Process model

**Incremental.** The project was built one module at a time (students, events, registration, notifications, reports).
Each increment was designed, tested and merged before starting the next one.
Waterfall was rejected because I expected to change things as I learned; Scrum was rejected because it needs a team and sprints.

## Testing

- Unit tests are written in a TDD style: write a failing test first, then write the smallest code that makes it pass.
- `Mock` objects replace the database repositories and the notifier in `test_services.py` and `test_reports.py`,
  so those tests never touch a real database or send a message.
- `test_repositories.py` checks the real SQL against a temporary SQLite database, including a "close and reopen" persistence test.
- `test_app_routes.py` checks every web page without a browser. `test_selenium_ui.py` uses a real Chrome browser.
- GitHub Actions runs everything on each push and pull request (see `.github/workflows/ci.yml`).

## Git workflow

- `main` always contains working code. Work happens on short-lived branches and is merged with a pull request.
- Branch names: `feature/<short-name>`, `bugfix/<short-name>`, `test/<short-name>`, `docs/<short-name>` (lowercase, words joined by hyphens).
- Commit messages: `type: short description` where type is `feat`, `test`, `fix`, `docs`, `ci` or `refactor`.
  Example: `feat: add early bird discount strategy`.
- Every pull request needs at least one review before merging.

## New tool learned on my own: GitHub Projects

I used a GitHub Projects Kanban board (Todo / In progress / Done) with one GitHub Issue per task.
Commits and pull requests mention the issue number (for example `Closes #3`), which moves the card to Done automatically.
Alternative considered: Trello. I chose GitHub Projects because it lives next to the code and links to commits and pull requests.
See `docs/learning_log.md` for my learning log.

## Extending the project

- **New event type:** add a class in `models.py` and one line in `EventFactory._kinds`.
- **New discount:** add a class in `discounts.py` and one `if` in `choose_discount()`.
- **Real emails:** write an `EmailNotifier(Notifier)` class with a `send()` method and pass it to `create_app()`.

## Use of AI tools

[Edit this honestly before submitting. Example: "I used Claude (an AI assistant) to help produce the first version of the code and
the report draft. I read, ran and changed the code myself, and I can explain every file."]
