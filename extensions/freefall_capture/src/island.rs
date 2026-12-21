//! A non-activating Windows HUD. The backend owns the pipe and its lifetime.
use std::{
    io::{self, BufRead},
    ptr::null_mut,
    sync::mpsc,
    thread,
    time::{Duration, Instant},
};
use windows_sys::{
    Win32::{
        Foundation::*,
        Graphics::Gdi::*,
        System::LibraryLoader::GetModuleHandleW,
        UI::{
            Input::KeyboardAndMouse::{GetAsyncKeyState, VK_ESCAPE},
            WindowsAndMessaging::*,
        },
    },
    core::w,
};

unsafe extern "system" fn procedure(hwnd: HWND, msg: u32, wp: WPARAM, lp: LPARAM) -> LRESULT {
    // SAFETY: Both windows and all GDI objects are owned by this UI thread.
    unsafe {
        match msg {
            WM_MOUSEACTIVATE => MA_NOACTIVATE as isize,
            WM_LBUTTONUP => {
                println!("stop");
                PostQuitMessage(0);
                0
            }
            WM_PAINT => {
                let mut ps = PAINTSTRUCT::default();
                let dc = BeginPaint(hwnd, &mut ps);
                let mut r = RECT::default();
                GetClientRect(hwnd, &mut r);
                let dot = r.right < 60;
                let brush = CreateSolidBrush(if dot { 0xffa060 } else { 0x1d1008 });
                FillRect(dc, &r, brush);
                DeleteObject(brush);
                let edge = CreateSolidBrush(0xffc690);
                FrameRect(dc, &r, edge);
                DeleteObject(edge);
                let pen = SelectObject(dc, GetStockObject(NULL_PEN));
                let x = if dot { r.right / 2 } else { 25 };
                let y = r.bottom / 2;
                for (radius, color) in
                    [(13, 0x83331e), (10, 0xdb6b35), (7, 0xffbd67), (4, 0xfff5df)]
                {
                    let brush = CreateSolidBrush(color);
                    let old = SelectObject(dc, brush);
                    Ellipse(dc, x - radius, y - radius, x + radius + 1, y + radius + 1);
                    SelectObject(dc, old);
                    DeleteObject(brush);
                }
                SelectObject(dc, pen);
                if !dot {
                    let mut title = [0u16; 96];
                    let n = GetWindowTextW(hwnd, title.as_mut_ptr(), 96);
                    SetBkMode(dc, TRANSPARENT as i32);
                    SetTextColor(dc, 0xfff5e4);
                    let old = SelectObject(dc, GetStockObject(DEFAULT_GUI_FONT));
                    r.left = 47;
                    r.right -= 12;
                    DrawTextW(
                        dc,
                        title.as_ptr(),
                        n,
                        &mut r,
                        DT_SINGLELINE | DT_VCENTER | DT_NOPREFIX | DT_END_ELLIPSIS,
                    );
                    SelectObject(dc, old);
                }
                EndPaint(hwnd, &ps);
                0
            }
            _ => DefWindowProcW(hwnd, msg, wp, lp),
        }
    }
}

