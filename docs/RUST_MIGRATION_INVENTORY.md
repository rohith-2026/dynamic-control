# Rust + Python Migration Inventory

Generated 2026-12-18 from the authenticated local `/api/tools` and `/api/agents` registries.

This is a snapshot of the running application. It preserves all registered tool and agent identifiers; it does not imply that third-party tools have been rewritten.

## Summary

- Tools: 381 registered; 376 currently available; 5 unavailable or internal.
- ROHITH-JARVIS: 8 tools.
- Stanford OpenJarvis: 52 tools.
- ankitjha67/JARVIS: 321 tools.
- Agent profiles: 59 selectable; 11 direct-provider entries.
- Ankit orchestration/background/research components map to existing runtimes and are not extra selectable agent classes.

## Migration status

| Component | Current runtime | Target / migration status |
|---|---|---|
| Active-window identity (HWND, PID, process path, title, hung state) | Python Win32 adapter, with Rust stdio RPC primary | Rust native Win32 implemented; Python fallback retained. |
| Window focus, minimize, restore, close | Python desktop tool registry | Rust native Win32 actions with HWND/PID revalidation and outcome verification; existing Python selection and approval path retained. |
| Screen capture | Rust Freefall Windows helper, streamed to authenticated Python API | Rust capture; 900 ms sampling compares JPEGs and emits heartbeat records when unchanged, so unchanged images are not forwarded or analyzed. Capture itself is still polled, not event-driven. Multi-display enumeration is present. |
| UI Automation tree and control recognition | Python desktop adapter, with Rust Freefall UIA now primary | Native, target-process-bound UIA reads with password-subtree filtering and bounded controls; Python fallback retained. OCR is still Python. |
| Application launch, pointer and keyboard interaction, files, process/service control | Python tool adapters | Not migrated; preserve existing approvals, API names and stored data while moving bounded execution to Rust. |
| Planning, memory, vision reasoning, speech, model routing and agents | Python | Remain Python intelligence responsibilities. |
| Tauri frontend shell | Rust Tauri + existing React holographic frontend | Integrated; application build/package status is reported by the current build checks. |

The Rust helper is a child process owned by the authenticated Python backend. IPC uses bounded newline-delimited JSON over inherited stdin/stdout; it opens no listener. Windows actions are restricted to an explicit operation allowlist and revalidate process ownership before acting.

## Verification and remaining work

The release Tauri executable was built and launched from the project root; its window responded and the authenticated backend health check passed. The NSIS installer was generated (2.08 MiB) but not installed. The shell locates the project Python environment and local data; the installer does not bundle the Python environment, local models or project data, so it is not a standalone deployment.

System telemetry, process/service inventory, application launch, pointer and keyboard input, file operations, scheduling, OCR and the 373 OpenJarvis/Ankit tool adapters still execute in Python. Provider routing, voice, memory and planning remain Python. The Rust helper uses bounded synchronous stdio child-process calls; the application backend is not yet a Tokio service. Screen frames are sampled every 900 ms to detect changes; event-driven capture is not implemented. Full laptop resource-target measurements, multi-monitor capture and physical microphone tests remain unverified.

## Freefall Windows audit

The checked-in Freefall revision is MIT licensed. Its Python manifest marks PyObjC frameworks with `sys_platform == "darwin"`; those dependencies are not selected by Windows installs. The Swift/macOS application and permission APIs are macOS-specific and are not used by this project. Upstream describes its Windows client as preview, so JARVIS uses the reviewed Windows Rust client libraries for screen capture and UI Automation under JARVIS’s existing authenticated API, task approvals and stop boundary. The Windows Rust client also includes multi-monitor, process identity and low-level input hooks; JARVIS currently uses its capture and UIA backends plus separately verified window actions. Windows OCR remains the existing local Windows OCR implementation.

## Registered tools

