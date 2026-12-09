// Labels for the demo week
export const WEEK_LABEL = 'Semaine du 07 au 11 Décembre 2026'

// Single source of truth for the calendar rows AND the bookable slots.
// Every page that shows a WeekCalendar, and every slot offered in
// SlotPicker (via appointmentsApi.SLOTS), must use THIS list - otherwise an
// appointment booked at a time with no matching row just never shows up.
export const HOURS = ['08:30', '09:30', '10:30', '11:30', '14:00', '15:00', '16:00']
export const DAYS_LONG = ['Lundi 07/12', 'Mardi 08/12', 'Mercredi 09/12', 'Jeudi 10/12', 'Vendredi 11/12']
export const DAYS_SHORT = ['Lun 07/12', 'Mar 08/12', 'Mer 09/12', 'Jeu 10/12', 'Ven 11/12']
export const DAYS_FULL = [
    'Lundi 07 Décembre 2026',
    'Mardi 08 Décembre 2026',
    'Mercredi 09 Décembre 2026',
    'Jeudi 10 Décembre 2026',
    'Vendredi 11 Décembre 2026',
]