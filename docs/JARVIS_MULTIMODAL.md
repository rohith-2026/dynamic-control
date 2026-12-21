# JARVIS multimodal upgrade

[Full agent and tool inventory](JARVIS_LIVE_INVENTORY.md) · [JSON snapshot](JARVIS_LIVE_INVENTORY.json)

## Run and refresh

From C:\ROHITH-JARVIS in PowerShell, launch one Windows session with `.\.venv\Scripts\pythonw.exe -m bridge.desktop --native`. The launcher reuses a healthy backend. Check it with `.\.venv\Scripts\python.exe -m bridge.control status`. Rebuild the inventory with `.\.venv\Scripts\python.exe -m scripts.capability_report`. Stop the backend with `.\.venv\Scripts\python.exe -m bridge.control stop`. Emergency stop in Security cancels queued work and blocks new operations. An already dispatched OS action or cloud request cannot always be undone.

## Using the upgrade

- Vision opens a selected camera or a screen chosen in the system picker. Camera starts with local motion analysis. Detection pauses below 1.2 GiB available. Use Capture still for a question. The NVIDIA button sends that still and question once and is hidden in private mode. Live frame analysis never uses cloud vision.
- Selecting foreground awareness also reads the active Windows application outside the shared screen. Accessible controls use a separate five-second process. Titles, OCR and labels can still contain private information. Redaction is best effort.
- Enable the context checkbox to attach recent summaries to chat and voice. The tab drops stale readings after 20 seconds. When context is attached the agent can use local observation tools only. Private inference keeps prompts local. Otherwise the configured provider may receive summaries. Model answers can quote context and remain in normal chat history. Camera, screen and microphone recordings are not archived by default.
- Select the microphone and local playback voice in Command. Talk and Dictate use interim recognition and a final result. Hands-free and Hey Jarvis stop on interruption or hiding. Choose Kokoro for chunked local playback, or a Windows voice when memory is tight.
- Security lists per-tool switches and the global observation restriction. Changes are persisted when no tasks are active. Read-only tools run within the existing automatic budget. Explicit launch requests for installed apps run without a JARVIS prompt. Say “Open VS Code” or “Launch Paint”. Windows can still require UAC. Commands, file changes and other sensitive actions keep their approval checks. A three-frame open palm can trigger emergency stop only when enabled for that camera session.
- Diagnostics shows memory, processor, adapter traffic, GPU engine peak, dedicated usage, disk status, hardware class count and Ollama process memory. Hardware polling runs on demand at most every 90 seconds. Alerts are advisory, based on sampled readings or recent event IDs. Adapter link state does not guarantee internet connectivity.

## Source bindings

Each exact revision is linked in the inventory. These are scoped integrations. The large upstream applications are not launched alongside JARVIS.

| Repository | License observed | Binding |
|---|---|---|
| Microsoft UFO | MIT | Pinned TextControlFilter ranks visible accessibility controls by question. |
| Microsoft OmniParser | CC BY 4.0 in checkout | Adapted overlap rule from util/utils.py for accessibility rectangles. Retains smaller UI controls. No icon detector or caption weights. |
| Windows MCP | MIT | Pinned TreeElementBudget limits the Windows accessibility walk. Full server requires a different Python version. |
| Open Interpreter | Apache-2.0 | Pinned review-agent rubric in the code reviewer with limited tool selection. No independent Rust shell session. |
| OpenCV | Apache-2.0 | Existing Python runtime computes motion and brightness. Source checkout is opencv-source. The interrupted original checkout remains intact. |
| MediaPipe | Apache-2.0 | Local EfficientDet Lite0, gesture recognition and lite body pose via Tasks. |
| Ultralytics | AGPL-3.0 | Reads the COCO names table to normalize object IDs. No YOLO training or inference runtime. |
| DXcam | MIT | Enumerates graphics outputs. User-selected frames come from the browser capture picker. |
| PyAutoGUI | BSD | Optional pointer centering on an approved, focused primary-screen window. |
| psutil | BSD | CPU, memory, battery, network rates and process inventory. |
| Faster Whisper | MIT | Tiny English CPU int8 with voice activity filtering. |
| Kokoro | Apache-2.0 | Local quantized ONNX model and Heart voice through kokoro-onnx. |
| openWakeWord | Apache-2.0 code | ONNX Hey Jarvis and acoustic feature models. Windows recognition fallback. |
| Mem0 | Apache-2.0 | Pinned SQLiteManager stores up to ten agent/state pairs per conversation. Retrieval returns the latest five on history questions. |

Review upstream notices and individual model terms before redistribution. The code licenses do not establish rights for every model file.

## Changes

