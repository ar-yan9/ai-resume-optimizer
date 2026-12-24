import type { Phrases } from '../types'

export function PhraseList({ phrases }: { phrases: Phrases }) {
  if (phrases.total === 0) return null
  return (
    <section className="card">
      <h2>Two-word phrases</h2>
      <p className="muted">
        {phrases.matched_total} of {phrases.total} adjacent word pairs from the job description also
        appear side by side in your resume. This is plain adjacency, not phrase understanding.
      </p>
      <div className="phrase-groups">
        <div>
          <h3>Present</h3>
          {phrases.matched.length === 0 ? (
            <p className="muted">None.</p>
          ) : (
            <ul className="chips chips-matched">
              {phrases.matched.map((phrase) => (
                <li key={phrase} className="chip">
                  <span className="chip-term">{phrase}</span>
                </li>
              ))}
            </ul>
          )}
        </div>
        <div>
          <h3>Not found</h3>
          {phrases.missing.length === 0 ? (
            <p className="muted">None.</p>
          ) : (
            <ul className="chips chips-missing">
              {phrases.missing.map((phrase) => (
                <li key={phrase} className="chip">
                  <span className="chip-term">{phrase}</span>
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>
    </section>
  )
}
