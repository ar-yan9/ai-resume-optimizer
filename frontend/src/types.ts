export type CheckStatus = 'pass' | 'warn' | 'fail' | 'info'

export interface Section {
  name: string
  label: string
  word_count: number
  matched_keywords: number
}

export interface Keyword {
  term: string
  weight: number
}

export interface Score {
  keyword_overlap: number
  weighted_overlap: number
  matched_keywords: number
  total_keywords: number
  matched_weight: number
  total_weight: number
}

export interface ResumeFacts {
  file_name: string | null
  file_type: string
  characters: number
  words: number
  emails: string[]
  phones: string[]
  links: string[]
  sections: Section[]
}

export interface Check {
  id: string
  label: string
  status: CheckStatus
  detail: string
}

export interface Phrases {
  matched: string[]
  missing: string[]
  total: number
  matched_total: number
}

export interface Analysis {
  resume: ResumeFacts
  score: Score
  matched: Keyword[]
  missing: Keyword[]
  phrases: Phrases
  checks: Check[]
  disclaimers: string[]
  warnings: string[]
}
