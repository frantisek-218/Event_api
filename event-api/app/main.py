from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import Base, engine
from app.routers import organizers, events, visitors, registrations, tickets

# Create all tables on startup
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Systém pro správu akcí, registrací a vstupenek",
    description="""
## REST API pro správu akcí a vstupenek

Tato aplikace umožňuje:

- **Správu pořadatelů** – vytváření a správa organizací pořádajících akce
- **Správu akcí** – evidence akcí s kapacitami, filtry dle kategorie, lokace a data
- **Evidenci návštěvníků** – registrace návštěvníků v systému
- **Registrace na akce** – s automatickým vydáním vstupenky, kontrolou kapacity a duplicit
- **Správu vstupenek** – check-in, vyhledávání podle kódu, rušení vstupenek

### Typický scénář použití
1. Vytvoř pořadatele (`POST /organizers`)
2. Vytvoř akci (`POST /events`)
3. Zaregistruj návštěvníka (`POST /visitors`)
4. Proveď registraci na akci (`POST /registrations`) → vstupenka je vydána automaticky
5. Při příchodu proveď check-in (`POST /tickets/{id}/check-in`)
    """,
    version="1.0.0",
    contact={"name": "Event Management API"},
    license_info={"name": "MIT"},
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(organizers.router)
app.include_router(events.router)
app.include_router(visitors.router)
app.include_router(registrations.router)
app.include_router(tickets.router)


@app.get("/", tags=["Root"], summary="Zdravotní check")
def root():
    return {
        "service": "Event Management API",
        "version": "1.0.0",
        "docs": "/docs",
        "redoc": "/redoc",
    }
