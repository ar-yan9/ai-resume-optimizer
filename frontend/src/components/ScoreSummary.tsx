import type { Score } from '../types'

export function ScoreSummary({ score }: { score: Score }) {
  return (
    <section className="card" aria-labelledby="score-heading">
      <h2 id="score-heading">Keyword coverage</h2>
      <div className="stats">
        <div className="stat">
          <span className="stat-value">{score.weighted_overlap}%</span>
          <span className="stat-label">weighted overlap</span>
          <span className="stat-hint">
            {score.matched_weight} of {score.total_weight} job keyword mentions
          </span>
        </div>
        <div className="stat">
          <span className="stat-value">{score.keyword_overlap}%</span>
          <span className="stat-label">distinct keywords</span>
          <span className="stat-hint">
            {score.matched_keywords} of {score.total_keywords} different words
          </span>
        </div>
      </div>
      <p className="muted">
        This is a word-overlap figure between two documents. It is not an ATS score and it does not
        predict whether anyone hires you.
      </p>
    </section>
  )
}
