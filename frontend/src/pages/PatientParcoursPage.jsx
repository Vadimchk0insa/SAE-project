import { useEffect, useState } from 'react'
import { useAuth } from '../auth/AuthContext'
import { getAppointments } from '../api/appointmentsApi'
import { DAYS_FULL } from '../config/week'
import Topbar from '../components/Topbar'
import StatusBadge from '../components/StatusBadge'
import RequestCard from '../components/RequestCard'

export default function PatientParcoursPage() {
  const { user } = useAuth()
  const [steps, setSteps] = useState([])

  useEffect(() => {
    getAppointments().then((all) => {
      // The patient sees ONLY his own appointments, matched by id (not by
      // name, which could collide or not match the DB's display name at all).
      const mine = all.filter((a) => a.id_patient === user.id_patient)
      // Sort by day, then by hour = order of the care path
      mine.sort((a, b) => a.day - b.day || a.hour.localeCompare(b.hour))
      setSteps(mine)
    })
  }, [user.id_patient])

  return (
    <>
      <Topbar title="Mon parcours">
        Dossier : <strong>{user.nom}</strong>
      </Topbar>

      <div className="page-body">
        <div className="two-cols-patient">
          {/* ===== Left: timeline ===== */}
          <div className="card big-card">
            <div>
              <h2>Parcours ambulatoire</h2>
              <p className="subtitle">{steps.length} étapes coordonnées par l'établissement</p>
            </div>

            {steps.length === 0 && <p className="empty-page">Aucun rendez-vous planifié pour le moment.</p>}

            <div className="timeline">
              {steps.map((step, index) => (
                <div key={step.id} className="timeline-item">
                  <div className={step.statut === 'PLANIFIE' ? 'timeline-dot' : 'timeline-dot pending'}></div>

                  <div className="timeline-head">
                    <span className="timeline-name">{index + 1}. {step.type}</span>
                    <StatusBadge statut={step.statut} />
                  </div>

                  <div className="timeline-info">
                    <div><strong>Date :</strong> {DAYS_FULL[step.day]}</div>
                    <div><strong>Horaire :</strong> {step.hour} – {step.end}</div>
                    <div><strong>Praticien :</strong> {step.praticien}</div>
                    <div>
                      <strong>Salle :</strong> {step.salle}
                      {step.equipement && <> · <strong>Équipement :</strong> {step.equipement}</>}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* ===== Right: request card ===== */}
          <RequestCard />
        </div>
      </div>
    </>
  )
}
