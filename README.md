# AI Resume Optimizer

**Demo (real run in Chrome, 19 s):** a resume file and a job description go in, and the analysis comes back: keyword overlap, matched and missing keywords, the resume sections found, and the two-word phrases.

https://github.com/user-attachments/assets/9e18477e-cc0c-4b6d-918f-9e87fc4d33f3

Compare a resume with a job description and see which words the resume covers.

FastAPI backend, Vite + React + TypeScript frontend. Everything runs on your own machine: no
account, no paid API, no API key, no model calls. The resume is parsed locally (PDF through pypdf,
DOCX through the standard library) and the analysis is plain text processing.

**Status:** complete for its stated scope: a local word-overlap analyser, not an ATS score.
**Stack:** FastAPI + pypdf backend, React 18 + TypeScript + Vite frontend, pytest and vitest.
**Tests:** 30 backend tests and 10 frontend tests. CI runs both jobs on Ubuntu, green on main.

**[What the score is, and is not](#what-the-score-is-and-is-not)** — read this before trusting a
number.

## What it does

- Upload a **PDF**, **DOCX** or **TXT** resume, or paste the text.
- Paste the job description.
- Get back:
  - **Weighted keyword overlap** — the share of the job description's keyword mentions that also
    appear in the resume. A word repeated in the job description weighs more.
  - **Distinct keyword overlap** — the share of different job keywords that appear at all.
  - **Matched and missing keywords**, with the number of times each appears in the job description.
  - **Two-word phrases** from the job description that do, and do not, appear side by side in the
    resume.
  - **Sections found in the resume** (Summary, Experience, Education, Skills, Projects,
    Certifications, …) with word counts and how many job keywords fall inside each.
  - **Plain checks**: email present, phone present, GitHub/LinkedIn link, length, bullet points,
    dates, keyword coverage.
  - What was actually read from the file: word count, detected email, phone and links.

## What the score is and is not

- It is **word overlap between two documents**.
- It is **not an ATS score**. Real applicant tracking systems differ, and none of them publish a
  score you can reproduce at home.
- It does **not** predict whether you get an interview or a job.
- Matching is literal, after lowercasing and a short fixed list of spelling variants
  (`nodejs` → `node.js`, `k8s` → `kubernetes`, `golang` → `go`, and a few more in
  `backend/app/text.py`). There is **no synonym or semantic matching**: "ML" and "machine
  learning" are different strings, and "java" and "javascript" stay distinct on purpose.
- Repetition in a job description raises a word's weight. That is a crude stand-in for importance,
  not evidence that the skill is required.
- Adding keywords you cannot back up does not make a better resume. Use the missing list to decide
  what is genuinely missing, not to pad.

## Project layout

```
backend/
  app/
    main.py       FastAPI app and routes
    extract.py    PDF / DOCX / TXT text extraction
    text.py       tokenising, stop words, spelling aliases
    analysis.py   section detection, keyword overlap, checks
    schemas.py    response models
  main.py         entry point (uvicorn main:app)
  tests/          pytest suite, with real PDF and DOCX fixtures
frontend/
  src/
    App.tsx       form, state, results layout
    api.ts        typed calls to the backend
    components/   score, keyword lists, sections, checks, phrases, facts
    styles.css    plain light styling, responsive down to phone width
  src/*.test.tsx  vitest + Testing Library
```

## Run it

Requirements: Python 3.10+ and Node 18+.

Backend, in one terminal:

```bash
cd backend
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

Health check: <http://127.0.0.1:8000/api/health>. Interactive API docs: <http://127.0.0.1:8000/docs>.

Frontend, in a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open <http://localhost:5173>. The dev server proxies `/api` to `http://127.0.0.1:8000`, so no
backend URL has to be configured. To point the frontend at a different backend, set
`VITE_API_BASE` (build time) or `VITE_PROXY_TARGET` (dev proxy).

## API

| Method | Path | Body |
| --- | --- | --- |
| GET | `/api/health` | – |
| POST | `/api/analyze` | multipart: `resume` (file), `job_description` (text) |
| POST | `/api/analyze-text` | JSON: `{ "resume_text": "...", "job_description": "..." }` |

Errors are plain JSON `{"detail": "..."}` with a real status code: `400` for an empty or unusable
job description, `413` for a file over 8 MB, `415` for an unsupported file type, `422` for a file
that cannot be read as a resume (for example a scanned PDF with no text layer).

## Tests

```bash
cd backend && python -m pytest -q      # 27 tests
cd frontend && npm test                # 10 tests
cd frontend && npm run typecheck       # tsc --noEmit
```

The backend tests build real files: a one-page PDF written byte by byte, a valid `.docx` zip, a
scanned-style PDF with no text layer, and text files in UTF-8 and Windows-1252. No personal resume
data is used.

CI (`.github/workflows/ci.yml`) runs the backend tests and the frontend typecheck, tests and build
on every push and pull request.

## Known limits

- **Scanned PDFs** have no text layer, so there is nothing to analyse. The app says so instead of
  guessing. Export a text PDF or upload the DOCX.
- **DOCX** text comes from paragraphs, headers and footers. Tables keep their text but lose layout;
  text boxes are not read. The old binary `.doc` format is refused with a message to re-save it.
- **Section detection** relies on the resume's own headings. An unusual heading may be missed, and
  the text before the first heading is treated as the contact header.
- **English-oriented** word lists. The stop-word list is small and English.
- **No synonym matching**, by design, so a resume that says "Postgres" for "PostgreSQL" relies on
  the alias list in `backend/app/text.py`.

## History

This repository was rebuilt from scratch in December 2026. The earlier version was a starter with a
Create React App frontend; the rebuild replaced it with Vite + TypeScript, moved the backend into a
package with real PDF/DOCX extraction and section detection, and added tests on both sides.
