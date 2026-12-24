import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, describe, expect, it, vi } from 'vitest'
import App from './App'
import { sampleAnalysis } from './test/sample'

afterEach(() => {
  vi.unstubAllGlobals()
})

const JD = 'We are hiring a backend developer with Python, FastAPI and PostgreSQL experience.'

describe('App', () => {
  it('shows the input form and the honest score framing', () => {
    render(<App />)
    expect(screen.getByRole('heading', { name: 'AI Resume Optimizer' })).toBeInTheDocument()
    expect(screen.getByText(/not an ATS score/i)).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Analyse resume' })).toBeInTheDocument()
  })

  it('asks for a job description before submitting', async () => {
    const user = userEvent.setup()
    render(<App />)

    await user.click(screen.getByRole('button', { name: 'Analyse resume' }))

    expect(await screen.findByRole('alert')).toHaveTextContent(/job description/i)
  })

  it('analyses pasted resume text and renders the result', async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      status: 200,
      json: async () => sampleAnalysis,
    })
    vi.stubGlobal('fetch', fetchMock)

    const user = userEvent.setup()
    render(<App />)

    await user.click(screen.getByRole('tab', { name: 'Paste text' }))
    await user.type(screen.getByLabelText('Resume text'), 'Aryan Giri, Python developer with FastAPI experience')
    await user.type(screen.getByLabelText('Job description'), JD)
    await user.click(screen.getByRole('button', { name: 'Analyse resume' }))

    expect(await screen.findByText('66.7%')).toBeInTheDocument()
    expect(screen.getByText('python')).toBeInTheDocument()
    expect(screen.getByText('kubernetes')).toBeInTheDocument()
    expect(screen.getByText(/Resume sections/)).toBeInTheDocument()

    await waitFor(() => expect(fetchMock).toHaveBeenCalledTimes(1))
  })

  it('rejects a file type the backend cannot read', async () => {
    // applyAccept: false lets the picker hand over a .png the way a wrong
    // file can still arrive by drag and drop.
    const user = userEvent.setup({ applyAccept: false })
    render(<App />)

    await user.upload(screen.getByLabelText('Resume file'), new File(['x'], 'photo.png', { type: 'image/png' }))

    expect(await screen.findByRole('alert')).toHaveTextContent(/not supported/i)
  })
})
