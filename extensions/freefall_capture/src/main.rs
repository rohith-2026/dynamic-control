use std::io::{self, Write};
use std::io::{BufRead, BufReader};
use std::path::Path;
use std::thread;
use std::time::Duration;
use std::time::Instant;

use freefall_client_core::backend::Capture;
use freefall_client_core::privacy::{CaptureScope, plan_capture};
use serde::Deserialize;
use serde_json::{Value, json};
#[cfg(windows)]
mod island;

fn main() {
    if let Err(error) = run() {
        eprintln!("{error}");
        std::process::exit(1);
    }
}

#[cfg(windows)]
fn run() -> Result<(), String> {
    let args: Vec<String> = std::env::args().skip(1).collect();
    if args.as_slice() == ["--island"] {
        return island::run();
    }
    if let [flag, hwnd, pid] = args.as_slice()
        && flag == "--window"
    {
        return capture_window(
            hwnd.parse().map_err(|_| "invalid window")?,
            pid.parse().map_err(|_| "invalid pid")?,
        );
    }
    if args.as_slice() == ["--rpc"] {
        return run_rpc();
    }
    let list = args.as_slice() == ["--list-displays"];
    let display = match args.as_slice() {
        [flag, value] if flag == "--display" => value
            .parse::<u32>()
            .map_err(|_| "--display must be a positive display number")?,
        [] => 1,
        _ if list => 1,
        _ => return Err("usage: jarvis-freefall-capture [--list-displays | --display N]".into()),
    };

    freefall_windows::win::init()?;
    let mut capture = freefall_windows::win::capture::WinCapture::new(None)?;
    let displays = capture.displays();
    if list {
        serde_json::to_writer(io::stdout().lock(), &displays)
            .map_err(|_| "could not encode display list")?;
        return Ok(());
    }

    let scope = CaptureScope::FullScreen { display };
    let bounds = capture
        .display_bounds(display)
        .ok_or("capture: unknown display")?;
    let plan = plan_capture(&scope, bounds, &capture.windows())
        .map_err(|_| "capture: display is unavailable")?;
    let stdout = io::stdout();
    let mut output = stdout.lock();
    let mut previous_jpeg: Option<Vec<u8>> = None;

    loop {
        let frame = capture.grab(display, &plan)?;
        if previous_jpeg.as_deref() == Some(frame.jpeg.as_slice()) {
            // A zero-length record is a heartbeat, not a screenshot. It keeps
            // the authenticated Python websocket alive without retransmitting
            // an unchanged desktop frame.
            output
                .write_all(&0u32.to_le_bytes())
                .and_then(|_| output.flush())
                .map_err(|_| "capture: frame stream closed")?;
            thread::sleep(Duration::from_millis(900));
            continue;
        }
        let size = u32::try_from(frame.jpeg.len()).map_err(|_| "capture: frame too large")?;
        if size == 0 || size > 1_000_000 {
            return Err("capture: frame exceeds the 1 MB vision limit".into());
        }
        output
            .write_all(&size.to_le_bytes())
            .and_then(|_| output.write_all(&frame.jpeg))
            .and_then(|_| output.flush())
            .map_err(|_| "capture: frame stream closed")?;
        previous_jpeg = Some(frame.jpeg);
        thread::sleep(Duration::from_millis(900));
    }
}

#[cfg(windows)]
fn capture_window(hwnd: isize, pid: u32) -> Result<(), String> {
    use freefall_client_core::privacy::CapturePlan;
    use freefall_windows::win::{capture::WinCapture, probe};
    freefall_windows::win::init()?;
    let windows = probe::windows();
    let target = windows
        .iter()
        .find(|(h, w)| *h == hwnd && w.on_screen && w.owner.pid == pid)
        .map(|(_, w)| w)
        .ok_or("window unavailable")?;
    // Private capture composites the process's windows. Require one unambiguous
    // visible source and recheck identity and placement after reading the frame.
    let unique = |list: &[(isize, freefall_client_core::privacy::WindowInfo)]| {
        let mut own = list
            .iter()
            .filter(|(_, w)| w.on_screen && w.owner == target.owner);
        own.next().is_some_and(|(h, w)| *h == hwnd && w == target) && own.next().is_none()
    };
    if !unique(&windows) {
        return Err("ambiguous window".into());
    }
    let mut source = WinCapture::new(Some(target.owner))?;
    let plan = CapturePlan {
        region: target.rect,
        keep: Some(vec![target.rect]),
        windows: Some(1),
    };
    let frame = source.grab(1, &plan)?;
    if frame.owner != Some(target.owner) || !unique(&probe::windows()) || frame.jpeg.len() > 970000
    {
        return Err("window capture unavailable".into());
    }
    io::stdout()
        .lock()
        .write_all(&frame.jpeg)
        .map_err(|_| "window pipe closed".into())
}

