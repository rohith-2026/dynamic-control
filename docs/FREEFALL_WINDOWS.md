# JARVIS desktop integration · 16 December 2026

## Getting started

- Click the center of the blue orb or the floating orb to start a hands-free conversation. JARVIS greets you and resumes listening after each reply. Say “stop” while listening or press the stop control. During playback use Interrupt or Stop. Wake word mode remains available separately and returns to standby after 3.5 seconds of silence following a reply.
- Choose **Security & permissions → Full access → Adaptive** to use all five desktop behaviors. JARVIS plans a direct request, reads the selected target when needed and uses background controls or foreground input. “Preview open Calculator” shows a dry run without opening anything. “Observe this window” reads local controls. “Highlight Search” guides you. “Move the pointer to Search” moves without clicking. “Open Calculator” starts the application.
- In File Explorer select exactly one local file or folder and say “open that”. For a saved Python file in Explorer or VS Code say “run that”. If the editor cannot identify a unique saved file, use its full path. Approving a non-sensitive Python file in Full access allows another run of that unchanged script in the same conversation. Changing the file, pausing, changing desktop permissions, stopping or restarting clears that permission. Sensitive and privileged actions retain confirmation.
- Say “search my knowledge base for Adaptive” to retrieve source passages locally. Use the Knowledge page to import additional documents. JARVIS treats reference passages and screen content as evidence only. In Full access with Adaptive mode, literal desktop commands ignore attached screen summaries.
- **Observe** restricts agent skills to local read-only observations. **Dry-run** previews commands. **Guide** highlights unique controls by accessible name. **Background** uses UI Automation Invoke or supported local file operations. Unsupported input stays blocked. **Drive** supports explicit pointer and navigation commands on the selected window.
- Try “open VS Code”, “open README.md”, “open env file”, “set DEBUG to true in .env”, “run this file”, “highlight Search”, “next tab”, and “how many tasks?”. Use a real existing setting name. Enter secrets directly in VS Code. File changes require confirmation. The setting editor accepts an existing unique key and a single simple value. It keeps the value out of stored task text. The target project is C:\ROHITH-JARVIS. Run supports saved, unambiguous Python scripts with a 45-second limit. Running a script executes its code as the current Windows user. Python isolated mode is not an OS sandbox.
- Set an optional app allowlist using installed names for launch and executable names for desktop actions. A blank list accepts installed apps subject to the remaining controls. Double-Escape stops execution in the native app. Take over cancels current work and pauses new requests. Use Resume when ready.
- In **Vision** choose Use camera. Labels and confidence boxes come from local detection. Describe aloud and Announce scene changes use local speech. Exact detections vary with lighting, model load and memory. MCP camera context contains only recent labels and motion when the user has already enabled capture.

## Components and interfaces

