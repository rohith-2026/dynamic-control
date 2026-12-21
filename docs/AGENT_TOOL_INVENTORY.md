# JARVIS agent and tool inventory

JARVIS exposes the live tool list at `GET /api/tools` and the selectable agent list at `GET /api/agents`.
The endpoints report capabilities that registered successfully in the active backend environment.

## Tool sources

- **ROHITH-JARVIS:** 7 local tools.
- **Stanford OpenJarvis:** 53 Windows-registered built-in tools; the duplicate `knowledge_search` name uses the local JARVIS implementation.
- **ankitjha67/JARVIS:** 321 source `@tool` declarations at pinned commit `d0a2c2184a089f1170131038047a625f2cb9e5fb`; all 321 register under the Python 3.11 environment. The backend adapter namespaces them as `ankit_<tool_name>` and requires central approval for every call.

The live total is the count returned by `GET /api/tools`; it can be lower than the source declaration total when optional or platform-specific modules do not register. Some cloned tools also require the source repository's Hub, a configured service, or credentials. These requirements are reported in each tool's integration status where registered.

The model receives a task-matched subset of tool schemas. `openjarvis_tool_search` can discover additional registered tools during a task. Calls remain subject to JARVIS's per-task execution budget and approval queue.

## Agent sources

- **Stanford OpenJarvis:** 22 registered selectable agent entries on Windows.
- **Ankit JARVIS:** its orchestrator, background-agent manager, and research pipeline are components, not three registered agent classes. They map to the existing OpenJarvis orchestrator, JARVIS serialized TaskManager, and OpenJarvis deep-research agent. `GET /api/agents` lists these mappings separately from selectable agents.

The Python 3.11 registry import completed and `pip check` found no broken requirements. The app and test suite were not started.
