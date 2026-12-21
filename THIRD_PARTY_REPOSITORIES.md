# Third-party repositories

Reviewed 2026-12-15. Repository metadata and licenses are a review aid; versions and code are pinned only where integrated. No repository on this list is implicitly installed. GitHub metadata marked `NOASSERTION`, blank, or unverified is not permission to copy code. The original UI candidates were inspected in [docs/DEPENDENCY_REVIEW.md](docs/DEPENDENCY_REVIEW.md).

Frontend package pins: React 19.3.1, React DOM 19.3.1, Vite 8.4.3, TypeScript 7.0.2, Three.js 0.187.0, Zustand 5.1.0, Lucide 1.92.0. See `frontend/package-lock.json` for exact transitive dependencies. The browser UI is bundled locally and makes no CDN requests.

## JARVIS execution paths checked on 2026-12-19

The inventory below records earlier integration stages. A registered agent or tool can still require local software, a running service, credentials or user permission.

| Source | Runtime use |
|---|---|
| [walidboulanouar/freefall](https://github.com/walidboulanouar/freefall) at `7709dd5` (MIT) | Windows capture helper and control bridge. JARVIS combines observations with Windows UI Automation in `extensions/agents/navigation.py` and checks the selected window before input. |
| [CursorTouch/Windows-MCP](https://github.com/CursorTouch/Windows-MCP) and [microsoft/UFO](https://github.com/microsoft/UFO) | Existing element budget and text filters in the desktop observation path. The [OmniParser](https://github.com/microsoft/OmniParser) adaptation concerns overlapping boxes only. |
| [ankitjha67/JARVIS](https://github.com/ankitjha67/JARVIS) at `d0a2c21` | Reuses the existing project analyzer, dialer, voice call tool and provider selection. See the license caveat below before redistribution. |
| [open-jarvis/OpenJarvis](https://github.com/open-jarvis/OpenJarvis) | Existing tool registry and agent runtime. JARVIS runs its author and reviewer profiles in separate model requests. Both can use the same model. |
| [microsoft/playwright-python](https://github.com/microsoft/playwright-python) | Managed Chrome sessions and website checks. The React preview builder uses local React, React DOM and esbuild. |

### Using these paths

- Choose **Website or project source folder** in Settings or include a quoted absolute folder path. Try “Analyze my project”, then “Fix my Python project and run tests”. The project runner indexes selected text files and builds copies under `data/projects/<session>`. “Roll back the project” switches the session reference to the previous copy. It does not revert external effects.
- Supported checks include pytest in the installed environment, locked offline Cargo tests and npm build/test scripts with lockfile-based installation for dependencies. Approving project execution allows code to run with your Windows permissions. Working copies provide no OS sandbox. Cloud editing requires separate consent to share excerpts and diagnostics. A failed check or reviewer rejection blocks promotion.
- Try “Open https://example.org in Chrome then inspect this browser tab”. Browser operations target managed tabs. Windows field entry requires a unique editable control that exposes a readable value and is empty.
- An optional local `data/contacts.json` maps names to numbers, for example `{"Casey":"+12025550100"}`. “Call Casey” hands off to the dialer. “Call Casey and say \"Hello\"” requires a configured calling provider and confirmation. A provider accepting a request does not establish that someone answered.

## Brain and interface

| Repository | License metadata | Pinned version / revision | Status and reused part |
|---|---|---|---|
| [open-jarvis/OpenJarvis](https://github.com/open-jarvis/OpenJarvis) | Apache-2.0 | 69f66a83fa9dd2b2bc5f6f417fe0ed50fa9a82c0 | Integrated: 22 registered agent entries and all 53 Windows-registered built-in tools through the existing adaptive engine and permission boundary (the upstream `knowledge_search` name reuses JARVIS's local implementation). 59 total tools are exposed. Shell, file writes, code, network, browser, and external actions require approval. |
| [ankitjha67/JARVIS](https://github.com/ankitjha67/JARVIS) | GitHub license metadata is blank; README displays an MIT badge, but no LICENSE/COPYING file is present in commit `d0a2c2184a089f1170131038047a625f2cb9e5fb` | `d0a2c2184a089f1170131038047a625f2cb9e5fb` (cloned to `references/JARVIS-ankitjha67`) | Python compatibility lowered to >=3.11,<3.13 and lock re-resolved for Python 3.11. Its tool package imports all 321 source declarations on Python 3.11. Backend adapter namespaces entries as `ankit_`, surfaces them in `/api/tools`, and routes calls through JARVIS approvals and execution budgets. Tools requiring the source Hub or unconfigured services still need those service adapters/credentials. Dependency consistency check passes; application and tests were not run. Its orchestrator/background/research components map to the existing OpenJarvis orchestrator, JARVIS TaskManager, and OpenJarvis deep-research agent; they are not three additional selectable agent classes. |
| [xxjun9527/jarvis-holographic](https://github.com/xxjun9527/jarvis-holographic) | MIT | Not pinned | Candidate only; no code integrated. |
| [theRealProHacker/jarvis-ui](https://github.com/theRealProHacker/jarvis-ui) | No license metadata | Not pinned | Candidate only; no code integrated. |
| [aligh993/JARVIS](https://github.com/aligh993/JARVIS) | MIT | c52bfaec97dae31ca40828039899b4c43c7816a2 | Integrated: adapted Fibonacci sphere geometry; full MIT notice copied. Demo telemetry and biometric code excluded. |
| [dhananjay09892/JARVIS](https://github.com/dhananjay09892/JARVIS) | MIT | Not pinned | Candidate only; no code integrated. |
| [steffenpharai/jarvis-lab](https://github.com/steffenpharai/jarvis-lab) | MIT | Not pinned | Candidate only; no code integrated. |

## Inference engines

| Repository | License metadata | Pinned version / revision | Status and reused part |
|---|---|---|---|
| [ollama/ollama](https://github.com/ollama/ollama) | MIT | Existing local service; version unrecorded | Preserved: installed model inference via existing router. |
| [openvinotoolkit/openvino](https://github.com/openvinotoolkit/openvino) | Apache-2.0 | Not pinned | Candidate only; no code integrated. |
| [openvinotoolkit/openvino.genai](https://github.com/openvinotoolkit/openvino.genai) | Apache-2.0 | Existing package; version unrecorded | Preserved: model inference via existing router. |
| [lyogavin/airllm](https://github.com/lyogavin/airllm) | Apache-2.0 | Existing .venv-airllm; version unrecorded | Preserved: offline shard worker via existing router. |
| [BerriAI/litellm](https://github.com/BerriAI/litellm) | NOASSERTION | 1.113.5 | Preserved: Gemini/NVIDIA cloud adapter; installed package metadata says MIT, GitHub license is unclassified. |

## 3D interface and desktop

| Repository | License metadata | Pinned version / revision | Status and reused part |
|---|---|---|---|
| [mrdoob/three.js](https://github.com/mrdoob/three.js) | MIT | 0.187.0 | Integrated: 3D neural core; lazy loaded when resources allow. |
| [pmndrs/react-three-fiber](https://github.com/pmndrs/react-three-fiber) | MIT | Not pinned | Candidate only; no code integrated. |
| [pmndrs/drei](https://github.com/pmndrs/drei) | MIT | Not pinned | Candidate only; no code integrated. |
| [greensock/GSAP](https://github.com/greensock/GSAP) | No license metadata | Not pinned | Candidate only; no code integrated. |
| [motiondivision/motion](https://github.com/motiondivision/motion) | MIT | Not pinned | Candidate only; no code integrated. |
| [DavidHDev/react-bits](https://github.com/DavidHDev/react-bits) | NOASSERTION | Not pinned | Candidate only; no code integrated. |
| [shadcn-ui/ui](https://github.com/shadcn-ui/ui) | MIT | Not pinned | Candidate only; no code integrated. |
| [tauri-apps/tauri](https://github.com/tauri-apps/tauri) | Apache-2.0 / MIT | Tauri 2.13.0; tauri-build 2.8.0 | Integrated: minimal Windows shell launches the existing authenticated local UI. Cargo.lock generated; release executable built and launched; 2.08 MiB NSIS installer generated. The shell expects the project Python environment and local data; installer is not standalone. |
| [pmndrs/zustand](https://github.com/pmndrs/zustand) | MIT | 5.1.0 | Integrated: unified frontend state. |
| [SYSTRAN/faster-whisper](https://github.com/SYSTRAN/faster-whisper) | MIT | 1.2.1 | Installed in the backend environment; not active in the SAPI dictation path (no Whisper model weights downloaded). |

## Voice and vision

| Repository | License metadata | Pinned version / revision | Status and reused part |
|---|---|---|---|
| [OHF-Voice/piper1-gpl](https://github.com/OHF-Voice/piper1-gpl) | GPL-3.0 | Not pinned | Candidate only; no code integrated. |
| [dscripka/openWakeWord](https://github.com/dscripka/openWakeWord) | Apache-2.0 | Not pinned | Candidate only; no code integrated. |
| [snakers4/silero-vad](https://github.com/snakers4/silero-vad) | MIT | Not pinned | Candidate only; no code integrated. |
| [google-ai-edge/mediapipe](https://github.com/google-ai-edge/mediapipe) | Apache-2.0 | Not pinned | Candidate only; no code integrated. |
| [opencv/opencv](https://github.com/opencv/opencv) | Apache-2.0 | Not pinned | Candidate only; no code integrated. |
| [pywinauto/pywinauto](https://github.com/pywinauto/pywinauto) | BSD-3-Clause | 0.6.9 | Installed and used by the bounded Python desktop adapter for UI Automation discovery/actions; Rust native window identity and window actions are being introduced alongside it. |

## Desktop and automation

| Repository | License metadata | Pinned version / revision | Status and reused part |
|---|---|---|---|
| [mhammond/pywin32](https://github.com/mhammond/pywin32) | No license metadata | 312 installed | Window checks and native desktop integration. |
| [asweigart/pyautogui](https://github.com/asweigart/pyautogui) | BSD-3-Clause | Local perception runtime | Foreground keyboard, click and scroll fallback. |
| [giampaolo/psutil](https://github.com/giampaolo/psutil) | BSD-3-Clause | 7.2.2 | Integrated: system telemetry and process control. |
| [microsoft/playwright-python](https://github.com/microsoft/playwright-python) | Apache-2.0 | 1.66.0 | Managed Chrome automation and website verification. |
| [agronholm/apscheduler](https://github.com/agronholm/apscheduler) | MIT | 3.11.3 | Installed; scheduler integration remains pending. |
| [boto/boto3](https://github.com/boto/boto3) | Apache-2.0 | 1.45.0 | Existing dependency; no AWS profile or read-only integration verified. |
| [LibreHardwareMonitor/LibreHardwareMonitor](https://github.com/LibreHardwareMonitor/LibreHardwareMonitor) | MPL-2.0 | Not pinned | Candidate only; no code integrated. |
| [facebookresearch/faiss](https://github.com/facebookresearch/faiss) | MIT | Not pinned | Candidate only; no code integrated. |

## Knowledge and retrieval

| Repository | License metadata | Pinned version / revision | Status and reused part |
|---|---|---|---|
| [UKPLab/sentence-transformers](https://github.com/UKPLab/sentence-transformers) | Apache-2.0 | Not pinned | Candidate only; no code integrated. |
| [docling-project/docling](https://github.com/docling-project/docling) | MIT | Not pinned | Candidate only; no code integrated. |
| [mem0ai/mem0](https://github.com/mem0ai/mem0) | Apache-2.0 | Not pinned | Candidate only; no code integrated. |
| [sqlite/sqlite](https://github.com/sqlite/sqlite) | NOASSERTION | Not pinned | Candidate only; no code integrated. |
| [searxng/searxng](https://github.com/searxng/searxng) | AGPL-3.0 | Not pinned | Candidate only; no code integrated. |
| [fastapi/fastapi](https://github.com/fastapi/fastapi) | MIT | 0.168.1 | Integrated: local API. |
| [modelcontextprotocol/python-sdk](https://github.com/modelcontextprotocol/python-sdk) | MIT | Not pinned | Candidate only; no code integrated. |

## Backend and agents

| Repository | License metadata | Pinned version / revision | Status and reused part |
|---|---|---|---|
| [Aider-AI/aider](https://github.com/Aider-AI/aider) | Apache-2.0 | Not pinned | Candidate only; no code integrated. |
| [pydantic/pydantic](https://github.com/pydantic/pydantic) | Unverified | 2.14.4 | Integrated: request/tool validation. |
| [sqlalchemy/sqlalchemy](https://github.com/sqlalchemy/sqlalchemy) | MIT | Not pinned | Candidate only; no code integrated. |
| [sqlalchemy/alembic](https://github.com/sqlalchemy/alembic) | Unverified | Not pinned | Candidate only; no code integrated. |

## Additional integrated packages

| Package | Version | Purpose |
|---|---|---|
| React / React DOM | 19.3.1 | UI rendering |
| Vite / TypeScript | 8.4.3 / 7.0.2 | Build and type checks |
| Lucide React | 1.92.0 | UI iconography |
| FastAPI / Starlette / Uvicorn | 0.168.1 / 1.10.0 / 0.57.0 | Backend server |
| SQLite | Windows Python stdlib | Local assistant and router databases |
| Browser tooling | Playwright 1.66.0 | Headless UI checks and managed browser runtime |
| PDF extraction | pypdf 7.4.0 | Bounded local PDF text extraction for knowledge indexing |
| DOCX extraction | python-docx 1.2.0 | Bounded local Word text and table extraction for knowledge indexing |
| Local embeddings | Ollama `nomic-embed-text:latest` (274 MB) | Hybrid semantic and FTS5 retrieval; RAM-gated, with keyword-only fallback |
| Windows speech | Windows System.Speech en-GB recognizer | Offline push-to-talk transcription; no always-on wake-word model |

## Integration constraints

- OpenJarvis has its own frontend and Tauri shell, but its bootstrap provisions models/runtimes and targets its own API. This project retains the existing adaptive router and authenticated API, so that shell was not copied. The current Rust/Tauri verification and packaging state is recorded in `docs/RUST_MIGRATION_INVENTORY.md`.
- `jarvis-ui` has no license file or GitHub license metadata. Do not copy it without a verified grant.
- The aligh993 dashboard included simulated readings; only licensed geometric helpers were adapted. Its webcam and biometric demo are not part of the application.
- The OHF-Voice Piper fork is GPL-3.0 in GitHub metadata. Evaluate license implications before any voice integration.
- `GSAP` and `React Bits` have unclear GitHub license metadata in this review. Neither is installed or copied.
- Other listed candidates remain for later capability phases. Their Windows behavior, package dependency trees, idle/peak resource use and end-to-end integration have not yet been tested.
