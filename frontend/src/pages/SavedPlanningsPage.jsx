import { useEffect, useState } from 'react'
import { getSavedPlannings, activatePlanning } from '../api/planningApi'
import Topbar from '../components/Topbar'

export default function SavedPlanningsPage() {
  const [plannings, setPlannings] = useState([])

  async function load() {
    setPlannings(await getSavedPlannings())
  }

  useEffect(() => {
    load()
  }, [])

  async function handleActivate(id) {
    await activatePlanning(id)
    load()
  }

  return (
    <>
      <Topbar title="Plannings sauvegardés" />

      <div className="page-body">
        <div className="card" style={{ overflow: 'hidden' }}>
          <div className="table-wrap">
            <table className="table">
              <thead>
                <tr>
                  <th>Nom</th>
                  <th>Date</th>
                  <th>Instance</th>
                  <th>Méthode</th>
                  <th>Valeur objectif</th>
                  <th>Statut</th>
                  <th className="text-right">Action</th>
                </tr>
              </thead>
              <tbody>
                {plannings.map((p) => (
                  <tr key={p.id}>
                    <td className="bold">{p.nom}</td>
                    <td>{p.date}</td>
                    <td>{p.dataset}</td>
                    <td>{p.methode}</td>
                    <td>{p.objectif}</td>
                    <td>
                      {p.actif ? <span className="badge badge-green">Actif</span> : <span className="no">Inactif</span>}
                    </td>
                    <td className="text-right">
                      {!p.actif && (
                        <button className="btn btn-secondary btn-small" onClick={() => handleActivate(p.id)}>
                          Activer
                        </button>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </>
  )
}
