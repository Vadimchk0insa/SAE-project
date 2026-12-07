import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { Users, Stethoscope, DoorOpen, Clock, Play } from 'lucide-react'
import { getDashboardData } from '../api/dashboardApi'
import Topbar from '../components/Topbar'
import StatusBadge from '../components/StatusBadge'

function getToday() {
    const text = new Date().toLocaleDateString('fr-FR', {
        weekday: 'long', day: 'numeric', month: 'long', year: 'numeric',
    })
    return text.charAt(0).toUpperCase() + text.slice(1)
}

export default function DashboardPage() {
    const navigate = useNavigate()
    const [data, setData] = useState(null) // null = not loaded yet

    // Runs once when the page opens: load the data
    useEffect(() => {
        getDashboardData().then((result) => setData(result))
    }, [])

    // While loading, show a message
    if (data === null) {
        return (
            <>
                <Topbar title="Tableau de bord" />
                <p className="empty-page">Chargement...</p>
            </>
        )
    }

    return (
        <>
            <Topbar title="Tableau de bord">{getToday()}</Topbar>

            <div className="page-body">
                {/* 4 small cards with numbers */}
                <div className="stats-grid">
                    <div className="card stat-card">
                        <div className="stat-top">
                            <span>Patients</span>
                            <Users size={16} color="#0EA5A4" />
                        </div>
                        <div className="stat-bottom">
                            <span className="stat-number">{data.stats.patients}</span>
                            <span className="stat-small">+6 cette semaine</span>
                        </div>
                    </div>

                    <div className="card stat-card">
                        <div className="stat-top">
                            <span>Praticiens</span>
                            <Stethoscope size={16} color="#0EA5A4" />
                        </div>
                        <div className="stat-bottom">
                            <span className="stat-number">{data.stats.praticiens}</span>
                            <span className="stat-small">15 actifs aujourd'hui</span>
                        </div>
                    </div>

                    <div className="card stat-card">
                        <div className="stat-top">
                            <span>Salles</span>
                            <DoorOpen size={16} color="#0EA5A4" />
                        </div>
                        <div className="stat-bottom">
                            <span className="stat-number">{data.stats.salles}</span>
                            <span className="stat-small">4 salles d'imagerie</span>
                        </div>
                    </div>

                    <div className="card stat-card">
                        <div className="stat-top">
                            <span>Parcours à planifier</span>
                            <Clock size={16} color="#B45309" />
                        </div>
                        <div className="stat-bottom">
                            <span className="stat-number">{data.stats.parcoursAPlanifier}</span>
                            <StatusBadge statut="A_PLANIFIER" />
                        </div>
                    </div>
                </div>

                {/* Active planning */}
                <div className="card plan-card">
                    <div className="row-between">
                        <div className="row-left">
                            <h2 className="card-title">Planning actif</h2>
                            <StatusBadge statut="PLANIFIE" />
                        </div>
                        <button className="btn btn-primary" onClick={() => navigate('/admin/planification')}>
                            <Play size={15} />
                            Lancer la planification
                        </button>
                    </div>

                    <div className="plan-info">
                        <div>
                            <div className="info-label">Nom du planning</div>
                            <div className="info-value">{data.planningActif.nom}</div>
                        </div>
                        <div>
                            <div className="info-label">Période couverte</div>
                            <div className="info-value">{data.planningActif.periode}</div>
                        </div>
                        <div>
                            <div className="info-label">Solveur utilisé</div>
                            <div className="info-value">{data.planningActif.solveur}</div>
                        </div>
                        <div>
                            <div className="info-label">Taux d'occupation</div>
                            <div className="info-value">{data.planningActif.tauxOccupation}</div>
                        </div>
                        <div>
                            <div className="info-label">Dernière génération</div>
                            <div className="info-value">{data.planningActif.derniereGeneration}</div>
                        </div>
                    </div>
                </div>

                {/* Table of recent parcours */}
                <div className="card">
                    <div className="card-header">
                        <h3>Aperçu des parcours récents</h3>
                        <Link to="/admin/parcours">Voir tous les parcours →</Link>
                    </div>

                    <div className="table-wrap">
                        <table className="table">
                            <thead>
                                <tr>
                                    <th>Patient</th>
                                    <th>Séquence d'étapes</th>
                                    <th>Praticien référent</th>
                                    <th>Prioritaire</th>
                                    <th>Statut</th>
                                </tr>
                            </thead>
                            <tbody>
                                {/* One table row for each parcours in the list */}
                                {data.parcoursRecents.map((p) => (
                                    <tr key={p.patient}>
                                        <td className="bold">{p.patient}</td>
                                        <td>{p.etapes}</td>
                                        <td>{p.praticien}</td>
                                        <td>{p.prioritaire ? 'Oui' : 'Non'}</td>
                                        <td><StatusBadge statut={p.statut} /></td>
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
