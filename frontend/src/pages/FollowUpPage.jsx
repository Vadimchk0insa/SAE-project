import { useEffect, useState } from 'react'
import { planFollowUp } from '../api/appointmentsApi'
import { getRows } from '../api/entitiesApi'
import Topbar from '../components/Topbar'
import SlotPicker from '../components/SlotPicker'

// Real types de rendez-vous that exist in `type_rdv` - keep in sync with the DB
// (or fetch /api/type_rdv once that entity is exposed, if you add it later).
const TYPES = ['Consultation de suivi', 'Consultation initiale', 'Imagerie IRM', 'Échographie cardiaque']

// Page "Planifier un suivi" (for the praticien)
export default function FollowUpPage() {
  const [patients, setPatients] = useState([])
  const [patient, setPatient] = useState('')
  const [type, setType] = useState(TYPES[0])
  const [date, setDate] = useState('2026-12-14')
  const [slot, setSlot] = useState('09:00 – 09:30')
  const [message, setMessage] = useState('')

  // The patient list now comes from the real `patient` table instead of
  // being hardcoded (those fake codes didn't even exist in the DB).
  useEffect(() => {
    getRows('patients').then((rows) => {
      setPatients(rows)
      if (rows.length > 0) setPatient(rows[0].code_pseudonyme)
    })
  }, [])

  async function handleSubmit() {
    setMessage(await planFollowUp({ patient, type, date, slot }))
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
              {patients.map((p) => <option key={p.id} value={p.code_pseudonyme}>{p.code_pseudonyme}</option>)}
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

          {message && <div className="success-box">{message}</div>}

          <button className="btn btn-primary btn-full" onClick={handleSubmit}>Planifier</button>
        </div>
      </div>
    </>
  )
}