#[cfg(not(windows))]
fn run() -> Result<(), String> {
    Err("the Freefall desktop capture backend runs on Windows only".into())
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct RpcRequest {
    op: String,
    #[serde(default)]
    hwnd: Option<isize>,
    #[serde(default)]
    pid: Option<u32>,
    #[serde(default)]
    action: Option<String>,
}

#[cfg(windows)]
fn run_rpc() -> Result<(), String> {
    let stdin = io::stdin();
    let mut stdout = io::stdout().lock();
    for line in BufReader::new(stdin.lock()).lines() {
        let response = match line {
            Ok(line) if line.len() <= 4096 => match serde_json::from_str::<RpcRequest>(&line) {
                Ok(request) => match dispatch_rpc(request) {
                    Ok(data) => json!({"ok": true, "data": data}),
                    Err(error) => json!({"ok": false, "error": error}),
                },
                Err(_) => json!({"ok": false, "error": "invalid request"}),
            },
            Ok(_) => json!({"ok": false, "error": "request too large"}),
            Err(_) => return Err("could not read Rust IPC request".into()),
        };
        serde_json::to_writer(&mut stdout, &response)
            .map_err(|_| "could not encode Rust IPC response")?;
        stdout
            .write_all(b"\n")
            .map_err(|_| "Rust IPC response pipe closed")?;
        stdout
            .flush()
            .map_err(|_| "Rust IPC response pipe closed")?;
    }
    Ok(())
}

#[cfg(not(windows))]
fn run_rpc() -> Result<(), String> {
    Err("the JARVIS Rust execution engine runs on Windows only".into())
}

#[cfg(windows)]
fn dispatch_rpc(request: RpcRequest) -> Result<Value, String> {
    match request.op.as_str() {
        "volume" => volume(request.action.as_deref()),
        "wallpaper" => wallpaper(request.action.as_deref()),
        "active_window"
            if request.hwnd.is_none() && request.pid.is_none() && request.action.is_none() =>
        {
            active_window().map(|window| json!(window))
        }
        "window_action" => {
            let hwnd = request.hwnd.ok_or("window handle required")?;
            let pid = request.pid.ok_or("process id required")?;
            let action = request.action.as_deref().ok_or("window action required")?;
            perform_window_action(hwnd, pid, action)
        }
        "window_controls" => {
            let hwnd = request.hwnd.ok_or("window handle required")?;
            let pid = request.pid.ok_or("process id required")?;
            read_window_controls(hwnd, pid)
        }
        _ => Err("unsupported Rust IPC operation".into()),
    }
}

#[cfg(windows)]
fn volume(action: Option<&str>) -> Result<Value, String> {
    use windows::Win32::{
        Media::Audio::{
            Endpoints::IAudioEndpointVolume, IMMDeviceEnumerator, MMDeviceEnumerator, eMultimedia,
            eRender,
        },
        System::Com::{
            CLSCTX_ALL, COINIT_MULTITHREADED, CoCreateInstance, CoInitializeEx, CoUninitialize,
        },
    };
    let level = action
        .map(str::parse::<u8>)
        .transpose()
        .map_err(|_| "Invalid volume")?;
    if level.is_some_and(|v| v > 100) {
        return Err("Invalid volume".into());
    }
    // SAFETY: COM is initialized on this RPC thread. Interfaces drop before uninitializing.
    unsafe {
        CoInitializeEx(None, COINIT_MULTITHREADED)
            .ok()
            .map_err(|_| "Audio initialization failed")?;
        let result = (|| -> windows::core::Result<_> {
            let devices: IMMDeviceEnumerator =
                CoCreateInstance(&MMDeviceEnumerator, None, CLSCTX_ALL)?;
            let device = devices.GetDefaultAudioEndpoint(eRender, eMultimedia)?;
            let audio: IAudioEndpointVolume = device.Activate(CLSCTX_ALL, None)?;
            let before = audio.GetMasterVolumeLevelScalar()?;
            if let Some(v) = level {
                audio.SetMasterVolumeLevelScalar(v as f32 / 100., std::ptr::null())?;
            }
            let after = audio.GetMasterVolumeLevelScalar()?;
            Ok(
                json!({"before":(before*100.).round() as u8,"after":(after*100.).round() as u8,"muted":audio.GetMute()?.as_bool()}),
            )
        })();
        CoUninitialize();
        result.map_err(|_| "Could not verify Windows volume".into())
    }
}

#[cfg(windows)]
fn wallpaper(action: Option<&str>) -> Result<Value, String> {
    use windows_sys::Win32::UI::WindowsAndMessaging::{
        SPI_GETDESKWALLPAPER, SPI_SETDESKWALLPAPER, SPIF_SENDCHANGE, SPIF_UPDATEINIFILE,
        SystemParametersInfoW,
    };
    fn current() -> Result<String, String> {
        let mut buf = vec![0u16; 32768];
        // SAFETY: the supplied capacity is in UTF-16 units.
        if unsafe {
            SystemParametersInfoW(
                SPI_GETDESKWALLPAPER,
                buf.len() as u32,
                buf.as_mut_ptr().cast(),
                0,
            )
        } == 0
        {
            return Err("Wallpaper unavailable".into());
        }
        Ok(String::from_utf16_lossy(
            &buf[..buf.iter().position(|&c| c == 0).unwrap_or(buf.len())],
        ))
    }
    let before = current()?;
    if let Some(path) = action {
        if path.contains('\0')
            || path.starts_with(['\\', '/'])
            || !Path::new(path).is_absolute()
            || !Path::new(path).is_file()
        {
            return Err("Expected local image".into());
        }
        let mut buf: Vec<u16> = path.encode_utf16().chain([0]).collect();
        // SAFETY: the terminated string lives for the duration of this synchronous call.
        if unsafe {
            SystemParametersInfoW(
                SPI_SETDESKWALLPAPER,
                0,
                buf.as_mut_ptr().cast(),
                SPIF_UPDATEINIFILE | SPIF_SENDCHANGE,
            )
        } == 0
        {
            return Err("Wallpaper update failed".into());
        }
    }
    Ok(json!({"before":before,"after":current()?}))
}

#[cfg(windows)]
fn read_window_controls(hwnd: isize, pid: u32) -> Result<Value, String> {
    use freefall_client_core::{backend::Accessibility, privacy::element_table};
    use freefall_windows::win::{ax::WinAx, probe};

    freefall_windows::win::init()?;
    let (region, target) = probe::windows()
        .into_iter()
        .find(|(handle, info)| *handle == hwnd && info.owner.pid == pid && info.on_screen)
        .map(|(_, info)| (info.rect, info.owner))
        .ok_or("window target changed")?;
    if probe::start_time(pid) != Some(target.start_time) {
        return Err("window target changed".into());
    }
    let frame = [
        region[2].round().clamp(1.0, 32768.0) as u32,
        region[3].round().clamp(1.0, 32768.0) as u32,
    ];
    let mut automation = WinAx::new().map_err(|_| "Windows UI Automation unavailable")?;
    let tree = automation
        .tree(target, region, frame)
        .map_err(|_| "Windows UI Automation tree unavailable")?;
    let (elements, truncated) = element_table(&tree, target, frame);
    if probe::pid_of(probe::hwnd(hwnd)) != pid || probe::start_time(pid) != Some(target.start_time)
    {
        return Err("window target changed".into());
    }
    let rows: Vec<Value> = elements
        .iter()
        .take(60)
        .filter_map(|element| {
            if matches!(element.role.as_str(), "field" | "document" | "terminal") {
                return None;
            }
            let name = element.title.as_ref()?;
            let name: String = name.chars().take(160).collect();
            let (x, y, w, h) = (
                element.x + region[0] as i64,
                element.y + region[1] as i64,
                element.w,
                element.h,
            );
            (w > 0 && h > 0).then(|| {
                json!({
                    "name": name, "kind": element.role, "bounds": [x, y, x + w, y + h],
                })
            })
        })
        .collect();
    Ok(json!({"controls": rows, "truncated": truncated || elements.len() > 60}))
}

#[cfg(windows)]
#[derive(serde::Serialize)]
struct ActiveWindow {
    hwnd: isize,
    pid: u32,
    process: String,
    process_path: String,
    title: String,
    unresponsive: bool,
}

#[cfg(windows)]
fn active_window() -> Result<ActiveWindow, String> {
    use windows::Win32::Foundation::CloseHandle;
    use windows::Win32::System::Threading::{
        OpenProcess, PROCESS_NAME_WIN32, PROCESS_QUERY_LIMITED_INFORMATION,
        QueryFullProcessImageNameW,
    };
    use windows::Win32::UI::WindowsAndMessaging::{
        GetForegroundWindow, GetWindowTextW, GetWindowThreadProcessId, IsHungAppWindow,
    };
    use windows::core::PWSTR;

    // SAFETY: these calls query the current foreground window and its owning process.
    unsafe {
        let window = GetForegroundWindow();
        if window.0.is_null() {
            return Err("no foreground window".into());
        }
        let mut pid = 0u32;
        GetWindowThreadProcessId(window, Some(&mut pid));
        if pid == 0 {
            return Err("foreground process unavailable".into());
        }
        let process_handle = OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, false, pid)
            .map_err(|_| "foreground process path unavailable")?;
        let mut path = vec![0u16; 32768];
        let mut length = path.len() as u32;
        let path_result = QueryFullProcessImageNameW(
            process_handle,
            PROCESS_NAME_WIN32,
            PWSTR(path.as_mut_ptr()),
            &mut length,
        );
        let _ = CloseHandle(process_handle);
        path_result.map_err(|_| "foreground process path unavailable")?;
        let process_path = String::from_utf16_lossy(&path[..length as usize]);
        let process = Path::new(&process_path)
            .file_name()
            .and_then(|name| name.to_str())
            .ok_or("foreground process name unavailable")?
            .to_owned();
        let mut title = vec![0u16; 1024];
        let count = GetWindowTextW(window, &mut title).max(0) as usize;
        Ok(ActiveWindow {
            hwnd: window.0 as isize,
            pid,
            process,
            process_path,
            title: String::from_utf16_lossy(&title[..count]),
            unresponsive: IsHungAppWindow(window).as_bool(),
        })
    }
}

