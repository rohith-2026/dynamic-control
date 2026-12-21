# JARVIS live registry

2026-12-15T15:54:33.678663+00:00

Health **ok** · 2 workers · 28.8 ms loopback health request · 7 knowledge documents

58 agent entries plus Auto · 381 registered tools · 376 eligible under current settings.

Counts reflect the retained local event log. A registration or Hub connection alone does not verify a working provider, permission, credential or device. Specialist profiles share the native ReAct executor. Auto dispatches to other entries.

See [verification and remaining limitations](JARVIS_MULTIMODAL.md) and [machine-readable measurements](JARVIS_LIVE_INVENTORY.json).

## Services

| name | status |
|---|---|
| embedded Hub | connected |
| delegated agent queue | bound |
| memory | initialized |
| scheduler | not started by this bridge |
| file_index | initialized |
| clipboard | not started by this bridge |
| skills | initialized |
| agents | initialized |
| plans | initialized |
| timers | running |
| bg_engine | initialized |
| bg_runner | initialized |
| undo_stack | initialized |
| confirm_gate | initialized |
| verifier | initialized |
| ha | not connected |
| telegram | not connected |
| mcp | not started by this bridge |
| wake | not started by this bridge |
| phone | not started by this bridge |
| backend | ok |
| queue workers | 2 |
| camera | idle |
| active jobs | 0 |
| emergency stop | False |
| local assets / tiny.en | present |
| local assets / base.en | present |
| local assets / small.en | present |
| local assets / kokoro | present |
| local assets / wake | present |
| local assets / perception | present |

## Provider Checks

| requested | model | providers | tools | state | correct | seconds | errors |
|---|---|---|---|---|---|---|---|
| gemini | gemini-3.5-flash-lite | gemini, gemini | calculator | completed | True | 10.81 | — |
| nvidia | nvidia/nemotron-3.5-super-vl-120b-a12b | nvidia, nvidia | calculator | completed | True | 2.08 | — |
| openrouter | openrouter/free | openrouter, openrouter | calculator | completed | True | 2.91 | — |

## Agents

| name | type | status | submissions |
|---|---|---|---|
| auto | Router | Registered | 0 |
| advisors | Framework | Requires external runtime or provider | 0 |
| archon | Framework | Requires external runtime or provider | 0 |
| baseline_cloud | Framework | Requires external runtime or provider | 0 |
| baseline_local | Framework | Requires external runtime or provider | 0 |
| claude_code | Framework | Requires external runtime or provider | 0 |
| conductor | Framework | Requires external runtime or provider | 0 |
| deep_research | Framework | Registered | 0 |
| mini_swe_agent | Framework | Requires external runtime or provider | 0 |
| minions | Framework | Requires external runtime or provider | 0 |
| monitor_operative | Framework | Registered | 0 |
| morning_digest | Framework | Registered | 0 |
| native_openhands | Framework | Registered | 0 |
| native_react | Framework | Registered | 13 |
| opencode | Framework | Requires external runtime or provider | 0 |
| openhands | Framework | Requires external runtime or provider | 0 |
| operative | Framework | Registered | 0 |
| orchestrator | Framework | Registered | 0 |
| react | Framework | Registered | 5 |
| rlm | Framework | Registered | 0 |
| simple | Framework | Registered | 4 |
| skillorchestra | Framework | Requires external runtime or provider | 0 |
| toolorchestra | Framework | Requires external runtime or provider | 0 |
| architect | Specialist | Registered | 0 |
| calendar_assistant | Specialist | Registered | 0 |
| code_author | Specialist | Registered | 0 |
| code_reviewer | Specialist | Registered | 0 |
| data_analyst | Specialist | Registered | 0 |
| database_analyst | Specialist | Registered | 0 |
| debugger | Specialist | Registered | 0 |
| desktop_assistant | Specialist | Registered | 0 |
| document_analyst | Specialist | Registered | 0 |
| editor | Specialist | Registered | 0 |
| file_finder | Specialist | Registered | 0 |
| git_analyst | Specialist | Registered | 0 |
| knowledge_researcher | Specialist | Registered | 0 |
| mail_assistant | Specialist | Registered | 0 |
| math_solver | Specialist | Registered | 1 |
| media_assistant | Specialist | Registered | 0 |
| memory_assistant | Specialist | Registered | 0 |
| model_planner | Specialist | Registered | 1 |
| network_diagnostics | Specialist | Registered | 0 |
| performance_advisor | Specialist | Registered | 0 |
| planner | Specialist | Registered | 0 |
| process_analyst | Specialist | Registered | 0 |
| reminder_assistant | Specialist | Registered | 0 |
| research_synthesizer | Specialist | Registered | 0 |
| scene_observer | Specialist | Registered | 0 |
| screen_assistant | Specialist | Registered | 0 |
| service_monitor | Specialist | Registered | 0 |
| summarizer | Specialist | Registered | 0 |
| system_monitor | Specialist | Registered | 0 |
| test_planner | Specialist | Registered | 0 |
| translator | Specialist | Registered | 0 |
| tutor | Specialist | Registered | 0 |
| weather_assistant | Specialist | Registered | 0 |
| web_reader | Specialist | Registered | 0 |
| window_manager | Specialist | Registered | 0 |
| writer | Specialist | Registered | 0 |

