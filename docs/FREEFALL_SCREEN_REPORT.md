# JARVIS screen, speech and runtime update

## Changes

- Reused the existing MIT FreeFall checkout at `references/freefall`, revision `7709dd5c5a5d68bbaaaa2611b922a22fd5af9868`. Built its Windows Graphics Capture backend into a small JARVIS helper; no unsigned MSI was executed.
- Added authenticated monitor discovery and a screen WebSocket in `bridge/api.py`. The helper runs only for an active share and stops on disconnect or emergency stop. It can restart once after a capture failure.
- Updated `frontend/src/LiveScreen.tsx`: choose either monitor, share across apps, preview locally, and stop explicitly. Removed the old stop-on-hidden behavior and fixed display loading before authentication. Allowed local blob image previews in the existing CSP.
- Coalesced changed frames and kept capture responsive while analysis runs. Live frames use the existing local vision/OCR route; they are not uploaded to cloud models.
- Added measured CPU/RAM history graphs to the command center and Diagnostics using `App.tsx`, `stores/app.ts`, and `styles.css`.
- Fixed the speech fallback losing commands after “Hey Jarvis.” Hands-free listening continues across app switches and can resume after a backend disconnection. Files: `extensions/speech/local.py`, `frontend/src/useVoice.ts`.
- Bypassed the exhausted keyless search provider when no search engine/key is configured. Added one Bing fallback for empty search results or unusable source links in `extensions/tools/registry.py`. Explicit URL fetch failures are not sent to search engines.
- Existing desktop policy verified: Full access, Adaptive, unpaused. No provider keys were changed.

## Verification

- Backend tests: 23 passed. Router/speech tests: 21 passed, including preservation of the command after a weak wake-word hit.
- Frontend TypeScript and production build passed.
- FreeFall Windows library: 41 unit tests passed. Its separately gated desktop end-to-end tests were not counted as live execution evidence.
- Real capture verified on both monitors: 1920×1080 at (0,0), and 1920×1200 at (-1920,0). Frames were processed in memory without saving screenshots.
- Authenticated screen WebSocket returned valid JPEG frames and local Windows OCR results. Capture helper stopped after disconnect.
- Edge browser test verified that the Share button enables after sign-in, the preview decodes, Stop works, and both graphs render measured history.
- Local Kokoro synthesized 24 kHz audio. No physical microphone recording or playback acceptance test was performed in this update.
- A private calculator task completed. After the search fix, a live-web task completed with cricket-score source links. Search snippets are not guaranteed to be up-to-the-second scores.

## Run

From PowerShell:

```powershell
cd C:\ROHITH-JARVIS
.\.venv\Scripts\python.exe -m bridge.desktop --native
```

Native mode supplies the existing floating orb and window context bridge. In Vision, select a display and click **Share selected display**. A share continues while switching applications. Use **Stop screen sharing** to end it.

To rebuild the capture helper:

```powershell
$env:CARGO_TARGET_DIR = 'C:\ROHITH-JARVIS\data\freefall-capture-target'
cargo build --locked --manifest-path extensions/freefall_capture/Cargo.toml
```

## Limits

- One selected monitor is shared at a time; simultaneous all-monitor capture is not implemented.
- The tested screen-analysis path used Windows OCR. Rich visual understanding depends on an installed vision model that fits available RAM.
- Physical wake-word accuracy, desktop capture under every GPU/display configuration, and arbitrary complex autonomous tasks are not fully verified. These checks do not prove all tools and agents work for every task.
- FreeFall's Windows client remains an upstream preview. The existing desktop automation system continues to execute actions; this new helper supplies capture.
