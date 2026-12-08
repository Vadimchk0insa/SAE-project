from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import CORS_ORIGINS
from .routers import appointments, auth, dashboard, entities, planning, users

# NOTE: no Base.metadata.create_all() here on purpose - the schema already
# exists in your PostgreSQL database (bdd_rempli.sql). This backend only
# reads/writes through it, it never creates or alters tables.

app = FastAPI(title="SAE Project API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(dashboard.router)
app.include_router(entities.router)
app.include_router(users.router)
app.include_router(appointments.router)
app.include_router(planning.router)


@app.get("/")
def health_check():
    return {"status": "ok"}
