# JARVIS implementation checklist

This file records verified progress. An unchecked item is not an implemented feature.
Specification: user-supplied sections 21–50, December 15, 2026.

## Phase gates

- [x] Inspect existing inference modules, environments and database layout.
- [x] Verify OpenJarvis repository, Apache-2.0 license, Python range and native Windows documentation.
- [x] Inspect native ReAct agent, engine interface, tool executor, loop guard and capability hooks.
- [x] Phase 1 foundation: routing regression tests, identity, model registry, collector resource baseline.
- [x] Phase 1 live Gemini and NVIDIA inference through the OpenJarvis adapter.
- [ ] Phase 1 live local-engine/failover and model peak-memory benchmarks (resource-constrained; unit-tested guards).
- [x] Phase 2 core: cloned OpenJarvis source runtime, native agent/engine adapter, read-only capability registry, task execution and tests.
- [ ] Phase 2 expansion: approval-backed mutations, retries/resume and broader capability discovery.
- [x] Phase 3 core: authenticated loopback API, SSE, basic measured telemetry, startup/shutdown and tests.
- [ ] Phase 3 expansion: full hardware telemetry, component supervision and automatic recovery.
- [ ] Phase 4: partial — browser URL and three allowlisted app launches require live user approval; broader tools and tests remain.
- [ ] Phase 5: persistent conversations and local SQLite FTS document retrieval implemented; vector/hybrid retrieval remains.
- [ ] Phase 6: partial — push-to-talk offline dictation and local speech output implemented; wake word and interruption remain.
- [x] Phase 7 browser command center: connected holographic UI, measured telemetry,
  conversation, tasks, models, security, settings, critical-resource fallback.
- [ ] Phase 7 native Tauri packaging, tray, shortcuts, voice/vision states and
  visual-performance profiling. A minimal Tauri shell is configured but not built.
- [ ] Phase 8: partial — user-selected still-image vision is implemented; browser, coding, AWS and hand gestures remain.
- [ ] Phase 9: resource profiling, security checks and native packaging.
- [ ] Phase 10: actual end-to-end workflows and failure scenarios.

## Environment constraints

Existing `.venv` is Python 3.11.9; `.venv-airllm` remains dedicated to AirLLM.
Node 26.13.0 and npm 11.20.0 are present. Rust/Cargo were not found on PATH.
OpenJarvis is cloned and loaded directly from its pinned source. FastAPI and Uvicorn
were installed after explicit user authorization. Speech, document parsing and browser
packages remain outside this backend increment.
No credential values were displayed or copied; the existing router still loads its
`.env` configuration on import. No model weights were downloaded.

## Verification log

December 15, 2026:

- `.venv/Scripts/python.exe -m unittest discover -s tests -v`: 11 passed in 0.015 s.
  Provider and resource failure scenarios use mocks; these are not live cloud tests.
- `.venv/Scripts/python.exe scripts/profile_foundation.py`: collector 2.393 s,
  collector process RSS 17.96 MiB, total RAM 15.68 GiB, available RAM 0.58 GiB,
  CPU utilization 15.6%, GPU counter utilization 34.806%, 10 physical/12 logical cores.
  One sample only; these numbers are not application or inference benchmarks.
- Existing database inspected read-only: `inference_runs`, `provider_health`.
  No schema migration was necessary for this foundation increment.
- Direct CLI `--help` and Python compilation of the changed/added runtime modules passed.
- Both inference environments, model weights, credentials and existing data preserved.
- Dependency/reuse assessment: [docs/DEPENDENCY_REVIEW.md](docs/DEPENDENCY_REVIEW.md).

## Changes so far

- `extensions/engines/model_router.py`: package imports while retaining direct CLI,
  input validation, consistent identity, model selection constrained by existing
  safety checks, model lifecycle events, safer failure logging.
- `extensions/engines/model_registry.py`: inventory reuses existing profiles;
  real Ollama metadata where available, unknown measurements remain null.
