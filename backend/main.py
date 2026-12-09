from datetime import datetime
from typing import Optional, Dict, Any
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.orm import Session

from database import get_db
from dao import BaseDAO, ENTITY_CONFIG
from auth import verify_password, create_access_token, get_current_user, require_roles

app = FastAPI(title="SAE Parcours de Soins API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class LoginRequest(BaseModel):
    login: str
    password: str


class UserOut(BaseModel):
    id_user: int
    login: str
    nom: Optional[str] = None
    role: str
    id_praticien: Optional[int] = None
    id_patient: Optional[int] = None


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


@app.get("/api/health")
def health_check():
    return {"status": "ok", "database": "sae_parcours_soins"}


@app.post("/api/auth/login", response_model=TokenResponse)
def login(data: LoginRequest, db: Session = Depends(get_db)):
    user = BaseDAO.get_user_for_auth(db, data.login)
    if not user or not verify_password(data.password, user["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Identifiant ou mot de passe incorrect",
        )

    token = create_access_token(user)
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": user,
    }


@app.get("/api/auth/me", response_model=UserOut)
def read_me(current_user: dict = Depends(get_current_user)):
    return {
        "id_user": int(current_user["sub"]),
        "login": current_user["login"],
        "nom": current_user["login"],
        "role": current_user["role"],
        "id_praticien": current_user.get("id_praticien"),
        "id_patient": current_user.get("id_patient"),
    }


@app.get("/api/dashboard")
def read_dashboard(
    db: Session = Depends(get_db),
    _: dict = Depends(get_current_user),
):
    return BaseDAO.get_dashboard_summary(db)


@app.get("/api/rendez-vous")
def read_appointments(
    db: Session = Depends(get_db),
    _: dict = Depends(get_current_user),
):
    return BaseDAO.get_all_appointments(db)


class RequestAppointmentBody(BaseModel):
    specialty: str
    date: str
    slot: str


@app.post("/api/rendez-vous/request")
def request_appointment(
    payload: RequestAppointmentBody,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_roles("PATIENT")),
):
    id_patient = current_user.get("id_patient")
    if not id_patient:
        raise HTTPException(status_code=400, detail="Aucun dossier patient lié à ce compte.")
    try:
        result = BaseDAO.request_appointment(
            db, id_patient=id_patient, specialty=payload.specialty, date_str=payload.date, slot=payload.slot
        )
    except ValueError as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

    date_text = datetime.fromisoformat(payload.date).strftime("%d/%m/%Y")
    return {
        "message": f"Rendez-vous confirmé le {date_text} ({payload.slot}) avec {result['praticien_nom']}, {result['salle_nom']}.",
    }


class FollowUpBody(BaseModel):
    patient: str
    type: str
    date: str
    slot: str


@app.post("/api/rendez-vous/follow-up")
def follow_up_appointment(
    payload: FollowUpBody,
    db: Session = Depends(get_db),
    _: dict = Depends(require_roles("PRATICIEN")),
):
    try:
        BaseDAO.plan_follow_up(
            db, patient_code=payload.patient, type_label=payload.type, date_str=payload.date, slot=payload.slot
        )
    except ValueError as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

    date_text = datetime.fromisoformat(payload.date).strftime("%d/%m/%Y")
    return {"message": f"{payload.type} planifié pour {payload.patient} le {date_text} ({payload.slot})."}


# ---------------- Planning (scenarios) ----------------
FAKE_SOLVER_RESULTS = {
    "small": {
        "Gurobi": {"temps": "1,42 s", "objectif": "842,5", "gap": "0,00 %"},
        "Heuristique": {"temps": "0,18 s", "objectif": "861,3", "gap": "2,23 %"},
    },
    "medium": {
        "Gurobi": {"temps": "38,70 s", "objectif": "2 310,4", "gap": "1,10 %"},
        "Heuristique": {"temps": "1,05 s", "objectif": "2 402,9", "gap": "4,00 %"},
    },
    "large": {
        "Gurobi": {"temps": "300 s (limite)", "objectif": "6 905,0", "gap": "9,80 %"},
        "Heuristique": {"temps": "6,40 s", "objectif": "6 480,2", "gap": "—"},
    },
}


