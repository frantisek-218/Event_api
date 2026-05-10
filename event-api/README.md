# Systém pro správu akcí, registrací a vstupenek
## REST API – Varianta 5

---

## Struktura projektu

```
event-api/
├── app/
│   ├── __init__.py
│   ├── main.py            # FastAPI aplikace, CORS, router registrace
│   ├── database.py        # SQLAlchemy engine, SessionLocal, get_db závislost
│   ├── models/
│   │   └── __init__.py    # ORM modely (Organizer, Event, Visitor, Registration, Ticket)
│   ├── schemas/
│   │   └── __init__.py    # Pydantic schémata pro validaci vstupů/výstupů
│   └── routers/
│       ├── __init__.py
│       ├── organizers.py  # CRUD pořadatelů
│       ├── events.py      # CRUD akcí + filtrování + registrace akce
│       ├── visitors.py    # CRUD návštěvníků + registrace návštěvníka
│       ├── registrations.py # Vytváření registrací + business logika
│       └── tickets.py     # Správa vstupenek + check-in
├── requirements.txt
├── README.md
└── events.db              # SQLite databáze (vytvoří se automaticky)
```

---

## Datové modely a relace

### Entity

| Model        | Popis                                               |
|-------------|------------------------------------------------------|
| Organizer   | Pořadatel akcí (jméno, email, telefon, popis)        |
| Event       | Akce (název, popis, místo, čas, kapacita, kategorie) |
| Visitor     | Návštěvník (jméno, email, telefon)                   |
| Registration| Propojení návštěvníka a akce                         |
| Ticket      | Vstupenka vázaná 1:1 na registraci (kód, stav)       |

### Relace

```
Organizer ──< Event ──< Registration >── Visitor
                               │
                               └──── Ticket (1:1)
```

- Pořadatel **1 → N** Akcí
- Akce **1 → N** Registrací
- Návštěvník **1 → N** Registrací
- Registrace **1 → 1** Vstupenka

### Stavy vstupenky

| Stav      | Popis                          |
|-----------|--------------------------------|
| valid     | Platná, čekající na check-in   |
| used      | Využita při vstupu             |
| cancelled | Zrušena                        |

---

## Spuštění aplikace

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Swagger UI: http://localhost:8000/docs  
ReDoc: http://localhost:8000/redoc

---

## Přehled endpointů

### Pořadatelé `/organizers`
| Metoda | URL                    | Popis                |
|--------|------------------------|----------------------|
| POST   | /organizers/           | Vytvořit pořadatele  |
| GET    | /organizers/           | Seznam pořadatelů    |
| GET    | /organizers/{id}       | Detail pořadatele    |
| PUT    | /organizers/{id}       | Upravit pořadatele   |
| DELETE | /organizers/{id}       | Smazat pořadatele    |

### Akce `/events`
| Metoda | URL                             | Popis                                      |
|--------|---------------------------------|--------------------------------------------|
| POST   | /events/                        | Vytvořit akci                              |
| GET    | /events/                        | Seznam akcí (filtry: category, location, organizer_id, date_from, date_to, available_only) |
| GET    | /events/{id}                    | Detail akce                                |
| PUT    | /events/{id}                    | Upravit akci                               |
| DELETE | /events/{id}                    | Smazat akci                                |
| GET    | /events/{id}/registrations      | Registrace konkrétní akce                  |

### Návštěvníci `/visitors`
| Metoda | URL                              | Popis                         |
|--------|----------------------------------|-------------------------------|
| POST   | /visitors/                       | Zaregistrovat návštěvníka     |
| GET    | /visitors/                       | Seznam návštěvníků            |
| GET    | /visitors/{id}                   | Detail návštěvníka            |
| PUT    | /visitors/{id}                   | Upravit návštěvníka           |
| DELETE | /visitors/{id}                   | Smazat návštěvníka            |
| GET    | /visitors/{id}/registrations     | Registrace návštěvníka        |

### Registrace `/registrations`
| Metoda | URL                        | Popis                                      |
|--------|----------------------------|--------------------------------------------|
| POST   | /registrations/            | Vytvořit registraci (+ auto-vydá vstupenku)|
| GET    | /registrations/            | Seznam všech registrací                    |
| GET    | /registrations/{id}        | Detail registrace                          |
| DELETE | /registrations/{id}        | Zrušit registraci                          |

