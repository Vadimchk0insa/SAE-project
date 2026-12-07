import { useState } from 'react'
import { SPECIALTIES, requestAppointment } from '../api/appointmentsApi'
import SlotPicker from './SlotPicker'

export default function RequestCard() {
    const [specialty, setSpecialty] = useState(SPECIALTIES[0]) // first one = "Je ne sais pas"
    const [date, setDate] = useState('2026-12-14')
    const [slot, setSlot] = useState('09:00 – 09:30')
    const [remark, setRemark] = useState('')
    const [message, setMessage] = useState('')

    async function handleSubmit() {
        const text = await requestAppointment({ specialty, date, slot, remark })
        setMessage(text)
    }

    return (
        <div className="card big-card">
            <div>
                <h2>Demander un rendez-vous</h2>
                <p className="subtitle">Sélectionnez vos préférences de créneau</p>
            </div>

            <div>
                <label className="label">Spécialité</label>
                <select className="input" value={specialty} onChange={(e) => setSpecialty(e.target.value)}>
                    {SPECIALTIES.map((s) => (
                        <option key={s} value={s}>{s}</option>
                    ))}
                </select>
            </div>

            <div>
                <label className="label">Date souhaitée</label>
                <input type="date" className="input" value={date} onChange={(e) => setDate(e.target.value)} />
            </div>

            <div>
                <label className="label">Créneau horaire</label>
                <SlotPicker value={slot} onChange={setSlot} />
            </div>

            <div>
                <label className="label">Remarque (optionnel)</label>
                <input
                    type="text"
                    className="input"
                    placeholder="Ex. Disponibilité le matin uniquement..."
                    value={remark}
                    onChange={(e) => setRemark(e.target.value)}
                />
            </div>

            {message && <div className="success-box">{message}</div>}

            <button className="btn btn-primary btn-full" onClick={handleSubmit}>Demander</button>
        </div>
    )
}
