# Local capabilities

No paid or key-based API is required for these features. The existing Gemini and NVIDIA adapters remain optional. With Private inference enabled, chat stays on the existing local router; the new document, voice and vision paths are local-only.

## Enabled

- **Local knowledge:** upload `.txt`, `.md`, `.csv`, `.json`, `.html`, `.pdf` or `.docx` files in the browser (1 MB source-file limit; 256 KB extracted-text limit per document and 20 MB total). PDF and Word text is extracted locally. SQLite FTS5 and the optional local Ollama `nomic-embed-text` model provide hybrid keyword/semantic retrieval; semantic indexing is skipped when free RAM is below 1.5 GiB or Ollama is unavailable. If the user turns Private inference off, retrieved excerpts may be sent to the selected cloud provider as model context.
- **Offline voice input:** the user starts an 8-second microphone capture; the browser encodes mono 16 kHz PCM and sends it to the local backend. Windows System.Speech performs offline dictation using the installed `en-GB` recognizer. Captures are temporary and deleted after transcription. No wake-word listener runs.
- **Voice output:** assistant responses can be spoken with the browser/Windows speech synthesis engine. No TTS API is called.
- **Local vision:** users can capture a still with an explicitly enabled camera or choose an image. JARVIS scales it to at most 640×480 and sends it to an installed Ollama vision model only if the live RAM admission check passes. Images are not stored. No model is downloaded automatically.
- **Approval-gated desktop actions:** opening HTTP(S) addresses, launching allowlisted apps, shell execution, file writes, code execution, browser navigation, network requests, and connected external actions use the JARVIS allow/deny queue. Approvals expire after 60 seconds and are denied on cancellation or emergency stop. Administrator actions are not exposed.
- **OpenJarvis tool set:** the Windows-registered OpenJarvis tools are exposed through JARVIS's current adaptive inference engine and central approval queue. The API/UI currently lists 22 agent registry entries and 59 total tools, including 52 upstream tools plus the existing JARVIS tools. File, shell, code, browser, network and external actions require per-action approval. Tools needing Docker, a connected channel, or provider credentials can remain unavailable until configured.
- **Tauri shell source:** `frontend/src-tauri` opens the existing authenticated loopback UI and reuses the project's backend launcher. Run `npm run desktop:dev` from `frontend` after installing the Windows Rust MSVC toolchain. `npm run desktop:build` is configured for an NSIS bundle. An installed shell also needs the project checkout path in `ROHITH_JARVIS_ROOT`.

## Machine and build limits

- At the last check, the host had about 3.8 GiB free RAM. No installed vision-capable Ollama model passed the model-size-plus-runtime-headroom admission check, so the vision UI reports unavailable until more memory is free. It never falls back to a cloud model.
- The offline recognizer smoke check accepted a silent WAV and returned no text; an actual spoken recording still needs a user-permitted microphone check.
- Rust is installed. The Visual Studio C++ Build Tools installer is waiting at a Windows elevation prompt; until it completes, the Tauri executable and installer cannot be built. The shell expects this project's `.venv` and source checkout, so the configured shell is not a portable self-contained installer.
- Voice dictation currently uses the installed English (UK) Windows recognizer. Wake word, continuous listening and interruption are not enabled.
- Vision is still-image analysis; gesture recognition is not implemented.
- Wake word, continuous listening and interruption are not enabled. Faster Whisper is installed but has no model weights and is not yet used by the dictation path.
- Vision is still-image analysis; gesture recognition is not implemented.
- Playwright, APScheduler, MCP, AWS SDK and Windows automation libraries are installed, but browser automation, scheduled jobs, MCP server hosting, AWS tools and broader desktop automation are not yet wired into the application.
- The full 321-tool Ankit JARVIS repository is cloned under `references/JARVIS-ankitjha67` but is not loaded into the app. Its project requires Python 3.12 while this backend uses Python 3.11, and GitHub reports no license metadata for the clone; its README displays an MIT badge. Its own Hub, stores and provider router also need an integration layer before those tools can share this backend's model router and approvals.

## API cost

The above local paths do not call Gemini, NVIDIA, or any free-tier remote API. Keeping **Private inference** enabled prevents the chat router from falling back to cloud. Gemini/NVIDIA requests remain possible only when the user explicitly turns that setting off; provider pricing and free quotas are outside this local implementation.
