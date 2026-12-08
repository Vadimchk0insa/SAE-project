import { useState } from 'react'
import { runPlanning, savePlanning } from '../api/planningApi'
import { DAYS_LONG, WEEK_LABEL } from '../config/week'
import Topbar from '../components/Topbar'
import StatusBadge from '../components/StatusBadge'
import WeekCalendar from '../components/WeekCalendar'

const DATASETS = ['small', 'medium', 'large']
const METHODS = ['Gurobi', 'Heuristique']
const HOURS = ['08:30', '09:30', '10:30', '14:00', '15:00']
const RESOURCES = ['Dr Martin', 'Dr Leroy', 'Salle A1', 'Salle B2', 'IRM', 'Échographe']

// The 6 weights of the objective function (from 0 to 1)
const WEIGHT_LIST = [
  { key: 'delai', label: 'Délai global' },
  { key: 'attente', label: "Temps d'attente" },
  { key: 'continuite', label: 'Continuité praticien' },
  { key: 'preferences', label: 'Préférences' },
  { key: 'equilibre', label: 'Équilibre charge' },
  { key: 'utilisation', label: 'Utilisation ressources' },
]
const START_WEIGHTS = { delai: 0.8, attente: 0.9, continuite: 0.7, preferences: 0.5, equilibre: 0.6, utilisation: 0.6 }

