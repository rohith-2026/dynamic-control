#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

use std::{path::PathBuf, process::Command};
use tauri::{WebviewUrl, WebviewWindowBuilder};

fn project_root() -> Result<PathBuf, String> {
    let candidates = [
        std::env::var_os("ROHITH_JARVIS_ROOT").map(PathBuf::from),
        std::env::current_dir().ok(),
        std::env::current_exe().ok().and_then(|p| p.parent().map(PathBuf::from)),
        Some(PathBuf::from(env!("CARGO_MANIFEST_DIR"))),
    ];
    for candidate in candidates.into_iter().flatten() {
        for root in candidate.ancestors() {
            if root.join("bridge").join("desktop.py").is_file() {
                return Ok(root.to_path_buf());
            }
        }
    }
    Err("ROHITH-JARVIS project folder was not found".into())
}

fn launch_url() -> Result<String, String> {
    let root = project_root()?;
    let python = root.join(".venv").join("Scripts").join("python.exe");
    if !python.is_file() {
        return Err("Project Python environment is missing; use scripts/setup.ps1".into());
    }
    let output = Command::new(python)
        .args(["-m", "bridge.desktop", "--url"])
        .current_dir(root)
        .output()
        .map_err(|_| "Could not start the local JARVIS launcher".to_string())?;
    if !output.status.success() {
        return Err("Local JARVIS backend failed to launch; inspect scripts/diagnostics.ps1".into());
    }
    let result: serde_json::Value = serde_json::from_slice(&output.stdout)
        .map_err(|_| "Local launcher returned an invalid session URL".to_string())?;
    let url = result.get("url").and_then(|v| v.as_str())
        .ok_or_else(|| "Local launcher did not provide a session URL".to_string())?;
    if !url.starts_with("http://127.0.0.1:") {
        return Err("Refusing a non-loopback JARVIS session URL".into());
    }
    Ok(url.to_string())
}

fn main() {
    tauri::Builder::default()
        .setup(|app| {
            let url = launch_url().map_err(std::io::Error::other)?;
            WebviewWindowBuilder::new(app, "main", WebviewUrl::External(url.parse().map_err(std::io::Error::other)?))
                .title("ROHITH JARVIS")
                .inner_size(1280.0, 820.0)
                .min_inner_size(820.0, 600.0)
                .build()?;
            Ok(())
        })
        .run(tauri::generate_context!())
        .expect("ROHITH JARVIS desktop runtime failed");
}
