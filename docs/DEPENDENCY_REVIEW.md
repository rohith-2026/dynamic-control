# Dependency and reuse review

Reviewed December 15, 2026. This is an integration assessment, not a security certification.
OpenJarvis was subsequently cloned intact into `core/openjarvis` at the reviewed
revision. No UI candidate graphics, audio, model weights or components were copied.

## OpenJarvis

- Repository: https://github.com/open-jarvis/OpenJarvis
- Inspected main revision: `69f66a83fa9dd2b2bc5f6f417fe0ed50fa9a82c0`.
- License: Apache-2.0, verified in LICENSE and project metadata.
- Project attribution: README links https://openjarvis.stanford.edu/.
- Documentation: https://open-jarvis.github.io/OpenJarvis/getting-started/install/
- Current Python requirement: >=3.11,<3.14. Existing Python 3.11.9 is in range.
- Current README documents native Windows installation and packaged desktop releases.
  Native compatibility still needs an import/runtime test on this machine.
- Core requirements include HTTP clients, psutil, datasets/PyArrow, CLI/configuration
  packages, cloud SDKs and optional native acceleration. The server extra supplies
  FastAPI, Uvicorn and document parsers. Installing the entire desktop extra would
  also bring speech dependencies; add those only at the voice phase.
- Existing LiteLLM is 1.113.5; upstream's optional inference-litellm extra pins
  1.109.1. Do not install that extra or downgrade the working inference stack.
  The adaptive router should remain the engine implementation.

### Native interfaces inspected

- `engine/_stubs.py`: InferenceEngine.generate, stream, list_models and health.
- `agents/native_react.py`: NativeReActAgent supports bounded max_turns,
  tool lists, agent context, capability policy, rate limiter, and confirmation
  callback. The native loop guard checks repeated calls.
- `tools/_stubs.py`: BaseTool, ToolSpec and ToolExecutor provide discovery
  metadata, dispatch, confirmation, capabilities, rate checks and bounded workers.
- `agents/_stubs.py`: AgentContext, AgentResult and conversation assembly.

Use the native agent loop with policy-enforcing tool adapters. Do not reimplement
ReAct or register the unrestricted upstream shell/file tools. Native tool timeout
uses threads: cancellation does not stop an already-running Python function.
Managed subprocesses require explicit process ownership and termination controls.
Keep framework thought/trace content out of UI events and audit logs; expose
operation names, arguments permitted for display, results and state only.

## UI candidates

| Repository | License checked | Inspected implementation | Assessment |
|---|---|---|---|
| https://github.com/xxjun9527/jarvis-holographic | MIT | React 18/R3F 8/Three 0.164 manifest; HolographicEarth.tsx | Working procedural geometry patterns, but component includes terrain, texture assets and scene-specific integration. Not a drop-in neural core. Avoid importing its assets without separate provenance review. |
| https://github.com/theRealProHacker/jarvis-ui | No license file found; GitHub license null | Monorepo manifests, component tree and dependency graph | Rich component catalog, but no reuse permission established. Exclude from code reuse. |
| https://github.com/aligh993/JARVIS | MIT | Two HTML files; dashboard styling and canvas layout | Small standalone HUD; adapting to typed React state would need substantial integration. Not evidence of desktop backend functionality. |
| https://github.com/dhananjay09892/JARVIS | MIT | React 19/R3F 9 manifest, App voice event machine, bridge/tests tree | Strongest functional UI candidate. Coupled to Claude SDK/Node bridge and audio/camera lifecycle; do not import wholesale or replace the requested OpenJarvis backend. Component-level review remains before reuse. |
| https://github.com/steffenpharai/jarvis-lab | MIT | Python tool registry and project tree | Jetson-oriented stack; tool metadata exists, but confirmation query flags are insufficient for this application's approval boundary. Not a Windows runtime replacement. |

No candidate's test suite was executed or license compatibility of all transitive
assets/dependencies certified. Resolve exact frontend versions and preserve notices
before any component extraction. Original procedural visuals remain an option when
adapting a component costs more than implementing the required small component.

## Existing packages (unchanged)

| Package | Installed version | Metadata license |
|---|---|---|
| LiteLLM | 1.113.5 | MIT |
| psutil | 7.2.2 | BSD-3-Clause |
| python-dotenv | 1.2.4 | BSD-3-Clause |
| Pydantic | 2.14.4 | MIT |
| HTTPX | 0.29.0 | BSD-3-Clause |
| NumPy | 2.4.6 | BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0 |

## Authorized backend installation

The user's AGENTS.md says: "Install packages and dependencies only when I explicitly
request installation or authorize it." The user subsequently authorized required
backend dependencies. UI dependencies and Rust/Cargo were not installed.

The full upstream dependency resolution proposed downgrading HTTPX from 0.29.0 to
0.28.1 for an unused Telegram dependency. Native agent imports already work from
the source checkout, so the application uses that pinned source runtime and only
installs required API packages. No additional environment, Ollama installation or
model-weight download was needed. Existing inference packages remain unchanged.

Added packages are FastAPI 0.168.1 (MIT), Uvicorn 0.57.0 (BSD-3-Clause),
Starlette 1.10.0 (BSD-3-Clause), annotated-doc 0.0.7 (MIT), and
opentelemetry-api 1.46.1 (Apache-2.0). Exact versions are pinned in
`requirements-backend.txt`. Optional framework integrations are not all installed
or verified; this integration exposes only the explicitly tested native agents/tools.
