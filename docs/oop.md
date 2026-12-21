# Object-oriented design

```mermaid
classDiagram
    class Person {
        <<abstract>>
        +str code
        +str name
        +str phone
        +validate()
    }
    class Student {
        +str birth
        +str joined
        +validate()
    }
    class Tutor {
        +str specialty
        +str email
        +validate()
    }
    class School {
        +save()
        +rows()
        +deactivate()
        +summary()
        +export()
    }
    class Database {
        -Connection _db
        +transaction()
        +get()
        +save()
        +backup()
    }
    Person <|-- Student
    Person <|-- Tutor
    School ..> Person
    School o-- Database
    KidifyApp *-- School
    KidifyApp ..> Editor
    Editor --|> Dialog
```

- **Abstraction and inheritance.** [Person](../kidify/models.py) defines a validation contract and common rules for names, codes and phone numbers. Student and Tutor both call the shared implementation.
- **Polymorphism.** [School](../kidify/services.py) calls `person.validate()`. A Student checks the order of dates. A Tutor checks email syntax.
- **Encapsulation.** Person instances are immutable data classes. [Database](../kidify/database.py) keeps its connection private and exposes a transaction context manager.
- **Composition.** [KidifyApp](../kidify/app.py) creates a School with a Database instance. Tests can supply a temporary database without starting Tk.
- **Exception handling.** SQLite constraint failures trigger rollback and become actionable validation errors. The [editor](../kidify/forms.py) stays open on invalid input. Only a successful save closes it and refreshes the page.

## Example interaction

When the operator submits a payment, the editor resolves a dropdown label to an enrollment ID. School checks the date, method and amount within a transaction. Database inserts one installment with bound parameters. The next view reads the recalculated balance from SQLite. See [the ledger rules](database.md) and [tests](../tests/test_school.py).
