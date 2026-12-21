"""Generate the component migration inventory from JARVIS's authenticated registry."""
from collections import Counter
from datetime import date
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bridge.control import request


RUST_TOOLS = {'system_resources', 'process_inventory', 'service_inventory', 'open_url', 'launch_app', 'window_action'}
PYTHON_TOOLS = {'model_inventory', 'knowledge_search'}


def main():
    tools = request('tools')
    agents = request('agents')
    source_counts = Counter(row['source'] for row in tools)
    available = sum(bool(row.get('available')) for row in tools)
    lines = [
        '# Rust + Python Migration Inventory',
        '',
        f"Generated {date.today().isoformat()} from the authenticated local `/api/tools` and `/api/agents` registries.",
        '',
        'This is a snapshot of the running application. It preserves all registered tool and agent identifiers; it does not imply that third-party tools have been rewritten.',
        '',
        '## Summary',
        '',
        f"- Tools: {len(tools)} registered; {available} currently available; {len(tools) - available} unavailable or internal.",
    ]
    for source, count in sorted(source_counts.items()):
        lines.append(f'- {source}: {count} tools.')
    lines.extend([
        f"- Agent profiles: {len(agents.get('agents', []))} selectable; {len(agents.get('direct_provider_agents', []))} direct-provider entries.",
        '- Ankit orchestration/background/research components map to existing runtimes and are not extra selectable agent classes.',
        '',
        '## Migration status',
        '',
        '| Component | Current runtime | Target / migration status |',
        '|---|---|---|',
        '| Active-window identity (HWND, PID, process path, title, hung state) | Python Win32 adapter, with Rust stdio RPC primary | Rust native Win32 implemented; Python fallback retained. |',
        '| Window focus, minimize, restore, close | Python desktop tool registry | Rust native Win32 actions with HWND/PID revalidation and outcome verification; existing Python selection and approval path retained. |',
        '| Screen capture | Rust Freefall Windows helper, streamed to authenticated Python API | Rust capture; 900 ms sampling compares JPEGs and emits heartbeat records when unchanged, so unchanged images are not forwarded or analyzed. Capture itself is still polled, not event-driven. Multi-display enumeration is present. |',
        '| UI Automation tree and control recognition | Python desktop adapter, with Rust Freefall UIA now primary | Native, target-process-bound UIA reads with password-subtree filtering and bounded controls; Python fallback retained. OCR is still Python. |',
        '| Application launch, pointer and keyboard interaction, files, process/service control | Python tool adapters | Not migrated; preserve existing approvals, API names and stored data while moving bounded execution to Rust. |',
        '| Planning, memory, vision reasoning, speech, model routing and agents | Python | Remain Python intelligence responsibilities. |',
        '| Tauri frontend shell | Rust Tauri + existing React holographic frontend | Integrated; application build/package status is reported by the current build checks. |',
        '',
        'The Rust helper is a child process owned by the authenticated Python backend. IPC uses bounded newline-delimited JSON over inherited stdin/stdout; it opens no listener. Windows actions are restricted to an explicit operation allowlist and revalidate process ownership before acting.',
        '',
        '## Verification and remaining work',
        '',
        'The release Tauri executable was built and launched from the project root; its window responded and the authenticated backend health check passed. The NSIS installer was generated (2.08 MiB) but not installed. The shell locates the project Python environment and local data; the installer does not bundle the Python environment, local models or project data, so it is not a standalone deployment.',
        '',
        'System telemetry, process/service inventory, application launch, pointer and keyboard input, file operations, scheduling, OCR and the 373 OpenJarvis/Ankit tool adapters still execute in Python. Provider routing, voice, memory and planning remain Python. The Rust helper uses bounded synchronous stdio child-process calls; the application backend is not yet a Tokio service. Screen frames are sampled every 900 ms to detect changes; event-driven capture is not implemented. Full laptop resource-target measurements, multi-monitor capture and physical microphone tests remain unverified.',
        '',
        '## Freefall Windows audit',
        '',
        'The checked-in Freefall revision is MIT licensed. Its Python manifest marks PyObjC frameworks with `sys_platform == "darwin"`; those dependencies are not selected by Windows installs. The Swift/macOS application and permission APIs are macOS-specific and are not used by this project. Upstream describes its Windows client as preview, so JARVIS uses the reviewed Windows Rust client libraries for screen capture and UI Automation under JARVIS’s existing authenticated API, task approvals and stop boundary. The Windows Rust client also includes multi-monitor, process identity and low-level input hooks; JARVIS currently uses its capture and UIA backends plus separately verified window actions. Windows OCR remains the existing local Windows OCR implementation.',
        '',
        '## Registered tools',
        '',
        '| Tool | Source | Category | Available | Current runtime | Target / status |',
        '|---|---|---|---:|---|---|',
    ])
    for row in sorted(tools, key=lambda value: (value['source'].casefold(), value['name'].casefold())):
        name = row['name']
        source = row['source']
        available_text = 'yes' if row.get('available') else 'no'
        if source == 'ROHITH-JARVIS' and name in RUST_TOOLS:
            current = 'Python registry / Rust native window and UIA path' if name == 'window_action' else 'Python'
            target = ('Rust path active; Python compatibility boundary retained' if name == 'window_action'
                      else 'Rust migration target pending; Python currently active')
        elif source == 'ROHITH-JARVIS' and name in PYTHON_TOOLS:
            current = 'Python'
            target = 'Python AI/data capability; retained'
        else:
            current = 'Python adapter'
            target = 'Python adapter retained; migrate only after API and approval parity'
        category = str(row.get('category', '')).replace('|', '\\|')
        lines.append(f'| `{name}` | {source} | {category} | {available_text} | {current} | {target} |')
    lines.extend([
        '',
        '## Selectable agents',
        '',
        '| Agent | Source / runtime |',
        '|---|---|',
    ])
    source_lookup = {}
    for source, names in agents.get('agent_sources', {}).items():
        for item in names:
            name = item if isinstance(item, str) else item.get('agent', '')
            source_lookup[name] = source
    for name in sorted(agents.get('agents', []), key=str.casefold):
        lines.append(f"| `{name}` | {source_lookup.get(name, 'Python profile')} |")
    lines.extend(['', '## Maintenance', '', 'Regenerate while the local backend is running with:', '', '```powershell', '.venv\\Scripts\\python.exe scripts\\build_migration_inventory.py', '```', ''])
    target_path = Path(__file__).resolve().parents[1] / 'docs' / 'RUST_MIGRATION_INVENTORY.md'
    target_path.write_text('\n'.join(lines), encoding='utf-8')
    print(f'Wrote {target_path} ({len(tools)} tools, {len(agents.get("agents", []))} agents)')


if __name__ == '__main__':
    main()
