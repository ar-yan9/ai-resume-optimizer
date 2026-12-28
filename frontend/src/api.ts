import type { Analysis } from './types'

const API_BASE = (import.meta.env.VITE_API_BASE ?? '').replace(/\/$/, '')

export class ApiError extends Error {
  readonly status: number

  constructor(message: string, status: number) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}

async function post(
  path: string,
  body: BodyInit,
  signal?: AbortSignal,
  headers?: Record<string, string>,
): Promise<Analysis> {
  let response: Response
  try {
    response = await fetch(`${API_BASE}${path}`, { method: 'POST', body, signal, headers })
  } catch (error) {
    if (error instanceof DOMException && error.name === 'AbortError') throw error
    throw new ApiError('Could not reach the analysis server. Is the backend running on port 8000?', 0)
  }

  if (!response.ok) {
    let message = `The server returned ${response.status}.`
    try {
      const payload = (await response.json()) as { detail?: unknown }
      if (typeof payload.detail === 'string') message = payload.detail
      else if (Array.isArray(payload.detail) && payload.detail.length > 0) {
        message = 'That request was rejected. Check the resume file and the job description.'
      }
    } catch {
      // keep the status-based message
    }
    throw new ApiError(message, response.status)
  }

  return (await response.json()) as Analysis
}

export function analyzeFile(file: File, jobDescription: string, signal?: AbortSignal): Promise<Analysis> {
  const form = new FormData()
  form.append('resume', file)
  form.append('job_description', jobDescription)
  return post('/api/analyze', form, signal)
}

export function analyzeText(
  resumeText: string,
  jobDescription: string,
  signal?: AbortSignal,
): Promise<Analysis> {
  return post(
    '/api/analyze-text',
    JSON.stringify({ resume_text: resumeText, job_description: jobDescription }),
    signal,
    { 'Content-Type': 'application/json' },
  )
}
