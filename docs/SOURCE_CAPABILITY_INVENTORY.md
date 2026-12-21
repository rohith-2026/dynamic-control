# JARVIS tools, agents, and services inventory

Generated from source declarations and the Python 3.11 tool registry. The backend app and tests were not started.

## Totals

- **Current JARVIS local tools:** 7.
- **Stanford OpenJarvis:** 53 tools recorded as registered on Windows; 67 `register` decorator declarations appear in source, including optional/platform-specific entries and storage backends.
- **Ankit JARVIS:** 321 `@tool` source declarations; all 321 register under the Python 3.11 environment. The backend namespaces registered tools as `ankit_<name>`.
- **Current selectable agents:** 22 OpenJarvis registry names on Windows.
- **Ankit JARVIS agent components:** 3 components (orchestrator, background-agent manager, research pipeline), mapped to JARVIS/OpenJarvis services; they are not additional registered agent classes.
- **Tool count:** 59 in the existing JARVIS runtime inventory. With all 321 Ankit registry entries loaded, the source-level combined inventory is 380 names (59 + 321). Some tools still depend on the Ankit Hub or external service configuration.

## Local JARVIS tools

`system_resources`, `model_inventory`, `knowledge_search`, `process_inventory`, `service_inventory`, `open_url`, `launch_app`.

## Stanford OpenJarvis tool source declarations

Names below are grouped by source module. Some are optional or platform-specific; the Windows runtime inventory is 53.

- `agent_tools.py`: `agent_kill`, `agent_list`, `agent_send`, `agent_spawn`
- `apple_calendar.py`: `calendar_search`, `calendar_upcoming`
- `apply_patch.py`: `apply_patch`
- `audio_tool.py`: `audio_transcribe`
- `browser.py`: `browser_click`, `browser_extract`, `browser_navigate`, `browser_screenshot`, `browser_type`
- `browser_axtree.py`: `browser_axtree`
- `calculator.py`: `calculator`
- `channel_tools.py`: `channel_list`, `channel_send`, `channel_status`
- `code_interpreter.py`: `code_interpreter`
- `code_interpreter_docker.py`: `code_interpreter_docker`
- `db_query.py`: `db_query`
- `digest_collect.py`: `digest_collect`
- `docker_shell_exec.py`: `docker_shell_exec`
- `file_read.py`: `file_read`
- `file_write.py`: `file_write`
- `fx_macro.py`: `fx_macro_data`
- `git_tool.py`: `git_commit`, `git_diff`, `git_log`, `git_status`
- `http_request.py`: `http_request`
- `image_tool.py`: `image_generate`
- `knowledge_search.py`: `knowledge_search`
- `knowledge_sql.py`: `knowledge_sql`
- `knowledge_tools.py`: `kg_add_entity`, `kg_add_relation`, `kg_neighbors`, `kg_query`
- `llm_tool.py`: `llm`
- `memory_manage.py`: `memory_manage`
- `pdf_tool.py`: `pdf_extract`
- `proactive_tools.py`: `check_permission`, `execute_pending_actions`, `get_pending_actions`, `queue_action`, `record_decision`
- `repl.py`: `repl`
- `retrieval.py`: `retrieval`
- `scan_chunks.py`: `scan_chunks`
- `shell_exec.py`: `shell_exec`
- `skill_manage.py`: `skill_manage`
- `storage/bm25.py`: `bm25`
- `storage/colbert_backend.py`: `colbert`
- `storage/dense.py`: `dense`
- `storage/faiss_backend.py`: `faiss`
- `storage/hybrid.py`: `hybrid`
- `storage/knowledge_graph.py`: `knowledge_graph`
- `storage/sqlite.py`: `sqlite`
- `storage_tools.py`: `memory_index`, `memory_retrieve`, `memory_search`, `memory_store`
- `text_to_speech.py`: `text_to_speech`
- `think.py`: `think`
- `user_profile_manage.py`: `user_profile_manage`
- `weather.py`: `get_weather`
- `web_search.py`: `web_search`

