"""SQLAlchemy models — one-to-one mirror of the EXISTING PostgreSQL schema
(the one dumped in bdd_rempli.sql). Table and column names match exactly;
nothing here creates or alters the real schema, it only describes it so the
rest of the backend can query it through the ORM.
"""

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base


class Patient(Base):
    __tablename__ = "patient"

    id_patient: Mapped[int] = mapped_column(Integer, primary_key=True)
    code_pseudonyme: Mapped[str] = mapped_column(String(50), unique=True)
    preferences: Mapped[str | None] = mapped_column(Text, nullable=True)
    prioritaire: Mapped[bool] = mapped_column(Boolean, default=False)


class Praticien(Base):
    __tablename__ = "praticien"

    id_praticien: Mapped[int] = mapped_column(Integer, primary_key=True)
    nom: Mapped[str] = mapped_column(String(100))
    specialite: Mapped[str] = mapped_column(String(100))
    capacite_max_jour: Mapped[int] = mapped_column(Integer, default=8)


class Salle(Base):
    __tablename__ = "salle"

    id_salle: Mapped[int] = mapped_column(Integer, primary_key=True)
    nom: Mapped[str] = mapped_column(String(50), unique=True)
    type_salle: Mapped[str] = mapped_column(String(50))


class Equipement(Base):
    __tablename__ = "equipement"

    id_equipement: Mapped[int] = mapped_column(Integer, primary_key=True)
    nom: Mapped[str] = mapped_column(String(100))
    type_equipement: Mapped[str] = mapped_column(String(50))
    quantite_disponible: Mapped[int] = mapped_column(Integer, default=1)
    id_salle_fixe: Mapped[int | None] = mapped_column(ForeignKey("salle.id_salle", ondelete="SET NULL"), nullable=True)


class Disponibilite(Base):
    __tablename__ = "disponibilite"

    id_dispo: Mapped[int] = mapped_column(Integer, primary_key=True)
    type_ressource: Mapped[str] = mapped_column(String(20))  # 'PATIENT' | 'PRATICIEN' | 'SALLE' | 'EQUIPEMENT'
    id_ressource: Mapped[int] = mapped_column(Integer)  # generic FK: meaning depends on type_ressource
    debut: Mapped[object] = mapped_column(DateTime)
    fin: Mapped[object] = mapped_column(DateTime)


class Parcours(Base):
    __tablename__ = "parcours"

    id_parcours: Mapped[int] = mapped_column(Integer, primary_key=True)
    id_patient: Mapped[int] = mapped_column(ForeignKey("patient.id_patient", ondelete="CASCADE"))
    libelle: Mapped[str | None] = mapped_column(String(100), nullable=True)
    statut: Mapped[str] = mapped_column(String(30), default="A_PLANIFIER")


class TypeRdv(Base):
    __tablename__ = "type_rdv"

    id_type_rdv: Mapped[int] = mapped_column(Integer, primary_key=True)
    libelle: Mapped[str] = mapped_column(String(100), unique=True)
    duree_minutes: Mapped[int] = mapped_column(Integer)
    type_salle_requis: Mapped[str] = mapped_column(String(50))
    type_equipement_requis: Mapped[str | None] = mapped_column(String(50), nullable=True)


class EtapeParcours(Base):
    __tablename__ = "etape_parcours"

    id_etape: Mapped[int] = mapped_column(Integer, primary_key=True)
    id_parcours: Mapped[int] = mapped_column(ForeignKey("parcours.id_parcours", ondelete="CASCADE"))
    id_type_rdv: Mapped[int] = mapped_column(ForeignKey("type_rdv.id_type_rdv"))
    ordre: Mapped[int] = mapped_column(Integer)
    delai_min_minutes: Mapped[int] = mapped_column(Integer, default=0)
    delai_max_minutes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    meme_praticien_etape_prec: Mapped[bool] = mapped_column(Boolean, default=False)


class PraticienTypeRdv(Base):
    __tablename__ = "praticien_type_rdv"

    id_praticien: Mapped[int] = mapped_column(ForeignKey("praticien.id_praticien", ondelete="CASCADE"), primary_key=True)
    id_type_rdv: Mapped[int] = mapped_column(ForeignKey("type_rdv.id_type_rdv", ondelete="CASCADE"), primary_key=True)


class Planning(Base):
    __tablename__ = "planning"

    id_planning: Mapped[int] = mapped_column(Integer, primary_key=True)
    nom_scenario: Mapped[str] = mapped_column(String(100))
    date_generation: Mapped[object] = mapped_column(DateTime)
    statut_solveur: Mapped[str] = mapped_column(String(30))
    valeur_objectif: Mapped[float | None] = mapped_column(Numeric(10, 2), nullable=True)
    temps_execution_sec: Mapped[float | None] = mapped_column(Numeric(8, 3), nullable=True)
    est_actif: Mapped[bool] = mapped_column(Boolean, default=False)


class RendezVous(Base):
    __tablename__ = "rendez_vous"

    id_rdv: Mapped[int] = mapped_column(Integer, primary_key=True)
    id_planning: Mapped[int] = mapped_column(ForeignKey("planning.id_planning", ondelete="CASCADE"))
    id_etape: Mapped[int] = mapped_column(ForeignKey("etape_parcours.id_etape", ondelete="CASCADE"))
    id_patient: Mapped[int] = mapped_column(ForeignKey("patient.id_patient"))
    id_praticien: Mapped[int] = mapped_column(ForeignKey("praticien.id_praticien"))
    id_salle: Mapped[int] = mapped_column(ForeignKey("salle.id_salle"))
    id_equipement: Mapped[int | None] = mapped_column(ForeignKey("equipement.id_equipement"), nullable=True)
    debut: Mapped[object] = mapped_column(DateTime)
    fin: Mapped[object] = mapped_column(DateTime)
    origine: Mapped[str] = mapped_column(String(30), default="SOLVEUR")


class Utilisateur(Base):
    __tablename__ = "utilisateur"

    id_user: Mapped[int] = mapped_column(Integer, primary_key=True)
    login: Mapped[str] = mapped_column(String(50), unique=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(20))  # 'ADMIN' | 'PRATICIEN' | 'PATIENT'
    id_praticien: Mapped[int | None] = mapped_column(ForeignKey("praticien.id_praticien", ondelete="SET NULL"), nullable=True)
    id_patient: Mapped[int | None] = mapped_column(ForeignKey("patient.id_patient", ondelete="SET NULL"), nullable=True)
