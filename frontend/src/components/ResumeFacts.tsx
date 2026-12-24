import type { ResumeFacts as Facts } from '../types'

const MAX_LINKS = 3

export function ResumeFacts({ facts }: { facts: Facts }) {
  const shownLinks = facts.links.slice(0, MAX_LINKS)
  const hiddenLinks = facts.links.length - shownLinks.length

  return (
    <section className="card">
      <h2>What was read from the resume</h2>
      <dl className="facts">
        <div>
          <dt>Source</dt>
          <dd>{facts.file_name ?? 'Pasted text'}</dd>
        </div>
        <div>
          <dt>Format</dt>
          <dd>{facts.file_type.toUpperCase()}</dd>
        </div>
        <div>
          <dt>Words</dt>
          <dd>{facts.words}</dd>
        </div>
        <div>
          <dt>Email found</dt>
          <dd>{facts.emails[0] ?? 'None'}</dd>
        </div>
        <div>
          <dt>Phone found</dt>
          <dd>{facts.phones[0] ?? 'None'}</dd>
        </div>
        <div>
          <dt>Links found</dt>
          <dd>
            {facts.links.length === 0
              ? 'None'
              : shownLinks.join(', ') + (hiddenLinks > 0 ? ` and ${hiddenLinks} more` : '')}
          </dd>
        </div>
      </dl>
    </section>
  )
}