## Models

| id | device | installed | enabled | configured | minimum available gib | provider health | modalities |
|---|---|---|---|---|---|---|---|
| ollama/qwen3.5:4b-q4_K_M | CPU | True | False | — | 5.5 | reachable | — |
| ollama/jarvis-reasoning:latest | CPU | True | False | — | 4.0 | reachable | — |
| ollama/qwen3.5:2b | CPU | True | False | — | 4.0 | reachable | — |
| ollama/jarvis-coder:latest | CPU | True | False | — | 3.0 | reachable | — |
| openvino/qwen2.5-1.5b-int4 | GPU | True | False | — | 3.0 | not probed | — |
| openvino/qwen2-0.5b-fp16 | GPU | True | False | — | 3.0 | not probed | — |
| openvino/qwen2-0.5b-fp16 | CPU | True | False | — | 3.5 | not probed | — |
| ollama/qwen2.5:0.5b | CPU | True | False | — | 1.75 | reachable | — |
| ollama/smollm2:360m | CPU | True | False | — | 1.5 | reachable | — |
| ollama/jarvis-nano:latest | CPU | True | False | — | 1.0 | reachable | — |
| ollama/smollm2:135m | CPU | True | False | — | 1.0 | reachable | — |
| ollama/qwen3:4b | CPU | True | False | — | 3.8 | reachable | — |
| ollama/qwen2.5-coder:1.5b | CPU | True | False | — | 2.4 | reachable | — |
| ollama/jarvis-micro:latest | CPU | True | False | — | 1.9 | reachable | — |
| ollama/nomic-embed-text:latest | CPU | True | True | True | 0.8 | reachable | — |
| gemini/gemini-3.5-flash-lite | cloud | — | True | True | — | calculator probe passed | — |
| nvidia/nvidia/nemotron-3.5-super-vl-120b-a12b | cloud | — | True | True | — | calculator probe passed | text, image |
| openrouter/openrouter/free | cloud | — | True | True | — | calculator probe passed | — |
| nvidia/nvidia/nemotron-3.5-lightning-30b-a3b | cloud | — | True | True | — | probe passed | text |
| nvidia/nvidia/nemotron-3-nano-omni-30b-a3b-reasoning | cloud | — | True | True | — | probe passed | text, image |

## Tools

