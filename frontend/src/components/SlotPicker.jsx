import { SLOTS } from '../api/appointmentsApi'

// The 4 time slot buttons. The chosen slot is kept by the parent page
export default function SlotPicker({ value, onChange }) {
    return (
        <div className="slot-grid">
            {SLOTS.map((slot) => (
                <button
                    type="button"
                    key={slot}
                    className={slot === value ? 'slot-choice selected' : 'slot-choice'}
                    onClick={() => onChange(slot)}
                >
                    {slot}
                </button>
            ))}
        </div>
    )
}
