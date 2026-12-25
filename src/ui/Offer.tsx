import { HYBRID_OFFER_ENDS, hybridOfferOpen } from '../data'

/** Counts down to the end of the hybrid introductory price, then disappears. */
export function Offer({ now }: { now: number }) {
  if (!hybridOfferOpen(now)) return null
  const s = Math.max(0, Math.floor((HYBRID_OFFER_ENDS - now) / 1000))
  const parts: [number, string][] = [[Math.floor(s / 86400), 'days'], [Math.floor(s / 3600) % 24, 'hours'], [Math.floor(s / 60) % 60, 'min'], [s % 60, 'sec']]
  return (
    <aside className="offer" aria-label="Hybrid introductory price">
      <p><strong>Hybrid introductory prices end soon.</strong> They cover cars delivered by 31 December 2026, 23:59 IST.</p>
      <div className="clock" role="timer" aria-label={`${parts[0][0]} days and ${parts[1][0]} hours left`}>
        {parts.map(([n, unit]) => (
          <span key={unit} aria-hidden="true"><b>{String(n).padStart(2, '0')}</b><i>{unit}</i></span>
        ))}
      </div>
    </aside>
  )
}