## Ankit JARVIS tool declarations

Source commit `d0a2c2184a089f1170131038047a625f2cb9e5fb`; 321 declarations grouped by module:

- `action_history_tools.py`: `action_detail`, `action_history`, `action_summary`
- `agent_tools.py`: `agent_cancel`, `agent_create`, `agent_handoff`, `agent_list`, `agent_status`, `plan_action`, `plan_create`
- `ambient_tools.py`: `ambient_focus_history`, `ambient_scan`, `ambient_watch`
- `background_task_tools.py`: `bg_task_cancel`, `bg_task_create`, `bg_task_list`, `bg_task_status`
- `briefing_tools.py`: `briefing_generate`, `briefing_history`, `briefing_quick`
- `browser.py`: `browser_click`, `browser_navigate`, `browser_open`, `browser_press`, `browser_read`, `browser_snapshot`, `browser_tabs`, `browser_type`
- `buffer_tools.py`: `buffer_analytics`, `buffer_post`, `buffer_profiles`, `buffer_queue`
- `calendar_tools.py`: `calendar_events`, `calendar_feeds`
- `case_tools.py`: `case_get`, `case_list`, `case_save`
- `chrome_tools.py`: `chrome_click`, `chrome_get_content`, `chrome_list_tabs`, `chrome_navigate`, `chrome_run_js`, `chrome_screenshot`, `chrome_type`
- `clipboard_manager_tools.py`: `clipboard_capture`, `clipboard_history`, `clipboard_paste`, `clipboard_pin`, `clipboard_pinned`
- `clipboard_tools.py`: `clipboard_get`, `clipboard_search`
- `codereview_tools.py`: `codereview_blame`, `codereview_diff`, `codereview_log`, `codereview_stats`
- `comms.py`: `call_start`, `email_list`, `email_read`, `email_send`, `settings_open`
- `community_catalogue_tools.py`: `community_install`, `community_skills`, `skill_install_github`
- `computer.py`: `ui_click`, `ui_hotkey`, `ui_snapshot`, `ui_type`
- `conversation_tools.py`: `conversation_list`, `conversation_search`
- `credential_tools.py`: `credential_check_password`, `credential_check_reuse`, `credential_generate`
- `dashboard_tools.py`: `dashboard_push`, `dashboard_read`, `dashboard_snapshot`, `dashboard_widget_add`, `dashboard_widget_remove`, `desk_show`
- `desktop.py`: `apps_open`, `apps_search`, `clipboard_read`, `clipboard_write`, `power_lock`, `web_open`, `window_close`, `window_focus`, `window_set_state`, `windows_list`
- `dev_tools.py`: `error_explain`, `git_diff`, `git_log`, `git_status`, `project_launch`
- `digest_tools.py`: `digest_now`, `digest_preview`
- `digital_human_tools.py`: `avatar_colorway`, `avatar_form`, `avatar_mood`, `avatar_particles`, `avatar_pose`, `avatar_state`
- `dryrun_tools.py`: `dry_run`, `tool_inspect`
- `extra.py`: `files_delete`, `files_mkdir`, `files_move`, `power_action`
- `file_processor_tools.py`: `file_convert`, `file_extract`
- `file_tools.py`: `daily_note`, `file_index_folder`, `file_name_search`, `file_search`, `web_clip`
- `files.py`: `files_list`, `files_open`, `files_read`, `files_search`, `files_write`
- `fitness_tools.py`: `fitness_check`, `fitness_log`, `fitness_reminder`, `fitness_summary`
- `flight_tools.py`: `flight_open`, `flight_search`
- `focus_tools.py`: `focus_end`, `focus_start`, `focus_stats`, `focus_status`
- `gods_eye_tools.py`: `gods_eye_setup`, `gods_eye_start`, `gods_eye_status`, `gods_eye_stop`
- `health_tools.py`: `health_import`, `health_log`, `health_sources`, `health_summary`, `health_sync`, `health_trend`
- `homeassistant_tools.py`: `ha_control`, `ha_list`, `ha_scene`, `ha_temperature`
- `imagegen_tools.py`: `image_generate`, `image_list`
- `inbox_tools.py`: `inbox_counts`, `inbox_ingest`, `inbox_list`, `inbox_mark`, `inbox_read`, `inbox_sync`
- `incident_tools.py`: `incident_capture`, `incident_network`, `incident_process_detail`, `incident_service_status`
- `intake_tools.py`: `document_intake`
- `invoice_tools.py`: `invoice_create`, `invoice_get`, `invoice_list`, `invoice_update_status`
- `knowledge_tools.py`: `kb_add`, `kb_delete`, `kb_graph`, `kb_list`, `kb_read`, `kb_search`
- `mcp_catalogue_tools.py`: `mcp_catalogue`, `mcp_install`, `mcp_uninstall`
- `media.py`: `media_control`, `volume_set`
- `memory_tools.py`: `memory_forget`, `memory_recall`, `memory_remember`, `memory_review`
- `mirofish_tools.py`: `mirofish_build_graph`, `mirofish_chat`, `mirofish_report`, `mirofish_simulate`, `mirofish_status`
- `model_tools.py`: `model_current`, `model_list`, `model_refresh`, `model_switch`
- `music_tools.py`: `music_lyrics`, `music_play`, `music_search`
- `note_tools.py`: `note_add`, `note_daily_append`, `note_delete`, `note_list`, `note_search`, `note_today`
- `persona_tools.py`: `persona_append`, `persona_get`, `persona_set`
- `preset_tools.py`: `preset_apply`, `preset_list`
- `privacy_tools.py`: `privacy_dns_lookup`, `privacy_listening_ports`, `privacy_net_audit`, `privacy_startup_audit`
- `project_tools.py`: `project_analyze`, `project_create`
- `quick_settings_tools.py`: `brightness_get`, `night_light_toggle`, `quick_bluetooth_toggle`, `quick_brightness_set`, `quick_volume_set`, `quick_wifi_toggle`
- `regulatory_tools.py`: `regulatory_compare`
- `relevance.py`: `tool_search`
- `research_tools.py`: `deep_research`, `research_status`
- `revenucat_tools.py`: `rc_grant`, `rc_offerings`, `rc_overview`, `rc_subscriber`
- `routine_tools.py`: `routine_create`, `routine_delete`, `routine_list`, `undo_last`, `undo_list`
- `runbook_tools.py`: `runbook_create`, `runbook_delete`, `runbook_get`, `runbook_list`, `runbook_run`
- `scheduler_tools.py`: `schedule_cancel`, `schedule_create`, `schedule_list`
- `scratchpad_tools.py`: `scratchpad_add`, `scratchpad_clear`, `scratchpad_delete`, `scratchpad_list`, `scratchpad_search`
- `screenshot_tools.py`: `clip_capture`, `clip_delete`, `clip_list`, `clip_tag`
- `search_tools.py`: `content_search`, `file_find`
- `security_tools.py`: `security_kill`, `security_lock`, `security_network`, `security_processes`
- `sentinel_tools.py`: `sentinel_check`, `sentinel_create`, `sentinel_list`, `sentinel_remove`
- `settings_tools.py`: `bluetooth_toggle`, `brightness_set`, `open_settings`, `wifi_toggle`
- `shell.py`: `shell_run`
- `situation_tools.py`: `news_sources`, `situation_alert`, `situation_alert_list`, `situation_briefing`, `situation_feed_add`, `situation_feed_list`, `situation_feed_presets`, `situation_feed_remove`, `situation_ingest`, `situation_refresh`
- `skill_tools.py`: `skill_create`, `skill_list`
- `system.py`: `process_kill`, `process_list`, `system_status`
- `telegram_tools.py`: `telegram_send`, `telegram_status`
- `timer_tools.py`: `reminder_cancel`, `reminder_list`, `reminder_set`, `stopwatch`, `timer_cancel`, `timer_list`, `timer_set`
- `todo_tools.py`: `todo_add`, `todo_delete`, `todo_done`, `todo_list`, `todo_update`
- `traffic_tools.py`: `map_providers`, `traffic_commute`, `traffic_now`
- `uat_tools.py`: `uat_trace`
- `verification_tools.py`: `model_stats`, `verify_last_action`
- `vision_tools.py`: `screen_capture`, `screen_ocr`, `screen_search`
- `voice_call_tools.py`: `voice_call`, `voice_call_config`, `voice_call_status`
- `voice_memo_tools.py`: `voice_memo_delete`, `voice_memo_get`, `voice_memo_list`, `voice_memo_save`, `voice_memo_search`, `voice_memo_start`, `voice_memo_stop`
- `weather_tools.py`: `air_quality`, `weather_get`, `weather_providers`
- `whatsapp_tools.py`: `whatsapp_autoreply_rule`, `whatsapp_autoreply_set`, `whatsapp_autoreply_status`, `whatsapp_send`, `whatsapp_send_document`, `whatsapp_status`
- `workflow_tools.py`: `workflow_delete`, `workflow_list`, `workflow_record_start`, `workflow_record_step`, `workflow_record_stop`, `workflow_replay`
- `youtube_tools.py`: `youtube_play`, `youtube_search`, `youtube_transcript`

