# UML Class Diagram

GitHub draws this diagram automatically (it is written in Mermaid).
To get a picture for your report, open https://mermaid.live, paste the code below, and download the PNG.

```mermaid
classDiagram
    class Event {
        +id
        +title
        +event_date
        +capacity
        +base_fee
        +kind
    }
    class Seminar
    class Workshop
    class Concert
    Event <|-- Seminar
    Event <|-- Workshop
    Event <|-- Concert

    class Student {
        +id
        +name
        +email
        +is_member
    }
    class Registration {
        +student
        +event
        +fee_paid
        +discount_name
        +registered_on
    }

    class EventFactory {
        +create(kind, title, event_date, capacity, base_fee)
        +available_kinds()
    }
    EventFactory ..> Event : creates

    class DiscountStrategy {
        <<abstract>>
        +name
        +calculate_fee(base_fee)
    }
    class NoDiscount
    class MemberDiscount
    class EarlyBirdDiscount
    DiscountStrategy <|-- NoDiscount
    DiscountStrategy <|-- MemberDiscount
    DiscountStrategy <|-- EarlyBirdDiscount

    class Notifier {
        <<abstract>>
        +send(to_email, subject, message)
        +read_all()
    }
    class FileNotifier
    Notifier <|-- FileNotifier

    class StudentRepository {
        +add(student)
        +get(student_id)
        +find_by_email(email)
        +list_all()
    }
    class EventRepository {
        +add(event)
        +get(event_id)
        +list_all()
    }
    class RegistrationRepository {
        +add(student_id, event_id, fee_paid, registered_on)
        +find(student_id, event_id)
        +count_for_event(event_id)
        +total_fees_for_event(event_id)
        +delete(student_id, event_id)
        +list_all()
    }
    EventRepository ..> EventFactory : rebuilds events

    class ReportService {
        +event_summaries()
        +totals(rows)
    }
    ReportService --> EventRepository
    ReportService --> RegistrationRepository

    class CampusEventFacade {
        +add_student(name, email, is_member)
        +create_event(kind, title, event_date, capacity, base_fee)
        +register_student(student_id, event_id)
        +cancel_registration(student_id, event_id)
        +get_report()
        +list_notifications()
    }
    CampusEventFacade --> StudentRepository
    CampusEventFacade --> EventRepository
    CampusEventFacade --> RegistrationRepository
    CampusEventFacade --> Notifier
    CampusEventFacade --> ReportService
    CampusEventFacade ..> EventFactory : uses
    CampusEventFacade ..> DiscountStrategy : uses
    CampusEventFacade ..> Registration : returns
    CampusEventFacade ..> Student : creates
```

| Pattern | Category | Classes |
|---|---|---|
| Factory | Creational | `EventFactory`, `Event` and its children |
| Strategy | Behavioral | `DiscountStrategy` and its children |
| Facade | Structural | `CampusEventFacade` |