### Vstupenky `/tickets`
| Metoda | URL                              | Popis                          |
|--------|----------------------------------|--------------------------------|
| GET    | /tickets/                        | Seznam vstupenek (filtr: status)|
| GET    | /tickets/{id}                    | Detail vstupenky               |
| GET    | /tickets/by-code/{code}          | Vyhledat podle kódu            |
| POST   | /tickets/{id}/check-in           | Check-in (označení jako použité)|
| POST   | /tickets/by-code/{code}/check-in | Check-in podle kódu            |
| POST   | /tickets/{id}/cancel             | Zrušit vstupenku               |

---

## Ukázka testovacích požadavků

### 1. Vytvoření pořadatele
```bash
curl -X POST http://localhost:8000/organizers/ \
  -H "Content-Type: application/json" \
  -d '{
    "name": "TechEvents s.r.o.",
    "email": "info@techevents.cz",
    "phone": "+420 777 000 111",
    "description": "Největší IT pořadatel v ČR"
  }'
```

### 2. Vytvoření akce
```bash
curl -X POST http://localhost:8000/events/ \
  -H "Content-Type: application/json" \
  -d '{
    "organizer_id": "<ORG_ID>",
    "title": "Python DevConf 2026",
    "description": "Konference pro Python vývojáře",
    "location": "Praha, Congress Centre",
    "starts_at": "2026-09-15T09:00:00",
    "ends_at": "2026-09-15T18:00:00",
    "capacity": 200,
    "category": "IT"
  }'
```

### 3. Filtrování akcí
```bash
# Filtr dle kategorie
curl "http://localhost:8000/events/?category=IT"

# Filtr dle data + pouze s volnou kapacitou
curl "http://localhost:8000/events/?date_from=2026-09-01T00:00:00&available_only=true"

# Filtr dle pořadatele
curl "http://localhost:8000/events/?organizer_id=<ORG_ID>"
```

### 4. Registrace návštěvníka
```bash
curl -X POST http://localhost:8000/visitors/ \
  -H "Content-Type: application/json" \
  -d '{
    "first_name": "Jan",
    "last_name": "Novák",
    "email": "jan.novak@example.com",
    "phone": "+420 601 000 001"
  }'
```

### 5. Registrace na akci (automaticky vydá vstupenku)
```bash
curl -X POST http://localhost:8000/registrations/ \
  -H "Content-Type: application/json" \
  -d '{
    "event_id": "<EVENT_ID>",
    "visitor_id": "<VISITOR_ID>",
    "notes": "Vegetariánské menu"
  }'
```

### 6. Check-in vstupenky
```bash
# Podle ID
curl -X POST http://localhost:8000/tickets/<TICKET_ID>/check-in

# Podle kódu (praktičtější pro skenování QR)
curl -X POST http://localhost:8000/tickets/by-code/TKT-ABCDEF123456/check-in
```

### 7. Registrace konkrétní akce
```bash
curl http://localhost:8000/events/<EVENT_ID>/registrations
```

### 8. Registrace konkrétního návštěvníka
```bash
curl http://localhost:8000/visitors/<VISITOR_ID>/registrations
```

---

## Ošetřené chybové stavy

| Situace                              | HTTP Status | Zpráva                                         |
|--------------------------------------|-------------|------------------------------------------------|
| Registrace na neexistující akci      | 404         | Event not found                                |
| Registrace na neexistující návštěvník| 404         | Visitor not found                              |
| Registrace po naplnění kapacity      | 409         | Event is fully booked (capacity: N)            |
| Duplicitní registrace                | 409         | Visitor is already registered for this event   |
| Registrace na zrušenou akci          | 400         | Cannot register for a cancelled event          |
| Registrace na minulou akci           | 400         | Cannot register for a past event               |
| Check-in použité vstupenky           | 409         | Ticket was already used at <datetime>          |
| Check-in zrušené vstupenky           | 400         | Ticket is cancelled and cannot be used         |
| Neexistující vstupenka               | 404         | Ticket not found                               |
| Duplicitní email pořadatele          | 409         | Organizer with email '...' already exists      |
| Duplicitní email návštěvníka         | 409         | Visitor with email '...' already exists        |
| Záporná kapacita                     | 422         | Capacity must be a positive integer            |
| ends_at před starts_at               | 422         | ends_at must be after starts_at                |

---

## Použité technologie

| Technologie    | Verze   | Účel                          |
|----------------|---------|-------------------------------|
| FastAPI        | 0.115   | REST API framework            |
| SQLAlchemy     | 2.0     | ORM pro databázi              |
| SQLite         | –       | Embedded relační databáze     |
| Pydantic v2    | 2.11    | Validace a serializace dat    |
| Uvicorn        | 0.34    | ASGI server                   |
| Swagger UI     | built-in| Interaktivní API dokumentace  |
