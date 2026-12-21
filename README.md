# ROHITH JARVIS

OpenJarvis backend connected to the existing adaptive inference router and a
browser-based holographic command center. Gemini, NVIDIA, Ollama, OpenVINO and
AirLLM paths are preserved.

```powershell
.\scripts\open.ps1
# For backend-only operation:
.\scripts\start.ps1
.\.venv\Scripts\python.exe -m bridge.control ask 'JARVIS, show CPU and RAM usage.'
.\.venv\Scripts\python.exe -m bridge.control tasks
.\scripts\stop.ps1
```

- [Backend setup, models, API, permissions and rollback](docs/BACKEND.md)
- [Local voice, vision, knowledge and desktop actions](docs/LOCAL_CAPABILITIES.md)
- [UI build, launch and verification](docs/UI.md)
- [Implementation checklist and actual verification](IMPLEMENTATION.md)
- [Dependency and repository review](docs/DEPENDENCY_REVIEW.md)
- [Repository integration register](THIRD_PARTY_REPOSITORIES.md)

The API is authenticated and loopback-only. The interface uses a one-use launch
ticket; open it with `scripts/open.ps1`. The backend provides local document
retrieval, offline push-to-talk, local vision with RAM checks, and a small set of
approval-gated desktop actions. Native packaging and broader automation remain
in progress; see [local capability limits](docs/LOCAL_CAPABILITIES.md).
