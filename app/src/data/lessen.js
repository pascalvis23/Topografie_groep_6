// Alle lessen bij elkaar. provinces.js (generate_maps.py) en europa.js
// (generate_europa.py) zijn gegenereerd; pas die bestanden niet met de hand aan.
import { lessen as groep6 } from './provinces'
import { lessen as groep7 } from './europa'

export const lessen = [
  ...groep6.map(l => ({ ...l, groep: 6, nummer: l.id })),
  ...groep7,
]

// Plaatsen met een stip op de kaart die je kunt oefenen (water en streek zijn alleen labels)
export const stippen = (les) =>
  les.plaatsen.filter(p => p.type === 'stad' || p.type === 'eiland' || p.type === 'land')