## Selectable agents

The current JARVIS agent picker uses these OpenJarvis registry names:

`advisors`, `archon`, `baseline_cloud`, `baseline_local`, `claude_code`, `conductor`, `deep_research`, `mini_swe_agent`, `minions`, `monitor_operative`, `morning_digest`, `native_openhands`, `native_react`, `opencode`, `openhands`, `operative`, `orchestrator`, `proactive`, `rlm`, `simple`, `skillorchestra`, `toolorchestra`

Agent aliases with direct provider or external runtime dependencies are restricted in Private mode.

## Ankit JARVIS agent components

- `Orchestrator` ? OpenJarvis `orchestrator` agent.
- `AgentManager` / `PlanManager` ? JARVIS serialized task manager and task controls.
- `deep_research` pipeline ? OpenJarvis `deep_research` agent.

## Backend services

- Loopback FastAPI backend and bundled React desktop UI.
- Adaptive model router for configured local and cloud inference; existing `.env` and model files remain the configuration source.
- OpenJarvis agent registry and serialized task worker.
- SQLite task, session, conversation, and local knowledge stores.
- Central approval queue, execution budgets, cancellation, and emergency stop.
- System telemetry, process/service inventory, model inventory, document retrieval, and vision routing.
- Windows offline push-to-talk speech path.

## Service integrations present in the cloned Ankit source

Availability depends on local setup, optional Python packages, and service credentials:

- **Model providers:** Ollama, LM Studio, NVIDIA NIM, Anthropic, OpenAI, Google Gemini, OpenRouter, Groq.
- **Messaging and calling:** IMAP/SMTP email, Telegram, WhatsApp, Windows Phone Link, Twilio, Plivo, Exotel, Vonage, Telnyx, Sinch.
- **Home and browser:** Home Assistant, Chrome/Chromium DevTools, Playwright browser, MCP servers.
- **Work and publishing:** Buffer, RevenueCat, calendar feeds (iCal), Git, local shell and Windows UI automation.
- **Information services:** weather and air quality providers, maps/traffic, flight lookup, YouTube, public web search.
- **Local data and device capabilities:** clipboard, files/documents, SQLite memory/knowledge, screen capture/OCR, audio, timers, reminders, fitness and health records.

## Integration limits

The Ankit source metadata and lockfile now support Python 3.11. The cloned tools are routed through the JARVIS approval and execution adapter, but tools that call source-Hub-only services or need external credentials cannot be confirmed functional from source declarations alone. The registry import confirmed all 321 tools and the dependency check passed; the backend app and tests were not run.