| Area | Source files |
|---|---|
| API, configuration and local adapter loading | bridge/api.py, bridge/contracts.py, bridge/runtime.py, bridge/settings.py, config/backend.toml |
| Agents, policy and memory | extensions/agents/manager.py, extensions/agents/specialists.py, extensions/agents/perception.py, extensions/security/execution.py, extensions/memory/store.py, migrations/004_skills.sql |
| Desktop and telemetry | extensions/tools/desktop.py, extensions/tools/registry.py, extensions/telemetry/system.py, extensions/telemetry/awareness.py |
| AI and voice | extensions/engines/model_router.py, extensions/engines/model_registry.py, extensions/speech/local.py |
| Interface | frontend/src/App.tsx, LiveCamera.tsx, LiveScreen.tsx, services/context.ts, services/types.ts, stores/app.ts, useVoice.ts, styles.css and rebuilt frontend/dist assets |
| Setup, checks and reporting | requirements-perception.txt, scripts/perception_assets.py, scripts/check_nvidia.py, scripts/capability_report.py, tests/test_perception.py, docs/JARVIS_MULTIMODAL.md, docs/JARVIS_LIVE_INVENTORY.md and .json |

Migration 004 adds skill_settings and an event index. Mem0 uses a separate assistant.activity.db to avoid conflicting message tables, pruned at startup with the existing 30-day policy. The event log is bounded to 5,000 entries. The router keeps its existing metrics database. No credentials are included in the reports.

Installed 22 pinned packages under data/perception-runtime with --no-deps, reusing the backend's OpenCV, NumPy, CTranslate2 and ONNX Runtime. See requirements-perception.txt for versions. The optional dependencies are isolated by directory and share the Python interpreter. Downloaded twelve initial model and configuration files under models/perception, models/tiny.en, models/wake and models/kokoro. The speech worker releases its process after 45 idle seconds.


## Three-provider routing and speech update

| Workload | First choice | Fallback |
|---|---|---|
| Short questions, everyday tasks and general conversation | Gemini | NVIDIA, then OpenRouter Free |
| Code and analysis | NVIDIA | Gemini, then OpenRouter Free |
| Selected cloud model | The selected model, when available | Other eligible candidates, then local inference |
| Private inference or offline indicator | Installed local models only | Lower-memory models inside CPU and memory limits |
| Webcam and screen samples | Local CV and OCR | Vision models when eligible, cloud only for individually approved stills |

The cloud path skips missing keys and applies cooldowns after failed calls. Model-specific HTTP errors can skip a single model. Provider authentication, credit and quota errors skip the corresponding provider. An offline indication skips cloud calls. Local weights are selected against installed inventory and resource checks. Very low RAM or high load can leave no eligible language model. Selecting an explicit local model pins it.

