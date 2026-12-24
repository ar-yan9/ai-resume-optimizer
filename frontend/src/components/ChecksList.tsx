import type { Check } from '../types'

const LABELS: Record<Check['status'], string> = {
  pass: 'OK',
  warn: 'Check',
  fail: 'Missing',
  info: 'Note',
}

export function ChecksList({ checks }: { checks: Check[] }) {
  return (
    <section className="card">
      <h2>Resume checks</h2>
      <ul className="checks">
        {checks.map((check) => (
          <li key={check.id} className={`check check-${check.status}`}>
            <span className="check-badge">{LABELS[check.status]}</span>
            <span className="check-body">
              <span className="check-label">{check.label}</span>
              <span className="check-detail">{check.detail}</span>
            </span>
          </li>
        ))}
      </ul>
    </section>
  )
}
