import { afterEach, describe, expect, it, vi } from 'vitest'
import { analyzeFile, analyzeText, ApiError } from './api'
import { sampleAnalysis } from './test/sample'

function mockFetch(response: Partial<Response> & { json?: () => Promise<unknown> }) {
  const spy = vi.fn().mockResolvedValue(response as Response)
  vi.stubGlobal('fetch', spy)
  return spy
}

afterEach(() => {
  vi.unstubAllGlobals()
  vi.restoreAllMocks()
})

describe('api', () => {
  it('posts the file and job description as multipart form data', async () => {
    const spy = mockFetch({ ok: true, status: 200, json: async () => sampleAnalysis })
    const file = new File(['resume text'], 'resume.pdf', { type: 'application/pdf' })

    const result = await analyzeFile(file, 'We need Python and FastAPI')

    expect(result.score.weighted_overlap).toBe(66.7)
    const [url, init] = spy.mock.calls[0] as [string, RequestInit]
    expect(url).toBe('/api/analyze')
    expect(init.method).toBe('POST')
    const body = init.body as FormData
    expect(body.get('resume')).toBeInstanceOf(File)
    expect(body.get('job_description')).toBe('We need Python and FastAPI')
  })

  it('posts pasted text as JSON', async () => {
    const spy = mockFetch({ ok: true, status: 200, json: async () => sampleAnalysis })

    await analyzeText('resume body', 'job body')

    const [url, init] = spy.mock.calls[0] as [string, RequestInit]
    expect(url).toBe('/api/analyze-text')
    expect(init.body).toBe(JSON.stringify({ resume_text: 'resume body', job_description: 'job body' }))
  })

  it('sends JSON with a JSON content type so FastAPI can parse it', async () => {
    const spy = mockFetch({ ok: true, status: 200, json: async () => sampleAnalysis })

    await analyzeText('resume body', 'job body')

    const [, init] = spy.mock.calls[0] as [string, RequestInit]
    const headers = new Headers(init.headers)
    expect(headers.get('Content-Type')).toBe('application/json')
  })

  it('leaves the content type unset for multipart uploads', async () => {
    const spy = mockFetch({ ok: true, status: 200, json: async () => sampleAnalysis })
    const file = new File(['resume text'], 'resume.txt', { type: 'text/plain' })

    await analyzeFile(file, 'We need Python')

    const [, init] = spy.mock.calls[0] as [string, RequestInit]
    const headers = new Headers(init.headers)
    expect(headers.get('Content-Type')).toBeNull()
  })

  it('surfaces the server detail message', async () => {
    mockFetch({
      ok: false,
      status: 422,
      json: async () => ({ detail: 'This PDF has no selectable text.' }),
    })

    await expect(analyzeText('resume', 'job')).rejects.toThrowError(
      new ApiError('This PDF has no selectable text.', 422),
    )
  })

  it('reports an unreachable backend clearly', async () => {
    vi.stubGlobal('fetch', vi.fn().mockRejectedValue(new TypeError('Failed to fetch')))

    await expect(analyzeText('resume', 'job')).rejects.toThrowError(/backend running/i)
  })
})
