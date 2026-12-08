import { X } from 'lucide-react'

// popup
export default function Modal({ title, onClose, onSave, saveLabel = 'Enregistrer', children }) {
    return (
        // Click on the dark background closes the window
        <div className="modal-backdrop" onClick={onClose}>
            <div className="modal-card" onClick={(e) => e.stopPropagation()}>
                <div className="modal-header">
                    <h2>{title}</h2>
                    <button className="icon-btn plain" onClick={onClose}>
                        <X size={16} />
                    </button>
                </div>

                <div className="modal-body">{children}</div>

                <div className="modal-footer">
                    <button className="btn btn-secondary" onClick={onClose}>Annuler</button>
                    <button className="btn btn-primary" onClick={onSave}>{saveLabel}</button>
                </div>
            </div>
        </div>
    )
}
