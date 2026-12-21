# Holographic command center

The frontend is a single React/TypeScript/Vite application served by the local
FastAPI backend. It has one shared Zustand state and one event stream per window.
The central golden sphere uses Three.js and an adapted Fibonacci sphere helper
from [aligh993/JARVIS](https://github.com/aligh993/JARVIS) at
`c52bfaec97dae31ca40828039899b4c43c7816a2` (MIT; complete notice in
`frontend/public/licenses/golden-core-MIT.txt`). Core nodes, task state, models,
CPU/RAM, conversation and tool activity come from real backend data.

The UI provides command center, conversation history, model management, local
knowledge, image vision, tasks, diagnostics, security and settings. It displays
unavailable sensors as N/A. The security screen lists read-only tools and
approval-gated browser/app launch actions. The emergency stop is available in
the navigation and security screen.

When available RAM is below 1 GiB, the UI renders a simple CSS core and does not
load Three.js. Higher profiles load the 3D scene on demand. Rendering pauses while
the document is hidden; low/balanced/high profiles target 15/30/60 FPS. Manual
visual settings cannot override a stricter measured resource profile. Compact
mode collapses diagnostics and core. The UI respects reduced-motion preferences.

## Build and run

```powershell
cd C:\ROHITH-JARVIS\frontend
npm ci
npm run build
cd ..
.\scripts\open.ps1
```

`npm ci` installs only the pinned frontend dependencies in `frontend/package-lock.json`.
The build copies third-party notices into the locally served `dist/licenses` folder.
`open.ps1` starts the backend only if needed and opens a one-use link in the default
browser. Run `scripts/stop.ps1` to stop the backend. No browser credential is stored
in localStorage. Existing `.env` and model weights are unchanged.

## Verification and packaging status

```powershell
cd C:\ROHITH-JARVIS\frontend
npm run build
npm test
```

The two Playwright/Chrome tests verify protected launch, actual backend connection,
real telemetry, model/security navigation and locked direct access. The captured
1440×900 view is `data/ui-command-center.png`. Build and tests were run against
the local backend on December 15, 2026. The captured machine was in critical
resource mode; the screenshot therefore shows the simplified core by design.

The native Tauri application is **not packaged**. OpenJarvis's Tauri source was
inspected; its lifecycle is coupled to upstream runtime provisioning and model
downloads, so it was not copied into this application. Rust/Cargo and a verified
Windows native build toolchain were not available on this machine. The browser UI
is the working application surface until a controlled native shell is implemented.
