import { Fragment } from 'react'

// Weekly calendar (used on the Planification page and on the Praticien page).
//
//  days         = column titles, example ['Lun 07/12', ...]
//  hours        = row titles, example ['08:30', '09:30']
//  appointments = list of appointments (see api/appointmentsApi.js)
//  lineOf       = (optional) function that gives the 2nd line of text of a chip
//  selectedId   = (optional) id of the highlighted appointment
//  onSelect     = (optional) function called when a chip is clicked
export default function WeekCalendar({ days, hours, appointments, lineOf, selectedId, onSelect }) {
    // Text under the title of the chip. By default: doctor + room + equipment.
    function getLine(a) {
        if (lineOf) return lineOf(a)
        return a.praticien + ' · ' + a.salle + (a.equipement ? ' · ' + a.equipement : '')
    }

    return (
        <div className="week-grid">
            {/* First row: titles of the columns */}
            <div className="week-head">Heure</div>
            {days.map((day) => (
                <div key={day} className="week-head">{day}</div>
            ))}

            {/* One row for each hour */}
            {hours.map((hour) => (
                <Fragment key={hour}>
                    <div className="time-cell">{hour}</div>

                    {days.map((day, dayIndex) => {
                        // appointments that belong to this day and this hour
                        const cellAppointments = appointments.filter(
                            (a) => a.day === dayIndex && a.hour === hour
                        )

                        return (
                            <div key={day} className="slot-cell">
                                {cellAppointments.map((a) => {
                                    let className = 'appt-chip chip-' + a.color
                                    if (onSelect) className += ' clickable'
                                    if (a.id === selectedId) className += ' selected'

                                    return (
                                        <div key={a.id} className={className} onClick={() => onSelect && onSelect(a)}>
                                            <strong>{a.hour} · {a.patient}</strong>
                                            <br />
                                            {getLine(a)}
                                        </div>
                                    )
                                })}
                            </div>
                        )
                    })}
                </Fragment>
            ))}
        </div>
    )
}
