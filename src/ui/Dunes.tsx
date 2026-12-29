/** The dunes at dusk without a car, for a car whose 3D likeness isn't built yet */
export function Dunes() {
  const ridge = (y: number, lift: number) => `M0 ${y} C 260 ${y - lift}, 420 ${y + lift * 0.5}, 760 ${y - lift * 0.4} S 1240 ${y - lift * 1.1}, 1600 ${y - lift * 0.2}`
  return (
    <svg className="dunes" viewBox="0 0 1600 900" preserveAspectRatio="xMidYMax slice" aria-hidden="true">
      <defs>
        <linearGradient id="dusk" x2="0" y2="1"><stop offset="0.1" stopColor="#0e0b22" /><stop offset="0.45" stopColor="#3a1a3c" /><stop offset="0.72" stopColor="#b34a24" /></linearGradient>
        <radialGradient id="glow"><stop stopColor="#ffb066" stopOpacity="0.75" /><stop offset="1" stopColor="#ff8a4a" stopOpacity="0" /></radialGradient>
      </defs>
      <rect width="1600" height="900" fill="url(#dusk)" />
      <circle cx="1130" cy="585" r="330" fill="url(#glow)" />
      <circle cx="1130" cy="585" r="62" fill="#ffd9a0" />
      {[[620, 46, '#6d2b2f'], [690, 60, '#4a1d30'], [775, 66, '#2b1429']].map(([y, lift, fill]) => (
        <g key={y as number}>
          <path d={`${ridge(y as number, lift as number)} V900 H0 Z`} fill={fill as string} />
          {[14, 30, 48].map((d) => <path key={d} d={ridge((y as number) + d, lift as number)} fill="none" stroke="#f6dcc0" strokeOpacity={0.2 - d * 0.003} strokeWidth="1.5" />)}
        </g>
      ))}
    </svg>
  )
}
