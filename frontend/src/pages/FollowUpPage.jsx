import { useState } from 'react'
import { planFollowUp } from '../api/appointmentsApi'
import Topbar from '../components/Topbar'
import SlotPicker from '../components/SlotPicker'

const PATIENTS = ['PAT-001', 'PAT-002', 'PAT-003', 'PAT-004', 'PAT-006', 'PAT-007']
const TYPES = ['Consultation de suivi', 'Examen complémentaire']

// Page "Planifier un suivi" (for the praticien)
export default function FollowUpPage() {
  const [patient, setPatient] = useState(PATIENTS[0])
  const [type, setType] = useState(TYPES[0])
  const [date, setDate] = useState('2026-12-14')
  const [slot, setSlot] = useState('09:00 – 09:30')
  const [message, setMessage] = useState('')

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
              {PATIENTS.map((p) => <option key={p} value={p}>{p}</option>)}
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
