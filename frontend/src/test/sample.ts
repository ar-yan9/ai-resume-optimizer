import type { Analysis } from '../types'

export const sampleAnalysis: Analysis = {
  resume: {
    file_name: 'resume.pdf',
    file_type: 'pdf',
    characters: 1200,
    words: 210,
    emails: ['aryan@example.com'],
    phones: ['+91 98765 43210'],
    links: ['github.com/ar-yan9'],
    sections: [
      { name: 'experience', label: 'Experience', word_count: 60, matched_keywords: 4 },
      { name: 'skills', label: 'Skills', word_count: 25, matched_keywords: 6 },
    ],
  },
  score: {
    keyword_overlap: 50,
    weighted_overlap: 66.7,
    matched_keywords: 4,
    total_keywords: 8,
    matched_weight: 6,
    total_weight: 9,
  },
  matched: [
    { term: 'python', weight: 3 },
    { term: 'fastapi', weight: 1 },
  ],
  missing: [{ term: 'kubernetes', weight: 2 }],
  phrases: { matched: ['machine learning'], missing: ['docker compose'], total: 2, matched_total: 1 },
  checks: [
    { id: 'email', label: 'Email address is on the resume', status: 'pass', detail: 'aryan@example.com' },
    { id: 'links', label: 'GitHub or LinkedIn link', status: 'warn', detail: 'No GitHub link found.' },
  ],
  disclaimers: [
    'This score is keyword overlap between your resume and this job description. It is not a real ATS score and it does not predict hiring outcomes.',
  ],
  warnings: [],
}