OpenRouter returned HTTP 200 on the account check and identified a free-tier account. The default is [OpenRouter Free](https://openrouter.ai/openrouter/free). This path accepts only the free router and IDs ending in `:free`. The selected downstream model can change. [Free access is rate limited](https://openrouter.ai/collections/free-models/). The other providers continue to use their existing configured credentials and service terms. Cloud text failover can send the same conversation and permitted context to another provider. No cloud service received physical camera or microphone samples during verification.

The new key is protected by Windows DPAPI for this user in data/openrouter.dpapi. Rotate the exposed key in the provider dashboard and replace it with `.\.venv\Scripts\python.exe -m scripts.configure_openrouter` using the hidden prompt. An explicit OPENROUTER_API_KEY environment setting takes precedence. Secrets are excluded from the registry and report. The project does not grant new external accounts, UAC privileges or paid OpenRouter access.

Use `.\.venv\Scripts\python.exe -m scripts.check_providers` for a fresh live check. This consumes provider requests. The isolated math specialist selected the calculator and correctly answered 12 × 13 using each provider independently. End-to-end times for two model turns and the tool call were 10.81 s on Gemini, 2.08 s on NVIDIA and 2.91 s on OpenRouter. These are one-off measurements. With a forced offline indicator and the real Ollama service, Qwen 2.5 0.5B replied in 7.8 s with zero cloud attempts at roughly 2.46 GiB free. Unit tests cover 429, 401 and 402 fallback using simulated failures.

The OpenJarvis orchestrator, operative and deep_research agents each called system_resources and reported total RAM in isolated, live tests. Their tool requests use a validated JSON envelope over the text adapter. Tool execution remains with the framework. The embedded agent and background job adapters each completed a separate arithmetic task via the same task queue. A delegated job inherits the requested model and privacy state and cannot create further jobs. Jobs are submitted on demand. Older queued third-party jobs are not automatically replayed.

For speech, Whisper Small English is preferred with at least 2.6 GiB free, Base English with 1.15 GiB, then Tiny English. Existing eligible models are reused until idle. Automatic microphone gain, mono capture, speech padding, vocabulary hints and a wider final decoding search are enabled. Whisper Base transcribed a generated “Hey Jarvis, what time is it?” accurately and openWakeWord recognized the trigger. The final API check recorded 6.54 s to generate the test phrase, 3.51 s to transcribe it, 4.08 s for wake recognition and 2.13 s for warm transcription. Cold starts may be slow under load. Windows recognition and system speech are fallbacks. No general claim of accuracy for the user's microphone or accent has been verified.

Additional files changed include extensions/engines/adaptive_ram.py, extensions/engines/openjarvis_engine.py, scripts/configure_openrouter.py, scripts/check_providers.py, tests/test_router.py and model files in models/base.en and models/small.en. The existing router, speech, UI and Hub adapters listed above also received this update.


## Verification and service status

| Service | Result |
|---|---|
| Native desktop, loopback API and SQLite | Authenticated restart observed. Two queue workers online. One-use tickets, origin checks, no raw observations in task requests and revoked camera access covered by tests. |
| Specialist execution | 22 registered framework agents and 36 specialist profiles plus Auto. New profiles cover camera observations, visible errors, window control and performance. Twelve framework entries need external runtimes or providers. |
| Tools | 381 entries, including 357 approval-gated, two direct app launch tools, 17 within automatic policy and five reserved. 64 embedded Hub bindings detected. These are registry checks. External accounts and every side effect have not been exercised. |
| Knowledge and memory | Seven indexed sources at the check. Existing SQLite retrieval retained. Agent activity scoped by conversation. |
| Live camera | Generated browser media verified WebSocket capture, navigation and stop in low-memory OpenCV mode. The authenticated WebSocket also ran the three local models on OpenCV basketball photos, finding two people and 12 then eight visible pose points. The first frame took 1.28 s and the next 0.30 s including pacing. Standalone warm-frame tests took 79–120 ms. Camera test process used about 232 MiB. A further sample from the MediaPipe checkout produced Pointing_Up. This verifies a detection output only. The physical gesture and emergency action were not exercised. |
| Screen | Windows UI Automation returned 12 controls and DXcam reported one output. Generated image OCR regression test uses the actual installed Windows recognizer. |
| Voice | Generated audio passed Kokoro to Whisper and Hey Jarvis detection in local inference. Recognition is English. Interim transcription uses periodic WAV chunks and final recognition. Kokoro buffers text chunks after a final reply. Windows playback is the fallback. |
| Cloud | The NVIDIA catalog returned 33 entries. Three of five selected Nemotron text probes passed. Super VL and Nano Omni also passed still-image tests. Ultra returned 503 and Bolt returned 400. The live Super VL route answered a generated color question in 3.51 s and arithmetic in 0.50 s. Gemini remains configured. The provider calculator tests use the JARVIS tool protocol. They do not establish native provider audio, video or function-call support. |
| Local AI | The inventory lists installed Ollama and OpenVINO profiles separately from configured cloud entries. Loading still depends on live RAM, utilization, runtime availability and admission checks. During checks, no Ollama model was resident. |
| Hardware | The inventory captured total RAM 15.68 GiB, available 2.27 GiB, backend tree 404 MiB, CPU 42.7%, Iris Xe busiest engine 42%, dedicated VRAM used 0 GiB and a 13.1 ms health request. These are single samples under load. Free memory fell below 1 GiB during testing. Temperatures were unavailable. |


## Boundaries and remaining checks

The TypeScript production build succeeded and 42 Python tests passed, including the Windows OCR round trip, denied cross-origin camera connection, low-memory motion tracking, transient observation handling, permission changes and private routing. A dispatch test exercised all 36 specialist profiles with a controlled inference response. The live tool tests above covered a subset. Seven installed application names resolved and reached the intercepted Windows launch call without a popup. The browser automation used generated media and a graphics fallback. Physical laptop camera, microphone, speaker, wake accuracy, open-palm stop and multiple physical monitors still require device testing.

Motion and visible landmarks support simple scene changes and arm movement estimates. Arbitrary human activity recognition, comprehensive UI parsing, automatic crash diagnosis and arbitrary autonomous Windows workflows remain incomplete. Desktop actions require one matching application window. Ambiguous targets fail closed. Focus changes may be rejected by Windows. No destructive desktop action, external messaging, third-party account login, privilege elevation or deliberate process crash was tested.

Read-only restrictions cover tools offered through the JARVIS registry. Provider-specific agents and third-party runtimes can have separate requirements. This is not a process sandbox. The installation does not add arbitrary shell autonomy, an unrestricted dynamic plugin loader, full per-directory policy editing, independent hard termination for every synchronous third-party tool, continuous audio-token streaming, or guaranteed availability during resource exhaustion. The existing task limits, explicit approvals and backend crash supervisor remain in place.

The embedded Hub initializes 64 tool bindings. The bridge leaves its separate phone, clipboard, scheduler, MCP and wake listeners stopped. Local JARVIS voice is independent. Home Assistant and Telegram were not connected. The camera model path pauses below its memory threshold. Speech can switch to Windows when its worker cannot start. NVIDIA, Gemini and OpenRouter availability, provider rate limits, credentials and local memory change over time. The probe file data/nvidia-capabilities.json records successful modalities and timing, without credentials. Only the tested model IDs are added to dynamic NVIDIA selection. The existing environment-selected model remains configurable.
