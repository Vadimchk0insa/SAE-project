import { useState } from 'react'
import { savePreferences } from '../api/appointmentsApi'
import Topbar from '../components/Topbar'

export default function PreferencesPage() {
  const [text, setText] = useState('Créneau le matin de préférence, continuité avec Dr Martin si disponible.')
  const [message, setMessage] = useState('')

  async function handleSave() {
    setMessage(await savePreferences(text))
  }

  return (
    <>
      <Topbar title="Mes préférences" />
      <div className="page-body" style={{ maxWidth: 560 }}>
        <div className="card big-card">
          <div>
            <h2>Mes préférences</h2>
            <p className="subtitle">Le planificateur essaie de les respecter (elles ne sont pas obligatoires).</p>
          </div>

          <div>
            <label className="label">Préférences</label>
            <textarea className="input textarea" rows="5" value={text} onChange={(e) => setText(e.target.value)} />
          </div>

          {message && <div className="success-box">{message}</div>}

          <button className="btn btn-primary" onClick={handleSave}>Enregistrer</button>
        </div>
      </div>
    </>
  )
}