pub fn run() -> Result<(), String> {
    freefall_windows::win::init()?;
    let (tx, rx) = mpsc::channel();
    thread::spawn(move || {
        for line in io::stdin().lock().lines().map_while(Result::ok) {
            if line.len() > 256 || tx.send(line).is_err() {
                break;
            }
        }
    });
    // SAFETY: Windows are non-interactive except for the stop button. The OS
    // owns successful region assignments and the window class until exit.
    unsafe {
        let class = w!("JarvisFreefall");
        let instance = GetModuleHandleW(null_mut());
        let wc = WNDCLASSW {
            lpfnWndProc: Some(procedure),
            hInstance: instance,
            lpszClassName: class,
            ..Default::default()
        };
        if RegisterClassW(&wc) == 0 {
            return Err("overlay class unavailable".into());
        }
        let make = |flags| {
            CreateWindowExW(
                WS_EX_TOOLWINDOW | WS_EX_NOACTIVATE | WS_EX_TOPMOST | flags,
                class,
                w!("Freefall"),
                WS_POPUP,
                0,
                0,
                1,
                1,
                null_mut(),
                null_mut(),
                instance,
                null_mut(),
            )
        };
        let pill = make(0);
        let dot = make(WS_EX_TRANSPARENT | WS_EX_LAYERED);
        if pill.is_null() || dot.is_null() {
            return Err("overlay windows unavailable".into());
        }
        SetLayeredWindowAttributes(dot, 0, 225, LWA_ALPHA);
        SetWindowRgn(dot, CreateEllipticRgn(0, 0, 28, 28), 1);
        let flags = SWP_NOACTIVATE | SWP_SHOWWINDOW;
        let mut mouse = POINT::default();
        GetCursorPos(&mut mouse);
        let mut pos = (mouse.x, mouse.y);
        let mut prev = null_mut();
        let mut width = 0;
        let mut monitor = null_mut();
        let mut state = String::from("Ready");
        let mut aim = None;
        let mut esc = false;
        let mut last = None;
        let mut ready = false;
        loop {
            let mut msg = MSG::default();
            while PeekMessageW(&mut msg, null_mut(), 0, 0, PM_REMOVE) != 0 {
                if msg.message == WM_QUIT {
                    return Ok(());
                }
                DispatchMessageW(&msg);
            }
            let pressed = GetAsyncKeyState(VK_ESCAPE as i32) < 0;
            if pressed && !esc {
                if last.is_some_and(|t: Instant| t.elapsed() < Duration::from_millis(600)) {
                    println!("stop");
                    return Ok(());
                }
                last = Some(Instant::now());
            }
            esc = pressed;
            let foreground = GetForegroundWindow();
            if foreground != prev {
                prev = foreground;
                let mut pid = 0;
                GetWindowThreadProcessId(foreground, &mut pid);
                let mut title = [0u16; 128];
                let n = GetWindowTextW(foreground, title.as_mut_ptr(), 128);
                let name = String::from_utf16_lossy(&title[..n as usize]);
                if pid != 0
                    && n > 0
                    && name != "ROHITH JARVIS"
                    && name != "Program Manager"
                    && IsWindowVisible(foreground) != 0
                {
                    println!("target {} {}", foreground as usize, pid);
                } else if name != "ROHITH JARVIS" {
                    aim = None;
                    println!("clear");
                }
            }
            loop {
                match rx.try_recv() {
                    Ok(line) => {
                        let Ok((label, point)) =
                            serde_json::from_str::<(String, Option<(i32, i32)>)>(&line)
                        else {
                            continue;
                        };
                        if label == "exit" {
                            return Ok(());
                        }
                        state = label;
                        if let Some(p) = point {
                            aim = Some((p, Instant::now()))
                        }
                    }
                    Err(mpsc::TryRecvError::Disconnected) => return Ok(()),
                    Err(mpsc::TryRecvError::Empty) => break,
                }
            }
            GetCursorPos(&mut mouse);
            let current = MonitorFromPoint(mouse, MONITOR_DEFAULTTONEAREST);
            let goal = if state == "Ready" { 246 } else { 328 };
            let mut title = [0u16; 96];
            let n = GetWindowTextW(pill, title.as_mut_ptr(), 96);
            let caption = format!("FREEFALL    /    {state}      ·      Stop");
            if String::from_utf16_lossy(&title[..n as usize]) != caption {
                let wide: Vec<_> = caption.encode_utf16().chain([0]).collect();
                SetWindowTextW(pill, wide.as_ptr());
                InvalidateRect(pill, null_mut(), 0);
            }
            if width != goal || monitor != current {
                monitor = current;
                width = if width == 0 {
                    goal
                } else {
                    width + (goal - width).clamp(-18, 18)
                };
                let mut info = MONITORINFO {
                    cbSize: std::mem::size_of::<MONITORINFO>() as u32,
                    ..Default::default()
                };
                GetMonitorInfoW(current, &mut info);
                let r = info.rcWork;
                SetWindowRgn(pill, CreateRoundRectRgn(0, 0, width + 1, 45, 44, 44), 1);
                SetWindowPos(
                    pill,
                    HWND_TOPMOST,
                    (r.left + r.right - width) / 2,
                    r.top + 10,
                    width,
                    44,
                    flags,
                );
            }
            let (x, y) = aim
                .filter(|(_, t)| t.elapsed() < Duration::from_millis(1650))
                .map(|a| a.0)
                .unwrap_or((mouse.x + 21, mouse.y + 24));
            let ease = |a: i32, b: i32| {
                if (a - b).abs() < 4 {
                    b
                } else {
                    a + (b - a) / 3
                }
            };
            let next = (ease(pos.0, x), ease(pos.1, y));
            if next != pos || !ready {
                pos = next;
                SetWindowPos(dot, HWND_TOPMOST, pos.0 - 14, pos.1 - 14, 28, 28, flags);
            }
            if !ready {
                println!("ready");
                ready = true;
            }
            thread::sleep(Duration::from_millis(if pos == (x, y) && width == goal {
                60
            } else {
                16
            }));
        }
    }
}
