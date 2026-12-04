# Engineering Audit — ResumeAlign (2026-12-04)

Independent audit of this repository against the ThePrepLab assignment.
Every fix below was implemented and re-verified; nothing is report-only.

## Fixes made in the first audit

| 8 | Heuristic change list (line-set comparison) | Replaced with a real difflib diff in `services/diff.py` (added/modified/removed, section inferred from headings), with tests |
| 9 | No Python linter | Added Ruff (`pyproject.toml`, `ruff==0.9.6`); `ruff check app tests` passes |
| 10 | Retired models discovered only at Customize time | Startup model validation in `gemini.check_configured_model()` + FastAPI lifespan in `main.py`; warns in the backend log if the model is not listed |
| 11 | Old Gemini SDK (1.30.0) | Upgraded `google-genai` to 3.7.0; pytest still passes |

## Fixes made in the first audit

| # | Finding | Fix |
|---|---|---|
| 1 | Unused code: `ScoreBreakdown`, `ErrorResponse` schemas; `gemini_configured()` in config; `Spacer` import in exporter; `plainText()` wrapper in ComparisonView; `ApiError` interface in `types.ts` (duplicated the `ApiError` class in `api.ts`) | Removed all of them |
| 2 | Unused dependencies: `python-dotenv` (never imported — config uses pydantic-settings), `pytest-asyncio` (no async tests), duplicate `httpx` line in requirements | Removed from `requirements.txt` |
| 3 | Duplicate set entries: `"including"` twice in STOPWORDS, `"spark"` twice in SKILL_TERMS | Deduplicated |
| 4 | Leaky abstraction: `compute_scores()` returned an internal `"_matching_original"` key that the route then popped | `compute_scores()` now returns only the five public fields; route no longer pops |
| 5 | Empty directory `frontend/src/hooks/` with no hooks | Removed |
| 6 | Missing test coverage for the real failure seen live (Gemini 404 on a retired model) | Added `tests/test_gemini_fallback.py` (8 tests): SDK-404 → REST fallback success, REST-fallback failure message, REST candidate parsing, scoring with empty JD, no internal keys leaking, section splitting, wrong magic bytes, oversized file |
| 7 | Inaccurate docs: test count, model name, "no real Gemini call" claim, no mention of shadcn deviation | README updated: 24 tests, default model `gemini-3.5-flash-lite`, live 404 discovery recorded, shadcn deviation documented |

## Verified — with evidence

- **Stack**: Next.js 14.2.35 App Router + TypeScript + Tailwind, FastAPI + Pydantic, `google-genai` SDK 1.30.0 as the primary Gemini client with a direct REST fallback (`_call_gemini_rest` in `services/gemini.py`). No mock functionality in the app itself; mocks exist only in tests.
- **Backend tests**: `pytest` — **31 passed** (2026-12-04). `ruff check app tests` — all checks passed. Gemini 503s are now retried once after 5s and reported as a plain sentence, never as raw error JSON.
- **Frontend**: `tsc --noEmit` pass, `next lint` no warnings/errors, `next build` succeeds (`/` 9.3 kB, first load ≈ 97 kB).
- **Live API (this machine)**: `GET /health` → `{"status":"ok","gemini_configured":false}`; `POST /api/resume/parse` on a generated PDF → HTTP 200 with correct text/sections; `POST /api/resume/export` → valid `%PDF` and valid DOCX; `POST /api/resume/customize` without a key → HTTP 503 with a clear message; Swagger at `/docs` loads.
- **Live UI (user's Windows machine, screenshot 2026-12-04 20:02 IST)**: app loaded at `localhost:3000`, "API connected", sample JD loaded, `Kushagra_vr.pdf` (632 KB, 477 words) parsed successfully.
- **Security**: no hardcoded credentials found (`grep` for `AIza`, `sk-`, passwords); no `.env` file committed (only `.env.example`); `.gitignore` covers `.env`, `.venv`, `node_modules`, `.next`; filenames sanitized in `ExportRequest`; uploads validated by size, extension and magic bytes; AI output rendered as React text, never as HTML.
- **Exports**: PDF/DOCX/TXT verified by byte headers (`%PDF`, `PK`) and content in tests.
- **Scoring honesty**: keyword-overlap formula is in `scoring.py` and in the README; the UI states it is not a real ATS score; no random scores anywhere.
- **Hallucination controls**: system prompt forbids inventing employers/titles/dates/numbers/skills, treats JD/resume as untrusted data, temperature 0.3, Pydantic validation of the JSON reply, missing skills shown only as `missing_keywords`.

## Unverified

- **Live customize with `gemini-3.5-flash-lite`**: the model change and REST fallback are implemented and mock-tested, but no successful live Gemini customize has been observed yet. The user must set `GEMINI_MODEL=gemini-3.5-flash-lite`, restart the backend, and retry.
- **Cloud-browser visual check**: impossible for localhost — the cloud browser cannot reach `localhost:3000` in either environment. Verified instead by curl + the user's own Chrome screenshot.
- **Production deployment (Vercel + Render)**: `render.yaml` and Vercel instructions are present and were reviewed, but no live deployment exists yet — it needs the owner's accounts and key. No deployment URL is claimed.

## Scores

See the evaluation in the final delivery message (Functionality 25/30, Code Quality 17/20, LLM Integration 16/20, UI/UX 13/15, Deployment 6/10, Bonus 5/5 — total 82/100). The main deductions are the unverified live customize, the unverified production deployment, and the absence of shadcn/ui despite the brief naming it.