- `tests/test_router.py`: deterministic guard, failover, cooldown and inventory tests.
- `scripts/profile_foundation.py`: read-only resource baseline, no model loading.
- `docs/DEPENDENCY_REVIEW.md` and this checklist: verified findings and pending gates.

## Current blocker / next work

The backend and connected browser UI are implemented. Native installer build remains
blocked on Rust/Cargo and Visual Studio C++ Build Tools, which are not installed.
Vision is wired to local Ollama but no installed vision model meets the current RAM
admission floor. See `docs/LOCAL_CAPABILITIES.md` and
`THIRD_PARTY_REPOSITORIES.md` for active integrations and remaining work.

## Backend increment verification (December 15, 2026)

- Cloned `core/openjarvis` at `69f66a83fa9dd2b2bc5f6f417fe0ed50fa9a82c0`.
  `git -C core/openjarvis status --short` is clean; no upstream edits.
- Existing native OpenJarvis agent/engine imports succeeded without extra framework
  package installation. Its complete optional bundle would downgrade HTTPX for
  Telegram, so only missing API dependencies were installed.
- Added FastAPI 0.168.1, Uvicorn 0.57.0, Starlette 1.10.0, annotated-doc 0.0.7,
  opentelemetry-api 1.46.1. HTTPX 0.29.0, LiteLLM 1.113.5, Pydantic 2.14.4,
  psutil 7.2.2, model weights, `.env` and both environments' inference packages preserved.
- `python -m pip check`: no broken requirements.
- Backend/router suite: 26 tests passed, including the actual native OpenJarvis loop
  with scripted inference, denied/invalid tools, turn/tool budgets, cancellation,
  private session continuity, restart recovery, API authentication/origin/host/body
  limits, rate limits, DPAPI and owned-process termination.
- A first live introduction revealed OpenJarvis's default identity overriding the
  project name. Configured the upstream-supported identity setting; the subsequent
  live introduction correctly identified JARVIS.
- Live Gemini introduction: 8.958 s task time, 7.578 s inference, 20 output tokens.
- Live NVIDIA native-agent workflow: 29.344 s, 3 model turns, verified calls to
  `system_resources` and `model_inventory`; reported actual CPU/RAM and configured models.
  Individual model calls: 7.266 s/18 tokens, 7.281 s/18 tokens, 10.953 s/81 tokens.
- Actual HTTP checks: unauthorized request denied, SSE connected, singleton lock
  held, emergency stop blocked submissions, resume restored submissions.
- Idle backend RSS after live work: 88.36 MiB. Single observation, not peak or full
  desktop/inference memory benchmark. Hardware sample had 1.80 GiB available RAM.
- Authenticated graceful shutdown completed; the verification server was stopped.
- Evidence: `data/backend-smoke.json`; no credential values included.

## Backend files added/modified

- Cloned upstream: `core/openjarvis/` (license and notices retained).
- API/runtime: `bridge/api.py`, `runtime.py`, `settings.py`, `contracts.py`,
  `inference_worker.py`, `cli.py`, `control.py`, `diagnostics.py`.
- Integration: `extensions/engines/openjarvis_engine.py`; extended existing
  `model_router.py` with validated conversation roles for cloud and Ollama requests.
- Native task execution: `extensions/agents/manager.py`.
- Tools/security: `extensions/tools/registry.py`, `extensions/security/execution.py`,
  `extensions/security/token.py`.
- Persistence/telemetry: `extensions/memory/store.py`, `extensions/telemetry/system.py`,
  `migrations/001_backend.sql` (new assistant DB; original router schema unchanged).
- Configuration: `config/backend.toml`, `config/openjarvis/config.toml`,
  `config/openjarvis/agents/native_react/system_prompt.md`, `requirements-backend.txt`.
- Lifecycle/verification scripts: `scripts/setup.ps1`, `start.ps1`, `stop.ps1`,
  `status.ps1`, `diagnostics.ps1`, `verify_backend.py`.
