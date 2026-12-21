# JARVIS backend

The backend uses the native OpenJarvis SimpleAgent and NativeReActAgent with the
existing adaptive inference router. The connected browser command center is built
from `frontend/`. Native desktop packaging and other planned capabilities remain.

## Start, use and stop

From `C:\ROHITH-JARVIS` in PowerShell, open the UI and backend together:

```powershell
.\scripts\open.ps1
```

For backend-only use:

```powershell
.\scripts\start.ps1
```

The foreground process serves `127.0.0.1:8765`; Ctrl+C shuts it down. For a hidden
background process, explicitly use `.\scripts\start.ps1 -Background`.
There is no Windows startup registration or installed Windows service.

In another terminal:

```powershell
.\scripts\status.ps1
.\.venv\Scripts\python.exe -m bridge.control ask 'JARVIS, show my CPU and RAM usage.'
.\.venv\Scripts\python.exe -m bridge.control tasks
.\.venv\Scripts\python.exe -m bridge.control resources
.\.venv\Scripts\python.exe -m bridge.control models
.\.venv\Scripts\python.exe -m bridge.control cancel TASK_ID
.\.venv\Scripts\python.exe -m bridge.control emergency-stop
.\.venv\Scripts\python.exe -m bridge.control resume
.\scripts\stop.ps1
```

`ask` submits a task and returns its ID; `tasks` shows eventual results. Cancellation
is requested immediately; terminal status changes only after execution stops.
The emergency stop cancels active/queued tasks and refuses new tasks until resumed.
The client reads the same-user DPAPI credential internally and never prints it.
The UI launcher exchanges a one-use, 60-second URL ticket for a 12-hour HttpOnly
session cookie; direct navigation to the backend opens a locked screen. `open.ps1`
can be run again to open another protected session. The UI is served from the same
loopback origin as the backend, so it does not need a separate dev server or CORS.

For one CLI task with no API server running:

```powershell
.\.venv\Scripts\python.exe -m bridge.cli ask 'Introduce yourself.' --agent simple
.\.venv\Scripts\python.exe -m bridge.cli ask 'Show CPU and RAM usage.'
.\.venv\Scripts\python.exe -m bridge.cli ask 'Hello' --private --agent simple
.\.venv\Scripts\python.exe -m bridge.cli ask 'Hello' --agent simple --model 'ollama/jarvis-nano:latest'
.\scripts\diagnostics.ps1
```

Private/manual requests still obey RAM, CPU/GPU availability and installed-model
guards. A private request fails clearly when no local model is eligible. It never
falls back to cloud. Reuse a CLI conversation with `--session SESSION_ID`.

## Source and dependencies

Upstream source is cloned in `core/openjarvis`, Apache-2.0, at:
`69f66a83fa9dd2b2bc5f6f417fe0ed50fa9a82c0`.
No upstream tracked file was modified. The project's launcher imports this checkout
directly; it does not use the upstream unrestricted server or its all-in-one installer.

If reconstructing the checkout:

```powershell
git clone https://github.com/open-jarvis/OpenJarvis.git core/openjarvis
git -C core/openjarvis checkout 69f66a83fa9dd2b2bc5f6f417fe0ed50fa9a82c0
.\scripts\setup.ps1
```

Do not run setup to fix API credentials; it installs dependencies, not model weights.
The current `.venv` and `.venv-airllm` are reused. Installing upstream's full package
bundle would downgrade HTTPX for an unused Telegram dependency. Instead the source
runtime uses its already available dependencies, and `requirements-backend.txt`
adds only FastAPI/Uvicorn and their required dependencies while pinning existing
inference packages. Optional OpenJarvis modules outside this integration may need
additional dependencies; their availability is not claimed.

## Model configuration

The existing `.env` remains authoritative; it was not rewritten. Supported entries:

- `ENABLE_CLOUD`, `GEMINI_MODEL`, `GEMINI_API_KEY`, `NVIDIA_MODEL`, `NVIDIA_API_KEY`.
- `ENABLE_AIRLLM` controls the existing dedicated AirLLM worker environment.
- `extensions/engines/adaptive_ram.py` remains the local profile registry.
- Ollama remains at `http://127.0.0.1:11434`, using existing installed models.
- OpenVINO continues using existing model XML/weights under `models/`.
- AirLLM retains its existing cached model/shard paths and offline behavior.

Configured cloud model names found during verification:
`gemini-3.5-flash-lite` and `nvidia/nemotron-3.5-super-vl-120b-a12b`.
Model IDs exposed by the backend include the provider prefix, so the latter is
`nvidia/nvidia/nemotron-3.5-super-vl-120b-a12b`; this is an ID, not a duplicated API prefix.

`config/backend.toml` controls queue size, task duration, tool/turn budgets, retention
and the default private mode. Cloud use also requires the existing `.env` enablement
and credentials. A private session stays private for all subsequent requests.

`config/openjarvis/config.toml` supplies the JARVIS identity, adaptive engine name
and disables upstream analytics, full reasoning traces and learning. The native
ReAct prompt override requests action/final-answer envelopes without thought text.
The backend never publishes or persists internal framework reasoning metadata.

## Architecture

```text
CLI or authenticated FastAPI request
  -> serialized TaskManager + SQLite task/session store
  -> OpenJarvis SimpleAgent or NativeReActAgent
  -> AdaptiveEngine (registered as jarvis_adaptive)
  -> managed inference subprocess in the existing .venv
  -> existing router -> Gemini / NVIDIA / Ollama / OpenVINO / AirLLM

NativeReActAgent -> allowlisted read-only tools and approval-gated actions -> schema validation + budgets
Task/model/tool events -> SQLite bounded event log -> SSE
```