#[cfg(windows)]
fn perform_window_action(hwnd_value: isize, pid: u32, action: &str) -> Result<Value, String> {
    use windows::Win32::Foundation::{HWND, LPARAM, WPARAM};
    use windows::Win32::UI::WindowsAndMessaging::{
        GetForegroundWindow, GetWindowThreadProcessId, IsIconic, IsWindow, PostMessageW,
        SW_MINIMIZE, SW_RESTORE, ShowWindow, WM_CLOSE,
    };

    let hwnd = HWND(hwnd_value as *mut _);
    // SAFETY: the handle and process identity are rechecked before each action.
    unsafe {
        let mut current_pid = 0u32;
        GetWindowThreadProcessId(hwnd, Some(&mut current_pid));
        if !IsWindow(Some(hwnd)).as_bool() || current_pid != pid {
            return Err("window target changed".into());
        }
        match action {
            "focus" => {
                if IsIconic(hwnd).as_bool() {
                    let _ = ShowWindow(hwnd, SW_RESTORE);
                }
                if !windows::Win32::UI::WindowsAndMessaging::SetForegroundWindow(hwnd).as_bool() {
                    return Err("Windows denied foreground focus".into());
                }
            }
            "minimize" => {
                let _ = ShowWindow(hwnd, SW_MINIMIZE);
            }
            "restore" => {
                let _ = ShowWindow(hwnd, SW_RESTORE);
            }
            "close" => PostMessageW(Some(hwnd), WM_CLOSE, WPARAM(0), LPARAM(0))
                .map_err(|_| "Windows rejected the close request")?,
            _ => return Err("unsupported window action".into()),
        }
        let deadline = Instant::now() + Duration::from_millis(1500);
        loop {
            let valid = IsWindow(Some(hwnd)).as_bool();
            let mut current_pid = 0u32;
            if valid {
                GetWindowThreadProcessId(hwnd, Some(&mut current_pid));
            }
            let still_owned = valid && current_pid == pid;
            let verified = match action {
                "close" => !valid,
                "focus" => still_owned && GetForegroundWindow() == hwnd,
                "minimize" => still_owned && IsIconic(hwnd).as_bool(),
                "restore" => still_owned && !IsIconic(hwnd).as_bool(),
                _ => false,
            };
            if verified {
                return Ok(
                    json!({"hwnd": hwnd_value, "pid": pid, "action": action, "verified": true}),
                );
            }
            if Instant::now() >= deadline {
                return Err("window action outcome was not verified".into());
            }
            thread::sleep(Duration::from_millis(50));
        }
    }
}