- Tests: `tests/test_backend.py`, extended `tests/test_router.py`.
- Documentation: `README.md`, `docs/BACKEND.md`, dependency review and this checklist.

## Connected UI and repository integration (December 15, 2026)

- Added `frontend/` React 19, TypeScript, Vite, Three.js and Zustand application.
  Command center, conversations, tasks, models, diagnostics, security and settings
  are connected to the existing authenticated backend. No second backend or router.
- `bridge/ui_auth.py`, `bridge/desktop.py`, `scripts/open.ps1` provide a one-use
  launch ticket and same-origin HttpOnly browser session. Backend API serves the
  built UI and retains DPAPI-protected CLI bearer authentication.
- Reused MIT-licensed golden sphere geometry from `aligh993/JARVIS` at
  `c52bfaec97dae31ca40828039899b4c43c7816a2`; its notice is copied into the
  application. Demo telemetry, biometric code and movie assets were not imported.
- `THIRD_PARTY_REPOSITORIES.md` records 46 repository candidates, license metadata,
  integrated components, exact pins where used, and deferred/excluded status.
  `references/golden-core/` holds the reviewed source checkout.
- Frontend package lock pins the installed package graph. The npm audit during
  installation reported 0 vulnerabilities. No model weights were downloaded.
- `npm run build`: passed. Main bundle 258.12 kB (81.01 kB gzip); optional Three.js
  chunk 536.03 kB (133.06 kB gzip). Critical resource mode does not load 3D.
- `npm test`: 2 Playwright tests passed in 2.1 s against the live backend and
  installed Chrome. Tested protected launch, connection, telemetry, model/security
  navigation and locked direct access. Screenshot: `data/ui-command-center.png`.
- Native Tauri packaging is pending: Rust/Cargo and verified Windows native build
  prerequisites are unavailable. The working UI is browser-based at loopback.
- Backend was stopped after UI verification. No Windows service/startup job was added.

## Local capabilities increment (December 15, 2026)

- Added local document indexing/search with SQLite FTS5. The OpenJarvis agent receives
  `knowledge_search`; browser indexing is limited to text/Markdown/CSV/JSON/HTML,
  256 KB per document and 20 MB total. No embeddings or parsing packages were added.
- Added offline push-to-talk transcription using the installed Windows System.Speech
  `en-GB` recognizer; WAV files are temporary and never persisted. Browser/Windows
  speech synthesis speaks assistant responses without a TTS API.
- Added image-file and user-started camera still analysis through a local Ollama
  vision-capable model. Images are reduced in the browser and are not stored. The
  current ~2 GiB free RAM does not meet the installed vision model's admission floor.
- Added user approval events for opening HTTP(S) URLs and launching Notepad,
  Calculator or File Explorer. Arbitrary shell and file mutation remain disabled.
- Added a small Tauri 2.13.0 Windows shell which obtains the existing one-use UI ticket
  from `bridge.desktop`; Rust build tooling is absent, so no `.exe` or installer was
  produced. The configured bundle is a source build requiring this checkout and its
  `.venv`, not a portable distribution.
- No free/paid API keys or model weights were added or downloaded. `.env` was not
  changed. Gemini/NVIDIA remain optional and local inference remains the default.
- Verification: Python module compilation, frontend production build, temporary
  SQLite FTS index/search smoke check, backend health/tool registry, and Windows
  recognizer silence-input smoke check passed. The silence check did not verify
  speech accuracy. No automated test suite was run for this increment.

## Rollback

No commits, pushes, deployments, user-file deletions or Windows startup jobs were made.
Stop the backend with `scripts/stop.ps1` and continue using the original router CLI.
Added backend modules are not loaded by the original CLI; added packages can remain.
The new assistant database is independent; no router database rollback is required.
See [docs/BACKEND.md](docs/BACKEND.md) for detailed rollback and limitations.
