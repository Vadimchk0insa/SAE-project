import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../auth/AuthContext'
import { getAppointments } from '../api/appointmentsApi'
import { DAYS_SHORT, DAYS_FULL, WEEK_LABEL } from '../config/week'
import Topbar from '../components/Topbar'
import StatusBadge from '../components/StatusBadge'
import WeekCalendar from '../components/WeekCalendar'

const HOURS = ['08:30', '09:00', '09:30', '10:30', '11:30', '14:00', '15:00', '16:00']

export default function PraticienPlanningPage() {
    const { user } = useAuth()
    const navigate = useNavigate()

    const [allAppointments, setAllAppointments] = useState([])
    const [selectedId, setSelectedId] = useState(null)

    useEffect(() => {
        getAppointments().then((all) => {
            setAllAppointments(all)
            // select the first appointment of this doctor
            const first = all.find((a) => a.praticien === user.nom)
            if (first) setSelectedId(first.id)
        })
    }, [user.nom])

    // The doctor sees ONLY his own appointments (user.nom = "Dr Martin")
    const mine = allAppointments.filter((a) => a.praticien === user.nom)
    const selected = mine.find((a) => a.id === selectedId)

    // Step "1 / 3" and next step of the patient of the selected appointment
    let stepText = ''
    let nextText = ''
    if (selected) {
        const patientSteps = allAppointments
            .filter((a) => a.patient === selected.patient)
            .sort((a, b) => a.day - b.day || a.hour.localeCompare(b.hour))
        const position = patientSteps.findIndex((a) => a.id === selected.id)
        stepText = 'Étape ' + (position + 1) + ' / ' + patientSteps.length
        const next = patientSteps[position + 1]
        if (next) nextText = 'Suivant : ' + next.type + ' à ' + next.hour
    }

    return (
        <>
            <Topbar title="Mon planning">
                <strong>{WEEK_LABEL}</strong>
            </Topbar>

            <div className="page-body">
                <div className="two-cols-praticien">
                    {/* ===== Left: calendar ===== */}
                    <div className="card" style={{ overflow: 'hidden' }}>
                        <WeekCalendar
                            days={DAYS_SHORT}
                            hours={HOURS}
                            appointments={mine}
                            lineOf={(a) => a.salle + (a.equipement ? ' · ' + a.equipement : '')}
                            selectedId={selectedId}
                            onSelect={(a) => setSelectedId(a.id)}
                        />
                    </div>

                    {/* ===== Right: details of the selected appointment ===== */}
                    <div className="card big-card">
                        {!selected && <p className="empty-page">Cliquez sur un rendez-vous pour voir les détails.</p>}

                        {selected && (
                            <>
                                <div className="detail-head">
                                    <div>
                                        <div className="small-label">Détails du rendez-vous</div>
                                        <h2>{selected.patient}</h2>
                                    </div>
                                    <StatusBadge statut={selected.statut} />
                                </div>

                                <div>
                                    <div className="detail-row">
                                        <span className="detail-key">Type de RDV</span>
                                        <span className="detail-value">{selected.type}</span>
                                    </div>
                                    <div className="detail-row">
                                        <span className="detail-key">Date</span>
                                        <span className="detail-value">{DAYS_FULL[selected.day]}</span>
                                    </div>
                                    <div className="detail-row">
                                        <span className="detail-key">Créneau</span>
                                        <span className="detail-value">{selected.hour} – {selected.end} ({selected.duree} min)</span>
                                    </div>
                                    <div className="detail-row">
                                        <span className="detail-key">Salle</span>
                                        <span className="detail-value">{selected.salle}</span>
                                    </div>
                                    <div className="detail-row">
                                        <span className="detail-key">Équipement</span>
                                        <span className="detail-value">{selected.equipement || '—'}</span>
                                    </div>
                                    <div className="detail-row">
                                        <span className="detail-key">Parcours patient</span>
                                        <span className="detail-value">
                                            {stepText}
                                            {nextText && <small>{nextText}</small>}
                                        </span>
                                    </div>
                                </div>

                                <div className="stack-buttons">
                                    <button className="btn btn-primary btn-full" onClick={() => navigate('/praticien/suivi')}>
                                        Planifier un suivi
                                    </button>
                                    {/* Extension (replanning): will be connected to the backend later */}
                                    <button
                                        className="btn btn-secondary btn-full"
                                        onClick={() => window.alert('Fonction prévue : replanification après une indisponibilité.')}
                                    >
                                        Signaler une indisponibilité
                                    </button>
                                </div>
                            </>
                        )}
                    </div>
                </div>
            </div>
        </>
    )
}