| name | source | status | binding | completed | failed |
|---|---|---|---|---|---|
| system_resources | ROHITH-JARVIS | Offered within policy | Registry | 3 | 0 |
| model_inventory | ROHITH-JARVIS | Offered within policy | Registry | 2 | 1 |
| knowledge_search | ROHITH-JARVIS | Offered within policy | Registry | 0 | 0 |
| process_inventory | ROHITH-JARVIS | Offered within policy | Registry | 0 | 0 |
| service_inventory | ROHITH-JARVIS | Offered within policy | Registry | 0 | 0 |
| open_url | ROHITH-JARVIS | Requires approval | Registry | 0 | 0 |
| launch_app | ROHITH-JARVIS | Automatic for explicit app requests | Registry | 0 | 0 |
| window_action | ROHITH-JARVIS | Requires approval | Registry | 0 | 0 |
| apply_patch | Stanford OpenJarvis | Requires approval | Registry | 0 | 0 |
| audio_transcribe | Stanford OpenJarvis | Requires approval | Registry | 0 | 0 |
| browser_axtree | Stanford OpenJarvis | Requires approval | Registry | 0 | 0 |
| browser_click | Stanford OpenJarvis | Requires approval | Registry | 0 | 0 |
| browser_extract | Stanford OpenJarvis | Requires approval | Registry | 0 | 0 |
| browser_navigate | Stanford OpenJarvis | Requires approval | Registry | 0 | 0 |
| browser_screenshot | Stanford OpenJarvis | Requires approval | Registry | 0 | 0 |
| browser_type | Stanford OpenJarvis | Requires approval | Registry | 0 | 0 |
| calculator | Stanford OpenJarvis | Offered within policy | Registry | 1 | 0 |
| calendar_search | Stanford OpenJarvis | Requires approval | Registry | 0 | 0 |
| calendar_upcoming | Stanford OpenJarvis | Requires approval | Registry | 0 | 0 |
| channel_list | Stanford OpenJarvis | Requires approval | Registry | 0 | 0 |
| channel_send | Stanford OpenJarvis | Requires approval | Registry | 0 | 0 |
| channel_status | Stanford OpenJarvis | Requires approval | Registry | 0 | 0 |
| check_permission | Stanford OpenJarvis | Reserved | Registry | 0 | 0 |
| code_interpreter | Stanford OpenJarvis | Requires approval | Registry | 0 | 0 |
| code_interpreter_docker | Stanford OpenJarvis | Requires approval | Registry | 0 | 0 |
| db_query | Stanford OpenJarvis | Requires approval | Registry | 0 | 0 |
| digest_collect | Stanford OpenJarvis | Requires approval | Registry | 0 | 0 |
| docker_shell_exec | Stanford OpenJarvis | Requires approval | Registry | 0 | 0 |
| execute_pending_actions | Stanford OpenJarvis | Reserved | Registry | 0 | 0 |
| file_read | Stanford OpenJarvis | Requires approval | Registry | 0 | 0 |
| file_write | Stanford OpenJarvis | Requires approval | Registry | 0 | 0 |
| get_pending_actions | Stanford OpenJarvis | Reserved | Registry | 0 | 0 |
| git_commit | Stanford OpenJarvis | Requires approval | Registry | 0 | 0 |
| git_diff | Stanford OpenJarvis | Offered within policy | Registry | 0 | 0 |
| git_log | Stanford OpenJarvis | Offered within policy | Registry | 0 | 0 |
| git_status | Stanford OpenJarvis | Offered within policy | Registry | 0 | 0 |
| http_request | Stanford OpenJarvis | Requires approval | Registry | 0 | 0 |
| image_generate | Stanford OpenJarvis | Requires approval | Registry | 0 | 0 |
| kg_add_entity | Stanford OpenJarvis | Requires approval | Registry | 0 | 0 |
| kg_add_relation | Stanford OpenJarvis | Requires approval | Registry | 0 | 0 |
| kg_neighbors | Stanford OpenJarvis | Offered within policy | Registry | 0 | 0 |
| kg_query | Stanford OpenJarvis | Offered within policy | Registry | 0 | 0 |
| knowledge_sql | Stanford OpenJarvis | Offered within policy | Registry | 0 | 0 |
| llm | Stanford OpenJarvis | Offered within policy | Registry | 0 | 0 |
| memory_index | Stanford OpenJarvis | Requires approval | Registry | 0 | 0 |
| memory_manage | Stanford OpenJarvis | Requires approval | Registry | 0 | 0 |
| memory_retrieve | Stanford OpenJarvis | Offered within policy | Registry | 0 | 0 |
| memory_search | Stanford OpenJarvis | Offered within policy | Registry | 0 | 0 |
| memory_store | Stanford OpenJarvis | Requires approval | Registry | 0 | 0 |
| pdf_extract | Stanford OpenJarvis | Requires approval | Registry | 0 | 0 |
| queue_action | Stanford OpenJarvis | Reserved | Registry | 0 | 0 |
| record_decision | Stanford OpenJarvis | Reserved | Registry | 0 | 0 |
| repl | Stanford OpenJarvis | Requires approval | Registry | 0 | 0 |
| retrieval | Stanford OpenJarvis | Offered within policy | Registry | 0 | 0 |
| scan_chunks | Stanford OpenJarvis | Requires approval | Registry | 0 | 0 |
| shell_exec | Stanford OpenJarvis | Requires approval | Registry | 0 | 0 |
| text_to_speech | Stanford OpenJarvis | Requires approval | Registry | 0 | 0 |
| think | Stanford OpenJarvis | Offered within policy | Registry | 0 | 0 |
| user_profile_manage | Stanford OpenJarvis | Requires approval | Registry | 0 | 0 |
| web_search | Stanford OpenJarvis | Requires approval | Registry | 0 | 0 |
| ankit_action_detail | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_action_history | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_action_summary | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_agent_cancel | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_agent_create | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_agent_handoff | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_agent_list | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_agent_status | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_air_quality | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_ambient_focus_history | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_ambient_scan | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_ambient_watch | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_apps_open | ankitjha67/JARVIS | Automatic for explicit app requests | automatic for directly requested installed applications | 1 | 1 |
| ankit_apps_search | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_avatar_colorway | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_avatar_form | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_avatar_mood | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_avatar_particles | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_avatar_pose | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_avatar_state | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_bg_task_cancel | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_bg_task_create | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_bg_task_list | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_bg_task_status | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_bluetooth_toggle | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_briefing_generate | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_briefing_history | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_briefing_quick | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_brightness_get | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_brightness_set | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_browser_click | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_browser_navigate | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_browser_open | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_browser_press | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_browser_read | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_browser_snapshot | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_browser_tabs | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_browser_type | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_buffer_analytics | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_buffer_post | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_buffer_profiles | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_buffer_queue | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_calendar_events | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_calendar_feeds | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_call_start | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_case_get | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_case_list | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_case_save | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_chrome_click | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_chrome_get_content | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_chrome_list_tabs | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_chrome_navigate | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_chrome_run_js | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_chrome_screenshot | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_chrome_type | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_clip_capture | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_clip_delete | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_clip_list | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_clip_tag | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_clipboard_capture | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_clipboard_get | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_clipboard_history | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_clipboard_paste | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_clipboard_pin | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_clipboard_pinned | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_clipboard_read | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_clipboard_search | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_clipboard_write | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_codereview_blame | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_codereview_diff | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_codereview_log | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_codereview_stats | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_community_install | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_community_skills | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_content_search | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_conversation_list | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_conversation_search | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_credential_check_password | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_credential_check_reuse | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_credential_generate | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_daily_note | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_dashboard_push | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_dashboard_read | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_dashboard_snapshot | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_dashboard_widget_add | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_dashboard_widget_remove | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_deep_research | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_desk_show | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_digest_now | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_digest_preview | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_document_intake | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_dry_run | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_email_list | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_email_read | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_email_send | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_error_explain | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_file_convert | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_file_extract | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_file_find | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_file_index_folder | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_file_name_search | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_file_search | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_files_delete | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_files_list | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_files_mkdir | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_files_move | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_files_open | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_files_read | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_files_search | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_files_write | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_fitness_check | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_fitness_log | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_fitness_reminder | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_fitness_summary | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_flight_open | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_flight_search | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_focus_end | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_focus_start | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_focus_stats | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_focus_status | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_git_diff | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_git_log | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_git_status | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_gods_eye_setup | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_gods_eye_start | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_gods_eye_status | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_gods_eye_stop | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_ha_control | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_ha_list | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_ha_scene | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_ha_temperature | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_health_import | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_health_log | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_health_sources | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_health_summary | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_health_sync | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_health_trend | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_image_generate | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_image_list | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_inbox_counts | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_inbox_ingest | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_inbox_list | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_inbox_mark | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_inbox_read | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_inbox_sync | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_incident_capture | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_incident_network | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_incident_process_detail | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_incident_service_status | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_invoice_create | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_invoice_get | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_invoice_list | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_invoice_update_status | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_kb_add | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_kb_delete | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_kb_graph | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_kb_list | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_kb_read | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_kb_search | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_map_providers | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_mcp_catalogue | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_mcp_install | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_mcp_uninstall | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_media_control | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_memory_forget | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_memory_recall | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_memory_remember | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_memory_review | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_mirofish_build_graph | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_mirofish_chat | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_mirofish_report | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_mirofish_simulate | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_mirofish_status | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_model_current | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_model_list | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_model_refresh | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_model_stats | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_model_switch | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_music_lyrics | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_music_play | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_music_search | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_news_sources | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_night_light_toggle | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_note_add | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_note_daily_append | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_note_delete | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_note_list | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_note_search | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_note_today | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_open_settings | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_persona_append | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_persona_get | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_persona_set | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_plan_action | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_plan_create | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_power_action | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_power_lock | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_preset_apply | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_preset_list | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_privacy_dns_lookup | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_privacy_listening_ports | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_privacy_net_audit | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_privacy_startup_audit | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_process_kill | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_process_list | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_project_analyze | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_project_create | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_project_launch | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_quick_bluetooth_toggle | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_quick_brightness_set | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_quick_volume_set | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_quick_wifi_toggle | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_rc_grant | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_rc_offerings | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_rc_overview | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_rc_subscriber | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_regulatory_compare | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_reminder_cancel | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_reminder_list | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_reminder_set | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_research_status | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_routine_create | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_routine_delete | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_routine_list | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_runbook_create | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_runbook_delete | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_runbook_get | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_runbook_list | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_runbook_run | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_schedule_cancel | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_schedule_create | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_schedule_list | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_scratchpad_add | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_scratchpad_clear | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_scratchpad_delete | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_scratchpad_list | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_scratchpad_search | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_screen_capture | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_screen_ocr | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_screen_search | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_security_kill | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_security_lock | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_security_network | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_security_processes | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_sentinel_check | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_sentinel_create | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_sentinel_list | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_sentinel_remove | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_settings_open | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_shell_run | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_situation_alert | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_situation_alert_list | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_situation_briefing | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_situation_feed_add | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_situation_feed_list | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_situation_feed_presets | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_situation_feed_remove | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_situation_ingest | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_situation_refresh | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_skill_create | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_skill_install_github | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_skill_list | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_stopwatch | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_system_status | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_telegram_send | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_telegram_status | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_timer_cancel | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_timer_list | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_timer_set | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_todo_add | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_todo_delete | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_todo_done | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_todo_list | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_todo_update | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_tool_inspect | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_tool_search | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_traffic_commute | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_traffic_now | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_uat_trace | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_ui_click | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_ui_hotkey | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_ui_snapshot | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_ui_type | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_undo_last | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_undo_list | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_verify_last_action | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_voice_call | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_voice_call_config | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_voice_call_status | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_voice_memo_delete | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_voice_memo_get | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_voice_memo_list | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_voice_memo_save | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_voice_memo_search | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_voice_memo_start | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_voice_memo_stop | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_volume_set | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_weather_get | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_weather_providers | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_web_clip | ankitjha67/JARVIS | Requires approval | approval-gated; embedded Hub connected, service settings may be required | 0 | 0 |
| ankit_web_open | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_whatsapp_autoreply_rule | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_whatsapp_autoreply_set | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_whatsapp_autoreply_status | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_whatsapp_send | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_whatsapp_send_document | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_whatsapp_status | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_wifi_toggle | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_window_close | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_window_focus | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_window_set_state | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_windows_list | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_workflow_delete | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_workflow_list | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_workflow_record_start | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_workflow_record_step | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_workflow_record_stop | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_workflow_replay | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_youtube_play | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_youtube_search | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |
| ankit_youtube_transcript | ankitjha67/JARVIS | Requires approval | approval-gated; tool-specific runtime dependency or credential may be required | 0 | 0 |