export default function PlanificationPage() {
  // ----- parameters -----
  const [dataset, setDataset] = useState('small')
  const [method, setMethod] = useState('Gurobi')
  const [weights, setWeights] = useState(START_WEIGHTS)
  const [simulateInfeasible, setSimulateInfeasible] = useState(false)

  // ----- result -----
  const [status, setStatus] = useState('idle') // 'idle' | 'running' | 'done' | 'infeasible'
  const [result, setResult] = useState(null)
  const [message, setMessage] = useState('')

  // ----- calendar -----
  const [tab, setTab] = useState('jour') // 'jour' | 'ressource' | 'patient'
  const [filter, setFilter] = useState('')

  async function handleRun() {
    setStatus('running')
    setMessage('')
    const res = await runPlanning({ dataset, method, weights, simulateInfeasible })
    setResult(res)
    setStatus(res.status === 'INFAISABLE' ? 'infeasible' : 'done')
  }

  async function handleSave(makeActive) {
    await savePlanning({ dataset, methode: method, objectif: result.valeurObjectif }, makeActive)
    setMessage(makeActive ? 'Planning activé.' : 'Planning sauvegardé.')
  }

  function changeTab(newTab) {
    setTab(newTab)
    setFilter('')
  }

  // ----- what the calendar shows, depending on the tab -----
  let appointments = []
  let filterOptions = []
  let lineOf // text under the title of each chip

  if (result && result.appointments) {
    appointments = result.appointments

    if (tab === 'ressource') {
      filterOptions = RESOURCES
      const chosen = filter || RESOURCES[0]
      appointments = appointments.filter((a) =>
        [a.praticien, a.salle, a.equipement].includes(chosen)
      )
      lineOf = (a) => a.type + ' · ' + a.salle
    }
    if (tab === 'patient') {
      filterOptions = [...new Set(appointments.map((a) => a.patient))] // unique patients
      const chosen = filter || filterOptions[0]
      appointments = appointments.filter((a) => a.patient === chosen)
      lineOf = (a) => a.type + ' · ' + a.praticien
    }
  }

  return (
    <>
      <Topbar title="Planification">
        Instance active : <strong>Dataset_{dataset}</strong>
      </Topbar>

      <div className="page-body">
        {/* Red banner when the problem has no solution */}
        {status === 'infeasible' && (
          <div className="alert-banner">
            <div>
              <StatusBadge statut="INFAISABLE" /> {result.message}
              <br />
              <small>{result.details}</small>
            </div>
          </div>
        )}

        <div className="plan-top">
          {/* ===== Left: parameters ===== */}
          <div className="card panel">
            <div className="row-between">
              <h2>Paramètres</h2>
              <div className="seg-group">
                {DATASETS.map((d) => (
                  <button
                    key={d}
                    className={d === dataset ? 'seg-item active' : 'seg-item'}
                    onClick={() => setDataset(d)}
                  >
                    {d}
                  </button>
                ))}
              </div>
            </div>

            <div className="row-between">
              <span className="small-label">Méthode de résolution</span>
              <div className="seg-group">
                {METHODS.map((m) => (
                  <button
                    key={m}
                    className={m === method ? 'seg-item active' : 'seg-item'}
                    onClick={() => setMethod(m)}
                  >
                    {m}
                  </button>
                ))}
              </div>
            </div>

            <div className="weights-grid">
              {WEIGHT_LIST.map((w) => (
                <div key={w.key}>
                  <div className="slider-head">
                    <span>{w.label}</span>
                    <strong>{weights[w.key].toFixed(1)}</strong>
                  </div>
                  <input
                    type="range"
                    className="slider"
                    min="0"
                    max="1"
                    step="0.1"
                    value={weights[w.key]}
                    onChange={(e) => setWeights({ ...weights, [w.key]: Number(e.target.value) })}
                  />
                </div>
              ))}
            </div>

            {/* Test option for the demo "cas infaisable". Remove when the backend is ready. */}
            <label className="check-row">
              <input
                type="checkbox"
                checked={simulateInfeasible}
                onChange={(e) => setSimulateInfeasible(e.target.checked)}
              />
              Test : simuler une instance infaisable
            </label>

            <button className="btn btn-primary btn-full" disabled={status === 'running'} onClick={handleRun}>
              {status === 'running' ? 'Calcul en cours...' : 'Lancer'}
            </button>
          </div>

          {/* ===== Right: results ===== */}
          <div className="card panel">
            <div className="row-between">
              <div className="row-left">
                <h2>Résultats</h2>
                {status === 'done' && <StatusBadge statut="PLANIFIE" />}
                {status === 'infeasible' && <StatusBadge statut="INFAISABLE" />}
              </div>
              {status === 'done' && (
                <div className="buttons-row">
                  <button className="btn btn-secondary btn-small" onClick={() => handleSave(false)}>Sauvegarder</button>
                  <button className="btn btn-primary btn-small" onClick={() => handleSave(true)}>Activer ce planning</button>
                </div>
              )}
            </div>

            {status === 'idle' && <p className="empty-page">Choisissez les paramètres puis cliquez sur « Lancer ».</p>}
            {status === 'running' && <p className="empty-page">Le solveur travaille...</p>}
            {status === 'infeasible' && <p className="empty-page">Aucun planning réalisable.</p>}

            {status === 'done' && (
              <>
                <div className="kpi-grid">
                  <div className="kpi"><div className="kpi-label">Temps d'exécution</div><div className="kpi-value">{result.tempsExecution}</div></div>
                  <div className="kpi"><div className="kpi-label">Valeur objectif</div><div className="kpi-value">{result.valeurObjectif}</div></div>
                  <div className="kpi"><div className="kpi-label">Temps d'attente moy.</div><div className="kpi-value">{result.attenteMoyenne}</div></div>
                  <div className="kpi"><div className="kpi-label">Taux d'occupation</div><div className="kpi-value">{result.tauxOccupation}</div></div>
                  <div className="kpi"><div className="kpi-label">Délai global moyen</div><div className="kpi-value">{result.delaiGlobal}</div></div>
                </div>
                {message && <div className="success-box">{message}</div>}
                <div className="result-footer">
                  <span>100 % des étapes obligatoires affectées sans conflit</span>
                  <span>Gap d'optimalité : {result.gap}</span>
                </div>
              </>
            )}
          </div>
        </div>

        {/* ===== Bottom: calendar with 3 views ===== */}
        <div className="card" style={{ overflow: 'hidden' }}>
          <div className="cal-top">
            <div className="cal-tabs">
              <button className={tab === 'jour' ? 'cal-tab active' : 'cal-tab'} onClick={() => changeTab('jour')}>Par jour</button>
              <button className={tab === 'ressource' ? 'cal-tab active' : 'cal-tab'} onClick={() => changeTab('ressource')}>Par ressource</button>
              <button className={tab === 'patient' ? 'cal-tab active' : 'cal-tab'} onClick={() => changeTab('patient')}>Par patient</button>
            </div>
            <div className="cal-tools">
              {filterOptions.length > 0 && (
                <select
                  className="input"
                  value={filter || filterOptions[0]}
                  onChange={(e) => setFilter(e.target.value)}
                >
                  {filterOptions.map((o) => (
                    <option key={o} value={o}>{o}</option>
                  ))}
                </select>
              )}
              <span>{WEEK_LABEL}</span>
            </div>
          </div>

          {status === 'done' ? (
            <WeekCalendar days={DAYS_LONG} hours={HOURS} appointments={appointments} lineOf={lineOf} />
          ) : (
            <p className="empty-page">Le calendrier apparaît après avoir lancé la planification.</p>
          )}
        </div>
      </div>
    </>
  )
}
