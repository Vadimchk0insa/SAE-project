import Topbar from '../components/Topbar'
import RequestCard from '../components/RequestCard'

// Page "Demander un rendez-vous" (same card as on "Mon parcours")
export default function RequestPage() {
  return (
    <>
      <Topbar title="Demander un rendez-vous" />
      <div className="page-body" style={{ maxWidth: 560 }}>
        <RequestCard />
      </div>
    </>
  )
}