## Source checkouts

- [microsoft/UFO](https://github.com/microsoft/UFO/tree/eae3c0a8d168c47cb10df0652e293e092eda1078) at eae3c0a8d1
- [microsoft/OmniParser](https://github.com/microsoft/OmniParser/tree/a25511420c0785b4d1b92c0809aabf29cbb01285) at a25511420c
- [CursorTouch/Windows-MCP](https://github.com/CursorTouch/Windows-MCP/tree/b4733e65edf49b401cb3dd507e6a8ef1daa4284d) at b4733e65ed
- [OpenInterpreter/open-interpreter](https://github.com/OpenInterpreter/open-interpreter/tree/60fe0c1209337e5b38000907ee2ea8139923c303) at 60fe0c1209
- [opencv/opencv](https://github.com/opencv/opencv/tree/c1293930347ca1abca2bc01178c42af985c26cde) at c129393034
- [google-ai-edge/mediapipe](https://github.com/google-ai-edge/mediapipe/tree/e3fae29da731b9134c86ed275961869feb334d1b) at e3fae29da7
- [ultralytics/ultralytics](https://github.com/ultralytics/ultralytics/tree/779cda0e7b10d4994134636928216899b059d084) at 779cda0e7b
- [ra1nty/DXcam](https://github.com/ra1nty/DXcam/tree/1e595ff55e57263c4b5d0414828f74104afa86f4) at 1e595ff55e
- [asweigart/pyautogui](https://github.com/asweigart/pyautogui/tree/b4255d0be42c377154c7d92337d7f8515fc63234) at b4255d0be4
- [giampaolo/psutil](https://github.com/giampaolo/psutil/tree/6cd3813ef66d6f71b7cad24f8d2a731b5a2ee50c) at 6cd3813ef6
- [SYSTRAN/faster-whisper](https://github.com/SYSTRAN/faster-whisper/tree/6cb639e70786aea42b9233006ae60eaf07190bdb) at 6cb639e707
- [hexgrad/kokoro](https://github.com/hexgrad/kokoro/tree/dfb907a02bba8152ca444717ca5d78747ccb4bec) at dfb907a02b
- [dscripka/openWakeWord](https://github.com/dscripka/openWakeWord/tree/368c03716d1e92591906a84949bc477f3a834455) at 368c03716d
- [mem0ai/mem0](https://github.com/mem0ai/mem0/tree/50d6f4435b39a94fcc410fc25b45e237849d3bc5) at 50d6f4435b