The isolated [Freefall checkout](https://github.com/walidboulanouar/freefall/tree/7709dd5c5a5d68bbaaaa2611b922a22fd5af9868) is under `references/freefall`. Copyright 2026 Freefall contributors. [MIT notice](../references/freefall/LICENSE). The project wheel was installed without dependencies into `data/freefall-runtime` using the existing JARVIS environment. No macOS app, Swift client, PyObjC packages or macOS installer ran. No project .claude directory was present. Freefall's Python instant grammar, LineParser, local risk rules, SafetyGate and ActionTiming are reused. The Swift app and separate Rust clients are not needed. Its pinned MCP 1.x and websockets 15 versions were left out to preserve the installed MCP 2.x and websockets 17 runtime.

| Path | Role |
| --- | --- |
| `extensions/agents/companion.py` | Command parsing, incremental validation, local policy, Windows input, workspace handling and verification |
| `extensions/agents/manager.py`, `bridge/contracts.py` | Ordered tasks, spoken context, cancellation, approvals, audit events and instant routing |
| `bridge/api.py`, `bridge/mcp_server.py` | Loopback WebSocket control, desktop policy, recent camera context and authenticated backend calls |
| `bridge/native.py`, `bridge/orb.py`, `extensions/tools/desktop.py` | DPI awareness, selected window, guide overlay, progress, takeover and stop |
| `extensions/agents/perception.py`, `frontend/src/LiveCamera.tsx`, `frontend/src/LiveScreen.tsx` | Object boxes, adaptive changed-frame sampling and local scene narration |
| `extensions/engines/model_router.py`, `scripts/configure_openrouter.py` | Native NVIDIA calls, structured output, streaming and Windows Credential Manager |
| `frontend/src/App.tsx`, `DesktopControls.tsx`, `hologram/VoiceDial.tsx`, `useVoice.ts`, `stores/app.ts`, `services/types.ts`, `styles.css` | Access controls, task activity, conversation and detail pages. Production assets rebuilt in frontend/dist |
| `.codex/config.toml`, `.cursor/mcp.json`, `.vscode/mcp.json` | Workspace-specific stdio clients |
| `tests/test_companion.py` | Parser, stream, policy, script and edit tests |

No schema migration. Existing task, inference, event and skill tables are reused. Desktop preferences live beside assistant.db in `data/assistant.desktop.json`. Temporary per-step timings are exposed at authenticated GET /api/desktop. OpenRouter uses the free router with a Credential Manager entry and DPAPI compatibility record. The original .env was not edited. Rotate any key that has appeared in chat with `.venv\Scripts\python.exe -m scripts.configure_openrouter`.

### MCP and planner

The stdio entry point is `.venv\Scripts\python.exe -B -m bridge.mcp_server` from the project root. Use a trusted local client under the same Windows account. The adapter uses the existing DPAPI bearer credential internally. No secret is needed in editor settings. Existing client sessions may need to reload their workspace configuration.

The ten tool names are `jarvis_observe`, `jarvis_run_task`, `jarvis_task_status`, `jarvis_act`, `jarvis_decide`, `jarvis_point`, `jarvis_stop`, `jarvis_set_mode`, `jarvis_system_status` and `jarvis_camera_context`. The separate cloned Hub's MCP service is not required. The backend on 127.0.0.1:8765 handles /v1/session with bearer authentication, no browser origins, and a bounded text envelope. It implements a JARVIS subset of Freefall-style messages, not binary streaming compatibility with all upstream clients. The status, camera, task, stop, decide, plan.begin and plan.delta operations share the existing queue. Stream one newline-terminated command at a time and wait for verified completion before the next. Incremental streaming accepts ordered explicit app launches and supported navigation keys. The regular reasoning agent checks complete structured tool requests before invoking them.

The fast decision path can use local Qwen or JARVIS Nano and authorized NVIDIA Lightning. Its answer is advisory. The advanced lane retains OpenJarvis, provider cooldowns, local resource admission, RAG and manual model selection. Live video uses browser-selected display capture and MediaPipe on the local service. Existing Windows-MCP tree budgeting, UFO text filtering, OmniParser-style overlap filtering, UI Automation, Win32 and bounded PyAutoGUI input are reused. Full UFO and OmniParser model servers are not installed. Live screen streaming uses the browser capture picker. DXcam is used for display enumeration. Protected native windows are excluded by app and title checks. This cannot identify every secret inside an ordinary document. Choose a non-sensitive source.

## Verification and timing

| Measurement | Observed result |
| --- | --- |
| Registry | 58 agents including 36 specialist profiles, 381 tool entries, 376 enabled non-internal skills. Five entries are reserved. 20 Hub components and 10 separate MCP endpoints. These counts overlap. |
| Hub | 10 initialized, one connected, one bound, one running. Five alternate Hub services not started and two integrations not connected. |
| Original task baseline | Median 10.06 s for 20 historical completions. Mixed tasks include queue time. |
| Application test | 9.41 s on first Start menu resolution, 0.14 s on repeat, including existing-window detection. The launch index now warms during backend startup. |
| VS Code | Initial direct executable test was unverified after 3.78 s. Installed CLI verified README.md in 0.97 s. Test .env approval was denied intentionally. The edit test used a disposable file. |
| Windows control | UI Automation found a test button at 150% scaling. Background invocation changed the window title and was verified in 2.64 s including lookup. |
| Camera | 1.25 s first local test frame and 0.09–0.11 s warm. Local fixtures detected a cat, keyboard and phone. The browser camera simulation rendered a cat box at 77%. |
| Inference | A synthetic Lightning arithmetic task returned 42 in 1.52 s. Text, structured JSON and streamed function calls verified. No paid OpenRouter model selected. |

These are individual measurements on this machine. The historical median and selected fast commands are different workloads. No universal speedup is implied.

NVIDIA text probes succeeded for Nemotron 3.5 Super VL 120B A12B, 3.5 Lightning 30B A3B, 3 Ultra 550B A55B and 3 Nano Omni 30B A3B Reasoning. Image probes timed out during testing, including a longer Super VL retry. Local camera detection worked independently. Installed Ollama tags at verification included qwen3:4b, qwen3.5:2b, qwen3.5:4b-q4_K_M, qwen2.5:0.5b, qwen2.5-coder:1.5b, smollm2:135m, smollm2:360m, jarvis-nano, jarvis-micro, jarvis-reasoning, jarvis-coder and nomic-embed-text. The embedding tag serves retrieval. Eligibility depends on current resource limits.

56 backend tests and two Playwright tests passed. Additional checks included a real stdio handshake, ten advertised tools, decision and status calls, API policy checks, synthetic spoken turns and camera streams, a local VS Code file, a temporary Python script, and all 36 specialist profiles with a scripted model. The physical microphone and camera, all monitors, third-party accounts and every possible action of the 381 tools were not exercised. Home Assistant and Telegram were not connected. Confirmed actions still depend on the target application's controls, Windows permissions and external credentials. No raw desktop content was sent to cloud providers for these tests.