The framework provides the agent loop, context assembly, parsing, tool executor,
capability hooks and loop guard. Project adapters enforce the actual available
capabilities and control owned inference processes. Inference is serialized across
the API and original router CLI using the same router lock.

## API

API endpoints require `Authorization: Bearer <local token>` or a valid same-origin
UI session cookie. The token is stored
encrypted in `data/backend-token.dpapi` using Windows DPAPI for the current user.
No unauthenticated health or schema endpoint exists. Static UI assets and the
one-use ticket redemption endpoint are public so the browser can open. Host and Origin validation
restrict access to the configured loopback address. No permissive CORS is enabled.
The later frontend will need an explicitly reviewed origin/authentication setup.

| Method/path | Behavior |
|---|---|
| GET `/api/health` | Backend, worker and emergency-stop status |
| GET `/api/models` | Profile inventory and recorded inference runs |
| GET `/api/resources` | Current measured CPU/RAM/storage/battery; unknowns are null |
| GET `/api/agents` | Native agents and execution budgets |
| GET `/api/tools` | Actual enabled tool schemas |
| POST `/api/chat` or `/api/tasks` | Queue a task; HTTP 202 with task ID |
| GET `/api/tasks` | Latest 100 tasks |
| GET `/api/tasks/{id}` | Durable task state and final result/error |
| POST `/api/tasks/{id}/cancel` | Request cancellation |
| GET `/api/sessions/{id}/messages` | Last 200 retained conversation messages |
| GET `/api/events?after=ID` | SSE events with cursor for reconnection |
| POST `/api/emergency-stop` | Stop tasks and disable submissions |
| POST `/api/resume` | Re-enable submissions |
| POST `/api/shutdown` | Graceful authenticated shutdown |
| GET `/openapi.json` | Machine-readable API schema |
| POST `/api/ui-ticket` | Bearer-only, issue one-use browser launch ticket |
| POST `/api/ui-session` | Redeem ticket for HttpOnly same-origin session |
| POST `/api/logout` | Revoke browser session |
| GET `/` | Serve the locally built command center |

Task JSON:

```json
{
  "prompt": "Show CPU and RAM usage",
  "agent": "native_react",
  "mode": "auto",
  "private": false,
  "selected_model": null,
  "session_id": null
}
```

`agent`: simple/native_react. `mode`: auto/fast/balanced/smart/coding.
Prompts are limited to 8,000 characters; ordinary request bodies to 32 KiB.
Document indexing is limited to 256 KB per document; local voice and vision
endpoints have separate bounded audio/image request sizes.
The API limits requests to 120/minute and four SSE streams. Task/model/tool events
are live; existing providers return whole responses, so token streaming is not simulated.
After an event retention gap, clients should reload task/session snapshots.

## Permissions and data

`system_resources`, `model_inventory` and `knowledge_search` are bounded read-only
tools. `open_url` and `launch_app` require a live user approval and are limited to
HTTP(S) navigation and Notepad/Calculator/File Explorer. Other upstream shell,
file-write, browser automation, AWS and messaging tools remain unavailable.
Knowledge search returns snippets from the local SQLite FTS index. In cloud mode,
retrieved excerpts become model context and may be sent to the selected provider.

The API bearer token grants access to the whole local backend, including stored
conversations. DPAPI protects the token at rest; conversation data is ordinary
SQLite protected by the Windows account/filesystem, not encrypted at rest.

`migrations/001_backend.sql` initializes `data/assistant.db` with schema version,
sessions, messages, tasks and event tables, foreign keys and indexes. Existing
`data/router.db` schema and prior inference history remain intact. Messages are
bounded to 200/session; events to 5,000; date retention defaults to 30 days and is
applied at backend startup. Stale tasks fail on restart and require explicit
resubmission; no action is silently replayed.

## Verification

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m pip check
# With the backend running; invokes configured cloud models:
.\.venv\Scripts\python.exe scripts/verify_backend.py
```

Live results are recorded in `data/backend-smoke.json`. See `IMPLEMENTATION.md` for
the actual measured results and limitations, including which models were exercised.

## Limits and rollback

This increment implements a browser-based command center. It does not implement
native Tauri packaging, voice, vision, RAG, file modification, desktop automation,
AWS/browser tools, approval dialogs or Windows service management.
No claim is made that the full original specification is complete or production-ready.
GPU detail/temperature, input-token counts and time-to-first-token remain unavailable.
There is no semantic guarantee that an LLM's final wording is correct; actual tool
completion events are the evidence of execution.

Cancellation terminates the owned inference worker and local worker descendants.
An already-submitted cloud request or inference inside the separately owned Ollama
daemon may finish upstream after local cancellation. JARVIS does not kill that shared
daemon; existing local-work checks prevent immediately overlapping local jobs.
The original NVIDIA adapter retains its minimum 1,024-token transport allowance,
even when the backend asks for 512 tokens. No weights are downloaded automatically.

To stop using this increment, stop the backend and use the original
`extensions/engines/model_router.py` CLI. New backend modules are not loaded by that
CLI. Added dependencies can remain installed; the original pinned inference versions
were preserved. No migration rollback is required for `router.db`. Keep the cloned
source and assistant database if you want to resume later. Removing any files or
uninstalling packages should be a separate explicit action.