| Tool | Source | Category | Available | Current runtime | Target / status |
|---|---|---|---:|---|---|
| `ankit_action_detail` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_action_history` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_action_summary` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_agent_cancel` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_agent_create` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_agent_handoff` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_agent_list` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_agent_status` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_air_quality` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_ambient_focus_history` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_ambient_scan` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_ambient_watch` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_apps_open` | ankitjha67/JARVIS | app_launch | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_apps_search` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_avatar_colorway` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_avatar_form` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_avatar_mood` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_avatar_particles` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_avatar_pose` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_avatar_state` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_bg_task_cancel` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_bg_task_create` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_bg_task_list` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_bg_task_status` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_bluetooth_toggle` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_briefing_generate` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_briefing_history` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_briefing_quick` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_brightness_get` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_brightness_set` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_browser_click` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_browser_navigate` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_browser_open` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_browser_press` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_browser_read` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_browser_snapshot` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_browser_tabs` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_browser_type` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_buffer_analytics` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_buffer_post` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_buffer_profiles` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_buffer_queue` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_calendar_events` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_calendar_feeds` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_call_start` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_case_get` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_case_list` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_case_save` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_chrome_click` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_chrome_get_content` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_chrome_list_tabs` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_chrome_navigate` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_chrome_run_js` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_chrome_screenshot` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_chrome_type` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_clip_capture` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_clip_delete` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_clip_list` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_clip_tag` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_clipboard_capture` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_clipboard_get` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_clipboard_history` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_clipboard_paste` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_clipboard_pin` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_clipboard_pinned` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_clipboard_read` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_clipboard_search` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_clipboard_write` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_codereview_blame` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_codereview_diff` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_codereview_log` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_codereview_stats` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_community_install` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_community_skills` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_content_search` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_conversation_list` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_conversation_search` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_credential_check_password` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_credential_check_reuse` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_credential_generate` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_daily_note` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_dashboard_push` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_dashboard_read` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_dashboard_snapshot` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_dashboard_widget_add` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_dashboard_widget_remove` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_deep_research` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_desk_show` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_digest_now` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_digest_preview` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_document_intake` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_dry_run` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_email_list` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_email_read` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_email_send` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_error_explain` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_file_convert` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_file_extract` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_file_find` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_file_index_folder` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_file_name_search` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_file_search` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_files_delete` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_files_list` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_files_mkdir` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_files_move` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_files_open` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_files_read` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_files_search` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_files_write` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_fitness_check` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_fitness_log` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_fitness_reminder` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_fitness_summary` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_flight_open` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_flight_search` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_focus_end` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_focus_start` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_focus_stats` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_focus_status` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_git_diff` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_git_log` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_git_status` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_gods_eye_setup` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_gods_eye_start` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_gods_eye_status` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_gods_eye_stop` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_ha_control` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_ha_list` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_ha_scene` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_ha_temperature` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_health_import` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_health_log` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_health_sources` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_health_summary` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_health_sync` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_health_trend` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_image_generate` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_image_list` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_inbox_counts` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_inbox_ingest` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_inbox_list` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_inbox_mark` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_inbox_read` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_inbox_sync` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_incident_capture` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_incident_network` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_incident_process_detail` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_incident_service_status` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_invoice_create` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_invoice_get` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_invoice_list` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_invoice_update_status` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_kb_add` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_kb_delete` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_kb_graph` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_kb_list` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_kb_read` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_kb_search` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_map_providers` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_mcp_catalogue` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_mcp_install` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_mcp_uninstall` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_media_control` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_memory_forget` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_memory_recall` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_memory_remember` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_memory_review` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_mirofish_build_graph` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_mirofish_chat` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_mirofish_report` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_mirofish_simulate` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_mirofish_status` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_model_current` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_model_list` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_model_refresh` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_model_stats` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_model_switch` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_music_lyrics` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_music_play` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_music_search` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_news_sources` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_night_light_toggle` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_note_add` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_note_daily_append` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_note_delete` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_note_list` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_note_search` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_note_today` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_open_settings` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_persona_append` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_persona_get` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_persona_set` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_plan_action` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_plan_create` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_power_action` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_power_lock` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_preset_apply` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_preset_list` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_privacy_dns_lookup` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_privacy_listening_ports` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_privacy_net_audit` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_privacy_startup_audit` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_process_kill` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_process_list` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_project_analyze` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_project_create` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_project_launch` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_quick_bluetooth_toggle` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_quick_brightness_set` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_quick_volume_set` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_quick_wifi_toggle` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_rc_grant` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_rc_offerings` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_rc_overview` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_rc_subscriber` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_regulatory_compare` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_reminder_cancel` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_reminder_list` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_reminder_set` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_research_status` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_routine_create` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_routine_delete` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_routine_list` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_runbook_create` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_runbook_delete` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_runbook_get` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_runbook_list` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_runbook_run` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_schedule_cancel` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_schedule_create` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_schedule_list` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_scratchpad_add` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_scratchpad_clear` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_scratchpad_delete` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_scratchpad_list` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_scratchpad_search` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_screen_capture` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_screen_ocr` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_screen_search` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_security_kill` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_security_lock` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_security_network` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_security_processes` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_sentinel_check` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_sentinel_create` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_sentinel_list` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_sentinel_remove` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_settings_open` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_shell_run` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_situation_alert` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_situation_alert_list` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_situation_briefing` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_situation_feed_add` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_situation_feed_list` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_situation_feed_presets` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_situation_feed_remove` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_situation_ingest` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_situation_refresh` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_skill_create` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_skill_install_github` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_skill_list` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_stopwatch` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_system_status` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_telegram_send` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_telegram_status` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_timer_cancel` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_timer_list` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_timer_set` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_todo_add` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_todo_delete` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_todo_done` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_todo_list` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_todo_update` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_tool_inspect` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_tool_search` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_traffic_commute` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_traffic_now` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_uat_trace` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_ui_click` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_ui_hotkey` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_ui_snapshot` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_ui_type` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_undo_last` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_undo_list` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_verify_last_action` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_voice_call` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_voice_call_config` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_voice_call_status` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_voice_memo_delete` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_voice_memo_get` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_voice_memo_list` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_voice_memo_save` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_voice_memo_search` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_voice_memo_start` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_voice_memo_stop` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_volume_set` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_weather_get` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_weather_providers` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_web_clip` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_web_open` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_whatsapp_autoreply_rule` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_whatsapp_autoreply_set` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_whatsapp_autoreply_status` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_whatsapp_send` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_whatsapp_send_document` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_whatsapp_status` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_wifi_toggle` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_window_close` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_window_focus` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_window_set_state` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_windows_list` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_workflow_delete` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_workflow_list` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_workflow_record_start` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_workflow_record_step` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_workflow_record_stop` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_workflow_replay` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_youtube_play` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_youtube_search` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `ankit_youtube_transcript` | ankitjha67/JARVIS | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `knowledge_search` | ROHITH-JARVIS | read_only | yes | Python | Python AI/data capability; retained |
| `launch_app` | ROHITH-JARVIS | app_launch | yes | Python | Rust migration target pending; Python currently active |
| `model_inventory` | ROHITH-JARVIS | read_only | yes | Python | Python AI/data capability; retained |
| `open_url` | ROHITH-JARVIS | external_action | yes | Python | Rust migration target pending; Python currently active |
| `process_inventory` | ROHITH-JARVIS | read_only | yes | Python | Rust migration target pending; Python currently active |
| `service_inventory` | ROHITH-JARVIS | read_only | yes | Python | Rust migration target pending; Python currently active |
| `system_resources` | ROHITH-JARVIS | read_only | yes | Python | Rust migration target pending; Python currently active |
| `window_action` | ROHITH-JARVIS | external_action | yes | Python registry / Rust native window and UIA path | Rust path active; Python compatibility boundary retained |
| `apply_patch` | Stanford OpenJarvis | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `audio_transcribe` | Stanford OpenJarvis | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `browser_axtree` | Stanford OpenJarvis | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `browser_click` | Stanford OpenJarvis | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `browser_extract` | Stanford OpenJarvis | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `browser_navigate` | Stanford OpenJarvis | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `browser_screenshot` | Stanford OpenJarvis | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `browser_type` | Stanford OpenJarvis | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `calculator` | Stanford OpenJarvis | math | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `calendar_search` | Stanford OpenJarvis | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `calendar_upcoming` | Stanford OpenJarvis | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `channel_list` | Stanford OpenJarvis | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `channel_send` | Stanford OpenJarvis | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `channel_status` | Stanford OpenJarvis | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `check_permission` | Stanford OpenJarvis | internal | no | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `code_interpreter` | Stanford OpenJarvis | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `code_interpreter_docker` | Stanford OpenJarvis | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `db_query` | Stanford OpenJarvis | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `digest_collect` | Stanford OpenJarvis | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `docker_shell_exec` | Stanford OpenJarvis | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `execute_pending_actions` | Stanford OpenJarvis | internal | no | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `file_read` | Stanford OpenJarvis | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `file_write` | Stanford OpenJarvis | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `get_pending_actions` | Stanford OpenJarvis | internal | no | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `git_commit` | Stanford OpenJarvis | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `git_diff` | Stanford OpenJarvis | vcs | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `git_log` | Stanford OpenJarvis | vcs | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `git_status` | Stanford OpenJarvis | vcs | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `http_request` | Stanford OpenJarvis | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `image_generate` | Stanford OpenJarvis | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `kg_add_entity` | Stanford OpenJarvis | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `kg_add_relation` | Stanford OpenJarvis | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `kg_neighbors` | Stanford OpenJarvis | knowledge_graph | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `kg_query` | Stanford OpenJarvis | knowledge_graph | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `knowledge_sql` | Stanford OpenJarvis | knowledge | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `llm` | Stanford OpenJarvis | inference | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `memory_index` | Stanford OpenJarvis | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `memory_manage` | Stanford OpenJarvis | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `memory_retrieve` | Stanford OpenJarvis | storage | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `memory_search` | Stanford OpenJarvis | storage | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `memory_store` | Stanford OpenJarvis | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `pdf_extract` | Stanford OpenJarvis | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `queue_action` | Stanford OpenJarvis | internal | no | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `record_decision` | Stanford OpenJarvis | internal | no | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `repl` | Stanford OpenJarvis | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `retrieval` | Stanford OpenJarvis | memory | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `scan_chunks` | Stanford OpenJarvis | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `shell_exec` | Stanford OpenJarvis | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `text_to_speech` | Stanford OpenJarvis | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `think` | Stanford OpenJarvis | reasoning | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `user_profile_manage` | Stanford OpenJarvis | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |
| `web_search` | Stanford OpenJarvis | approval_required | yes | Python adapter | Python adapter retained; migrate only after API and approval parity |

## Selectable agents

| Agent | Source / runtime |
|---|---|
| `advisors` | Stanford OpenJarvis |
| `architect` | JARVIS specialist profiles |
| `archon` | Stanford OpenJarvis |
| `auto` | Python profile |
| `baseline_cloud` | Stanford OpenJarvis |
| `baseline_local` | Stanford OpenJarvis |
| `calendar_assistant` | JARVIS specialist profiles |
| `claude_code` | Stanford OpenJarvis |
| `code_author` | JARVIS specialist profiles |
| `code_reviewer` | JARVIS specialist profiles |
| `conductor` | Stanford OpenJarvis |
| `data_analyst` | JARVIS specialist profiles |
| `database_analyst` | JARVIS specialist profiles |
| `debugger` | JARVIS specialist profiles |
| `deep_research` | Ankit JARVIS components |
| `desktop_assistant` | JARVIS specialist profiles |
| `document_analyst` | JARVIS specialist profiles |
| `editor` | JARVIS specialist profiles |
| `file_finder` | JARVIS specialist profiles |
| `git_analyst` | JARVIS specialist profiles |
| `knowledge_researcher` | JARVIS specialist profiles |
| `mail_assistant` | JARVIS specialist profiles |
| `math_solver` | JARVIS specialist profiles |
| `media_assistant` | JARVIS specialist profiles |
| `memory_assistant` | JARVIS specialist profiles |
| `mini_swe_agent` | Stanford OpenJarvis |
| `minions` | Stanford OpenJarvis |
| `model_planner` | JARVIS specialist profiles |
| `monitor_operative` | Stanford OpenJarvis |
| `morning_digest` | Stanford OpenJarvis |
| `native_openhands` | Stanford OpenJarvis |
| `native_react` | Ankit JARVIS components |
| `network_diagnostics` | JARVIS specialist profiles |
| `opencode` | Stanford OpenJarvis |
| `openhands` | Stanford OpenJarvis |
| `operative` | Stanford OpenJarvis |
| `orchestrator` | Ankit JARVIS components |
| `performance_advisor` | JARVIS specialist profiles |
| `planner` | JARVIS specialist profiles |
| `process_analyst` | JARVIS specialist profiles |
| `react` | Stanford OpenJarvis |
| `reminder_assistant` | JARVIS specialist profiles |
| `research_synthesizer` | JARVIS specialist profiles |
| `rlm` | Stanford OpenJarvis |
| `scene_observer` | JARVIS specialist profiles |
| `screen_assistant` | JARVIS specialist profiles |
| `service_monitor` | JARVIS specialist profiles |
| `simple` | Stanford OpenJarvis |
| `skillorchestra` | Stanford OpenJarvis |
| `summarizer` | JARVIS specialist profiles |
| `system_monitor` | JARVIS specialist profiles |
| `test_planner` | JARVIS specialist profiles |
| `toolorchestra` | Stanford OpenJarvis |
| `translator` | JARVIS specialist profiles |
| `tutor` | JARVIS specialist profiles |
| `weather_assistant` | JARVIS specialist profiles |
| `web_reader` | JARVIS specialist profiles |
| `window_manager` | JARVIS specialist profiles |
| `writer` | JARVIS specialist profiles |

## Maintenance

Regenerate while the local backend is running with:

```powershell
.venv\Scripts\python.exe scripts\build_migration_inventory.py
```