class RunPlanningBody(BaseModel):
    dataset: str
    method: str
    simulateInfeasible: bool = False


@app.post("/api/planning/run")
def run_planning(
    payload: RunPlanningBody,
    db: Session = Depends(get_db),
    _: dict = Depends(require_roles("ADMIN")),
):
    # NOTE: no real solver wired in yet - replace this block with a call into
    # your Gurobi / heuristic module when it's ready. Everything below
    # (save/activate/list) already reads and writes the real `planning` table.
    if payload.simulateInfeasible:
        return {
            "status": "INFAISABLE",
            "message": "Instance infaisable : ajustez les disponibilités ou les contraintes.",
            "details": "Au moins un parcours n'a aucun créneau commun avec un praticien habilité.",
        }

    dataset_results = FAKE_SOLVER_RESULTS.get(payload.dataset)
    if not dataset_results:
        raise HTTPException(status_code=400, detail="dataset inconnu (small | medium | large)")
    result = dataset_results.get(payload.method)
    if not result:
        raise HTTPException(status_code=400, detail="method inconnue (Gurobi | Heuristique)")

    return {
        "status": "PLANIFIE",
        "tempsExecution": result["temps"],
        "valeurObjectif": result["objectif"],
        "gap": result["gap"],
        "attenteMoyenne": "14 min",
        "tauxOccupation": "84 %",
        "delaiGlobal": "2h 15m",
        "appointments": BaseDAO.get_all_appointments(db),
    }


@app.get("/api/planning/saved")
def get_saved_plannings(
    db: Session = Depends(get_db),
    _: dict = Depends(require_roles("ADMIN")),
):
    return BaseDAO.get_saved_plannings(db)


class SavePlanningBody(BaseModel):
    dataset: str
    methode: str
    objectif: str
    makeActive: bool = False


@app.post("/api/planning/save")
def save_planning(
    payload: SavePlanningBody,
    db: Session = Depends(get_db),
    _: dict = Depends(require_roles("ADMIN")),
):
    return BaseDAO.save_planning(db, payload.dataset, payload.methode, payload.objectif, payload.makeActive)


@app.post("/api/planning/activate/{planning_id}")
def activate_planning(
    planning_id: int,
    db: Session = Depends(get_db),
    _: dict = Depends(require_roles("ADMIN")),
):
    result = BaseDAO.activate_planning(db, planning_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Planning introuvable")
    return result


@app.get("/api/users", response_model=list[UserOut])
def read_users(
    db: Session = Depends(get_db),
    _: dict = Depends(require_roles("ADMIN")),
):
    return BaseDAO.get_all_users(db)


def _validate_entity(entity: str):
    if entity not in ENTITY_CONFIG:
        raise HTTPException(status_code=404, detail=f"Entité inconnue: {entity}")


@app.get("/api/{entity}")
def list_entity(
    entity: str,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    _validate_entity(entity)
    if entity == "utilisateurs" and current_user.get("role") != "ADMIN":
        raise HTTPException(status_code=403, detail="Accès réservé aux administrateurs")
    return BaseDAO.get_rows(db, entity)


@app.post("/api/{entity}")
def create_entity(
    entity: str,
    payload: Dict[str, Any],
    db: Session = Depends(get_db),
    _: dict = Depends(require_roles("ADMIN")),
):
    _validate_entity(entity)
    try:
        return BaseDAO.add_row(db, entity, payload)
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


@app.put("/api/{entity}/{row_id}")
def edit_entity(
    entity: str,
    row_id: int,
    payload: Dict[str, Any],
    db: Session = Depends(get_db),
    _: dict = Depends(require_roles("ADMIN")),
):
    _validate_entity(entity)
    updated = BaseDAO.update_row(db, entity, row_id, payload)
    if not updated:
        raise HTTPException(status_code=404, detail="Enregistrement introuvable")
    return updated


@app.delete("/api/{entity}/{row_id}")
def remove_entity(
    entity: str,
    row_id: int,
    db: Session = Depends(get_db),
    _: dict = Depends(require_roles("ADMIN")),
):
    _validate_entity(entity)
    if not BaseDAO.delete_row(db, entity, row_id):
        raise HTTPException(status_code=404, detail="Enregistrement introuvable")
    return {"deleted": True, "id": row_id}