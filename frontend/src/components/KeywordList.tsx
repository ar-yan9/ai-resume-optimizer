import type { Keyword } from '../types'

interface Props {
  title: string
  items: Keyword[]
  tone: 'matched' | 'missing'
  emptyText: string
}

export function KeywordList({ title, items, tone, emptyText }: Props) {
  return (
    <section className="card" aria-label={title}>
      <h2>{title}</h2>
      {items.length === 0 ? (
        <p className="muted">{emptyText}</p>
      ) : (
        <ul className={`chips chips-${tone}`}>
          {items.map((item) => (
            <li key={item.term} className="chip">
              <span className="chip-term">{item.term}</span>
              {item.weight > 1 && (
                <span className="chip-weight" title={`Appears ${item.weight} times in the job description`}>
                  ×{item.weight}
                </span>
              )}
            </li>
          ))}
        </ul>
      )}
    </section>
  )
}
