# ROHITH JARVIS · Dynamic Control

**A Windows AI assistant you can inspect and stop.** Ask for a system reading, watch the task in a browser, and decide whether to allow a desktop action.

**[Watch the 60-second Windows demo](https://dynamic-control.shiningchest128.chatgpt.site/#walkthrough)** · [Product page](https://dynamic-control.shiningchest128.chatgpt.site) · [Development updates](docs/updates)

Watch JARVIS find the time and room for a design review in a local project brief, then see where to review desktop permissions. The search runs without a cloud API key.

[![Play the walkthrough of the JARVIS command center on Windows, showing CPU and memory readings](https://dynamic-control.shiningchest128.chatgpt.site/command.jpg)](https://dynamic-control.shiningchest128.chatgpt.site/#walkthrough)

[Try it on Windows](#windows-setup) · [Find a first issue](https://github.com/rohith-2026/dynamic-control/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22) · [Help wanted](https://github.com/rohith-2026/dynamic-control/issues?q=is%3Aissue+is%3Aopen+label%3A%22help+wanted%22) · [Project status](IMPLEMENTATION.md)

> **Developer preview.** The current interface runs in your browser with a local Python backend. The [Windows x64 online installer](https://github.com/rohith-2026/dynamic-control/releases/tag/v0.2.0-preview.1) is unsigned. It requires Git for Windows, Python 3.11, Node.js 24 with npm and an internet connection. Verify its SHA-256 before running.

[![Windows checks](https://github.com/rohith-2026/dynamic-control/actions/workflows/windows.yml/badge.svg?branch=main)](https://github.com/rohith-2026/dynamic-control/actions/workflows/windows.yml)

## What can I try?

| Try this | What to look for |
| --- | --- |
| Check resource usage | The command center shows CPU and RAM readings. On low-memory systems the 3D view can switch to a simpler display. |
| Ask a question | Follow the task from submission to its result. Model availability depends on your local setup and provider configuration. |
| Use private mode | The router requires an eligible local model. If none is available, the request should stop without switching to a cloud provider. |
| Review a desktop action | Supported app and URL launches require approval. Use the emergency stop to cancel work and pause new tasks. |

## Windows setup

Use Git, Python 3.11 with the Windows Python launcher, and Node.js with npm. Start in PowerShell in the folder where you keep projects. Review the scripts before running them. Run each block separately and stop if a command fails.

**Quick start on a fresh clone**

```powershell
git clone https://github.com/rohith-2026/dynamic-control.git
Set-Location dynamic-control
.\scripts\quickstart.ps1
```

The [setup script](scripts/quickstart.ps1) creates a Python environment if needed, fetches the pinned OpenJarvis source, installs backend dependencies, rebuilds the frontend with `npm ci`, and opens the command center. Use a fresh clone because `npm ci` replaces the frontend dependency directory.

To build without opening a window, use `.\scripts\quickstart.ps1 -SkipLaunch`. This path passed [Windows CI](https://github.com/rohith-2026/dynamic-control/actions/runs/51922051526) with Python 3.11 and Node.js 24. Interactive launch and live provider calls still need [Windows testers](https://github.com/rohith-2026/dynamic-control/issues/1).

### Manual setup

Use these steps **instead of** the quick start if you want to inspect each stage.

**1. Clone the project and create a clean environment.**

```powershell
git clone https://github.com/rohith-2026/dynamic-control.git
Set-Location dynamic-control
py -3.11 -m venv .venv
```

**2. Restore the OpenJarvis dependency.** The setup script expects this separate checkout. On an existing installation, check the revision before changing it.

```powershell
git clone https://github.com/open-jarvis/OpenJarvis.git core/openjarvis
git -C core/openjarvis checkout --detach 69f66a83fa9dd2b2bc5f6f417fe0ed50fa9a82c0
.\scripts\setup.ps1
```

**3. Build the browser interface and launch it.**

```powershell
npm --prefix frontend ci
npm --prefix frontend run build
.\scripts\open.ps1
```

Use the window opened by the launcher. Direct access to the local server should show a locked screen. Run `open.ps1` again for a fresh session. Keep the one-use link private.

## First check

In another PowerShell window at the repository root, inspect the service before configuring a provider.

```powershell
.\scripts\status.ps1
.\.venv\Scripts\python.exe -m bridge.control resources
.\.venv\Scripts\python.exe -m bridge.control models
```

With a [model configured](docs/BACKEND.md), try a read-only task. The first command returns a task ID. The second lists the results.

```powershell
.\.venv\Scripts\python.exe -m bridge.control ask 'Show my CPU and RAM usage.'
.\.venv\Scripts\python.exe -m bridge.control tasks
```

Run `.\scripts\stop.ps1` to shut down. For backend-only development use `.\scripts\start.ps1` instead of the UI launcher.

## How it works

```mermaid
flowchart TD
  UI["React command center"] --> API["Local FastAPI service"]
  CLI["Python CLI"] --> API
  API --> Agent["OpenJarvis agent"]
  Agent --> Router["Model router"]
  Router --> Local["Local model"]
  Router --> Cloud["Cloud provider when allowed"]
  Agent --> Gate["Desktop action approval"]
  Gate -->|Approved| Action["Allowed action"]
  Gate -->|Declined| Stop["Stop action"]
```

The service listens on loopback. A local interface can still use hosted models. Read [model selection and permissions](docs/BACKEND.md) before sending personal information.

## Contribute

Read the [contributor guide](CONTRIBUTING.md), then start with a [Windows setup check](https://github.com/rohith-2026/dynamic-control/issues/1) or pick a small UI or model-routing fix. A report of the first failing command is useful even without a code change.

1. Fork this repository and branch from `main`. Keep the change focused on one issue.
2. Work in `bridge/` for the API, `extensions/` for model routing, `frontend/` for the interface, or `tests/` for regression coverage.
3. Run the relevant checks below. The browser tests require the local backend and Chrome.
4. Open a pull request against `main`. Link the issue, explain the change, and list the checks you ran and anything still untested.

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
npm --prefix frontend run build
npm --prefix frontend test
```

Never include API keys, launch tickets, private documents, model weights, local databases or virtual environments in a report or commit. Use synthetic data for screenshots. Keep third-party attribution intact.

## Roadmap

| Priority | Help needed |
| --- | --- |
| First launch | Reproduce a clean Windows install, document failures, and automate a startup check. |
| Local inference | Test memory limits, private routing and offline speech with reproducible inputs. |
| Desktop experience | Improve keyboard access, verify approval and cancellation behavior, and test native packaging. |
| Repository size | Identify runtime dependencies before separating reference projects from the main checkout. |

## Documentation

[Backend and model setup](docs/BACKEND.md) · [Local voice, vision and knowledge](docs/LOCAL_CAPABILITIES.md) · [UI and testing](docs/UI.md) · [Verification log](IMPLEMENTATION.md) · [Dependency review](docs/DEPENDENCY_REVIEW.md) · [Third-party projects](THIRD_PARTY_REPOSITORIES.md)

Project code is available under the [MIT license](LICENSE). Third-party components retain their respective licenses.
