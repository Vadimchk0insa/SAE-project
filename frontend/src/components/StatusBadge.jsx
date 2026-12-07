// Turns a status from the database into a colored label
export default function StatusBadge({ statut }) {
    if (statut === 'PLANIFIE') {
        return <span className="badge badge-green">Planifié</span>
    }
    if (statut === 'A_PLANIFIER') {
        return <span className="badge badge-orange">À planifier</span>
    }
    if (statut === 'INFAISABLE') {
        return <span className="badge badge-red">Infaisable</span>
    }
    return <span className="badge">{statut}</span>
}
