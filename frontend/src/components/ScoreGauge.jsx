export function ScoreGauge({ score, label = 'ATS Score', size = 136 }) {
  const safeScore = Math.max(0, Math.min(100, Number(score) || 0))
  const strokeWidth = 11
  const radius = (size - strokeWidth) / 2
  const circumference = 2 * Math.PI * radius
  const dashOffset = circumference - (safeScore / 100) * circumference

  let color = '#10b981'
  let tier = 'Strong'
  if (safeScore < 55) {
    color = '#ef4444'
    tier = 'Needs Work'
  } else if (safeScore < 75) {
    color = '#f59e0b'
    tier = 'Good'
  }

  return (
    <div className="gauge-wrap">
      <svg width={size} height={size} className="gauge-svg">
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="none"
          stroke="rgba(148, 163, 184, 0.2)"
          strokeWidth={strokeWidth}
        />
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="none"
          stroke={color}
          strokeWidth={strokeWidth}
          strokeDasharray={circumference}
          strokeDashoffset={dashOffset}
          strokeLinecap="round"
          transform={`rotate(-90 ${size / 2} ${size / 2})`}
          style={{ transition: 'stroke-dashoffset 0.6s ease, stroke 0.3s ease' }}
        />
        <text x="50%" y="47%" textAnchor="middle" className="gauge-number">
          {Math.round(safeScore)}
        </text>
        <text x="50%" y="64%" textAnchor="middle" className="gauge-tier" fill={color}>
          {tier}
        </text>
      </svg>
      <span className="gauge-label">{label}</span>
    </div>
  )
}
