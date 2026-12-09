import { useEffect, useState } from 'react'
import { planFollowUp } from '../api/appointmentsApi'
import { getRows } from '../api/entitiesApi'
import Topbar from '../components/Topbar'
import SlotPicker from '../components/SlotPicker'

const TYPES = ['Consultation de suivi', 'Examen complémentaire']

// Page "Planifier un suivi" (for the praticien)
export default function FollowUpPage() {
    const [patients, setPatients] = useState([])
    const [patient, setPatient] = useState('')
    const [type, setType] = useState(TYPES[0])
    const [date, setDate] = useState('2026-12-14')
    const [slot, setSlot] = useState('09:00 – 09:30')
    const [message, setMessage] = useState('')
    const [error, setError] = useState('')

    useEffect(() => {
        getRows('patients')
            .then((rows) => {
                const codes = rows.map(
                    (r) => r.code_pseudonyme || r.code || r.nom || `PAT-${String(r.id_patient).padStart(3, '0')}`
                )
                setPatients(codes)
                if (codes.length > 0) setPatient(codes[0])
            })
            .catch(() => {
                setPatients(['PAT-001'])
                setPatient('PAT-001')
            })
    }, [])

    async function handleSubmit() {
        setMessage('')
        setError('')
        try {
            const confirmation = await planFollowUp({ patient, type, date, slot })
            setMessage(confirmation)
        } catch (err) {
            setError(err.message || 'Erreur lors de la planification du rendez-vous.')
        }
    }

    return (
        <>
            <Topbar title="Planifier un suivi" />

            <div className="page-body" style={{ maxWidth: 560 }}>
                <div className="card big-card">
                    <div>
                        <h2>Nouveau rendez-vous de suivi</h2>
                        <p className="subtitle">Sous réserve de disponibilité du patient, de la salle et de l'équipement.</p>
                    </div>

                    <div>
                        <label className="label">Patient</label>
                        <select className="input" value={patient} onChange={(e) => setPatient(e.target.value)}>
                            {patients.map((p) => <option key={p} value={p}>{p}</option>)}
                        </select>
                    </div>

                    <div>
                        <label className="label">Type de rendez-vous</label>
                        <select className="input" value={type} onChange={(e) => setType(e.target.value)}>
                            {TYPES.map((t) => <option key={t} value={t}>{t}</option>)}
                        </select>
                    </div>

                    <div>
                        <label className="label">Date</label>
                        <input type="date" className="input" value={date} onChange={(e) => setDate(e.target.value)} />
                    </div>

                    <div>
                        <label className="label">Créneau horaire</label>
                        <SlotPicker value={slot} onChange={setSlot} />
                    </div>

                    {error && <div className="error-box">{error}</div>}
                    {message && <div className="success-box">{message}</div>}

                    <button className="btn btn-primary btn-full" onClick={handleSubmit}>Planifier</button>
                </div>
            </div>
        </>
    )
}