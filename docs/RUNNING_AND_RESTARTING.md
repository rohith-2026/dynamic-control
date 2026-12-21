# Running and restarting JARVIS

Use **PowerShell**. These commands use the installed environment and do not require running `.ps1` scripts.

## Run JARVIS

```powershell
cd C:\ROHITH-JARVIS
.\.venv\Scripts\python.exe -m bridge.desktop --native
```

This opens the native desktop app with its floating orb and starts the backend if necessary. Keep this terminal open while using the app. If JARVIS is already running, restore its window from the system tray.

For a browser window instead:

```powershell
cd C:\ROHITH-JARVIS
.\.venv\Scripts\python.exe -m bridge.desktop
```

Use the launcher to establish an authenticated session; opening the backend URL directly may show a locked page.

## Check status

Run in a second PowerShell window:

```powershell
cd C:\ROHITH-JARVIS
.\.venv\Scripts\python.exe -m bridge.control status
.\.venv\Scripts\python.exe -m bridge.control resources
```

Healthy backend output includes `"status": "ok"` and `"worker_alive": true`. A connection-refused error means the backend is not reachable.

Check Ollama separately:

```powershell
Invoke-RestMethod http://127.0.0.1:11434/api/tags -TimeoutSec 5
```

## Restart with a 20-second pause

1. Finish active tasks, or cancel them in Operations.
2. Right-click the JARVIS tray icon and choose **Exit window**. Close old JARVIS browser tabs too.
3. To restart Ollama as well, choose **Quit Ollama** from its tray icon. Otherwise it will keep running.
4. Run the following block. If the backend is already stopped, skip the `bridge.control stop` line.

```powershell
cd C:\ROHITH-JARVIS
.\.venv\Scripts\python.exe -m bridge.control stop

Start-Sleep -Seconds 20

# Start the local model server if it is not responding.
try {
    Invoke-RestMethod http://127.0.0.1:11434/api/tags -TimeoutSec 3 | Out-Null
} catch {
    $JarvisOllama = (Get-Command ollama.exe -ErrorAction Stop).Source
    Start-Process -FilePath $JarvisOllama -ArgumentList 'serve' -WindowStyle Hidden
}

.\.venv\Scripts\python.exe -m bridge.desktop --native
```

Startup begins after the 20-second pause; loading the backend and models can take additional time. Check status in another PowerShell window after the app opens.

The backend restarts its workers, embedded tool hub and timers. Speech and vision models load as needed. FreeFall capture starts when you share a display. External integrations that are not configured are not activated by restarting.

## Stop JARVIS

Exit the desktop window through its tray menu, then run:

```powershell
cd C:\ROHITH-JARVIS
.\.venv\Scripts\python.exe -m bridge.control stop
```

This stops the JARVIS backend; Ollama remains a separate service. Use Ollama's tray menu if you also want to stop it.

## Pause actions without shutting down

```powershell
.\.venv\Scripts\python.exe -m bridge.control emergency-stop
```

Resume task execution:

```powershell
.\.venv\Scripts\python.exe -m bridge.control resume
```

## If startup fails

To see backend startup errors directly, run this while the backend is stopped:

```powershell
cd C:\ROHITH-JARVIS
.\.venv\Scripts\python.exe -m bridge.cli serve
```

If the launcher reports a missing frontend build:

```powershell
cd C:\ROHITH-JARVIS\frontend
npm.cmd run build
cd ..
.\.venv\Scripts\python.exe -m bridge.desktop --native
```

For screen sharing, open **Vision**, choose a display, then click **Share selected display**. Click **Stop screen sharing** to release capture.
