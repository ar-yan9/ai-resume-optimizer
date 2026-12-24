import { useRef, useState } from 'react'
import type { ChangeEvent, DragEvent, FormEvent } from 'react'
import { analyzeFile, analyzeText, ApiError } from './api'
import type { Analysis } from './types'
import { ScoreSummary } from './components/ScoreSummary'
import { KeywordList } from './components/KeywordList'
import { SectionTable } from './components/SectionTable'
import { ChecksList } from './components/ChecksList'
import { PhraseList } from './components/PhraseList'
import { ResumeFacts } from './components/ResumeFacts'

const ACCEPTED_EXTENSIONS = ['.pdf', '.docx', '.txt', '.md']
const MAX_BYTES = 8 * 1024 * 1024

type Mode = 'file' | 'text'

function fileProblem(file: File): string | null {
  const name = file.name.toLowerCase()
  if (!ACCEPTED_EXTENSIONS.some((extension) => name.endsWith(extension))) {
    return 'That file type is not supported. Upload a PDF, DOCX or TXT resume.'
  }
  if (file.size > MAX_BYTES) {
    return 'That file is larger than 8 MB. Upload the resume itself.'
  }
  return null
}

export default function App() {
  const [mode, setMode] = useState<Mode>('file')
  const [file, setFile] = useState<File | null>(null)
  const [resumeText, setResumeText] = useState('')
  const [jobDescription, setJobDescription] = useState('')
  const [result, setResult] = useState<Analysis | null>(null)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const [dragging, setDragging] = useState(false)
  const inputRef = useRef<HTMLInputElement>(null)

  function pickFile(next: File | null) {
    if (!next) {
      setFile(null)
      return
    }
    const problem = fileProblem(next)
    if (problem) {
      setError(problem)
      setFile(null)
      return
    }
    setError('')
    setFile(next)
  }

  function onFileInput(event: ChangeEvent<HTMLInputElement>) {
    pickFile(event.target.files?.[0] ?? null)
  }

  function onDrop(event: DragEvent<HTMLDivElement>) {
    event.preventDefault()
    setDragging(false)
    pickFile(event.dataTransfer.files?.[0] ?? null)
  }

  async function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setError('')

    if (jobDescription.trim().length < 30) {
      setError('Paste the job description first. It needs a few sentences to compare against.')
      return
    }
    if (mode === 'file' && !file) {
      setError('Choose a resume file, or switch to pasting the resume text.')
      return
    }
    if (mode === 'text' && resumeText.trim().length < 30) {
      setError('Paste the resume text first. It needs a few sentences to compare against.')
      return
    }

    setBusy(true)
    try {
      const analysis =
        mode === 'file' && file
          ? await analyzeFile(file, jobDescription)
          : await analyzeText(resumeText, jobDescription)
      setResult(analysis)
    } catch (caught) {
      if (caught instanceof ApiError) setError(caught.message)
      else if (caught instanceof Error) setError(caught.message)
      else setError('Something went wrong while analysing the resume.')
      setResult(null)
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="page">
      <header className="site-header">
        <div>
          <h1>AI Resume Optimizer</h1>
          <p className="tagline">
            Compare a resume with a job description and see which words the resume covers. Parsing
            and analysis run on this machine.
          </p>
        </div>
        <span className="badge">Keyword overlap, not an ATS score</span>
      </header>

      <main>
        <form className="card form" onSubmit={onSubmit}>
          <div className="form-grid">
            <div className="form-column">
              <div className="tabs" role="tablist" aria-label="Resume input">
                <button
                  type="button"
                  role="tab"
                  aria-selected={mode === 'file'}
                  className={mode === 'file' ? 'tab active' : 'tab'}
                  onClick={() => setMode('file')}
                >
                  Upload a file
                </button>
                <button
                  type="button"
                  role="tab"
                  aria-selected={mode === 'text'}
                  className={mode === 'text' ? 'tab active' : 'tab'}
                  onClick={() => setMode('text')}
                >
                  Paste text
                </button>
              </div>

              {mode === 'file' ? (
                <div
                  className={dragging ? 'dropzone dragging' : 'dropzone'}
                  onDragOver={(event) => {
                    event.preventDefault()
                    setDragging(true)
                  }}
                  onDragLeave={() => setDragging(false)}
                  onDrop={onDrop}
                >
                  <input
                    ref={inputRef}
                    id="resume-file"
                    type="file"
                    accept={ACCEPTED_EXTENSIONS.join(',')}
                    onChange={onFileInput}
                    className="visually-hidden"
                    aria-label="Resume file"
                  />
                  <p className="dropzone-title">
                    {file ? file.name : 'Drop the resume here, or choose a file'}
                  </p>
                  <p className="muted">PDF, DOCX or TXT. Up to 8 MB.</p>
                  <button type="button" className="button-secondary" onClick={() => inputRef.current?.click()}>
                    Choose file
                  </button>
                </div>
              ) : (
                <label className="field">
                  <span className="field-label">Resume text</span>
                  <textarea
                    value={resumeText}
                    onChange={(event) => setResumeText(event.target.value)}
                    rows={10}
                    placeholder="Paste the resume text here"
                  />
                </label>
              )}
            </div>

            <label className="field">
              <span className="field-label">Job description</span>
              <textarea
                value={jobDescription}
                onChange={(event) => setJobDescription(event.target.value)}
                rows={12}
                placeholder="Paste the job description here"
              />
            </label>
          </div>

          <div className="form-footer">
            <button type="submit" className="button" disabled={busy}>
              {busy ? 'Analysing…' : 'Analyse resume'}
            </button>
            <p className="muted small">
              Nothing leaves this machine. There is no account, no model and no API key.
            </p>
          </div>
        </form>

        <div aria-live="polite" className="results">
          {error && (
            <p className="alert" role="alert">
              {error}
            </p>
          )}

          {result && (
            <>
              {result.warnings.map((warning) => (
                <p className="notice" key={warning}>
                  {warning}
                </p>
              ))}

              <div className="score-row">
                <ScoreSummary score={result.score} />
                <ResumeFacts facts={result.resume} />
              </div>

              <div className="two-col">
                <KeywordList
                  title="Keywords the resume covers"
                  items={result.matched}
                  tone="matched"
                  emptyText="No job keywords were found in the resume."
                />
                <KeywordList
                  title="Keywords missing from the resume"
                  items={result.missing}
                  tone="missing"
                  emptyText="Every job keyword appears in the resume."
                />
              </div>

              <SectionTable sections={result.resume.sections} />
              <PhraseList phrases={result.phrases} />
              <ChecksList checks={result.checks} />

              <section className="card disclaimer">
                <h2>What this result means</h2>
                <ul>
                  {result.disclaimers.map((line) => (
                    <li key={line}>{line}</li>
                  ))}
                </ul>
              </section>
            </>
          )}
        </div>
      </main>

      <footer className="site-footer">
        <p className="muted small">
          Built as a learning project. It reads PDF, DOCX and text resumes, finds section headings
          and reports word overlap with a job description.
        </p>
      </footer>
    </div>
  )
}
