import { render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'
import { KeywordList } from './KeywordList'

describe('KeywordList', () => {
  it('shows the job description weight only when a word repeats', () => {
    render(
      <KeywordList
        title="Keywords missing"
        tone="missing"
        emptyText="None"
        items={[
          { term: 'python', weight: 3 },
          { term: 'fastapi', weight: 1 },
        ]}
      />,
    )

    expect(screen.getByText('python')).toBeInTheDocument()
    expect(screen.getByText('×3')).toBeInTheDocument()
    expect(screen.queryByText('×1')).not.toBeInTheDocument()
  })

  it('explains an empty list', () => {
    render(<KeywordList title="Keywords" tone="matched" emptyText="Nothing here" items={[]} />)
    expect(screen.getByText('Nothing here')).toBeInTheDocument()
  })
})
