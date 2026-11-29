"""Launch installed Windows apps without relying on URL scheme handlers."""
import os
from pathlib import Path
import shutil
import subprocess
import webbrowser


TEAMS_URL = "https://teams.microsoft.com/v2/"


def open_teams():
    """Open the desktop app if registered in Start, otherwise open Teams web."""
    try:
        result = subprocess.run(
            ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command",
             "Get-StartApps | Where-Object { $_.Name -match '^(Microsoft )?Teams( |$)' } "
             "| Select-Object -First 1 -ExpandProperty AppID"],
            capture_output=True, text=True, errors="replace", timeout=5,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
    except (OSError, subprocess.TimeoutExpired):
        result = None
    app_id = result.stdout.strip() if result and result.returncode == 0 else ""
    if app_id:
        try:
            subprocess.Popen(["explorer.exe", f"shell:AppsFolder\\{app_id}"])
            return "desktop"
        except OSError:
            pass
    for folder in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA"):
        base = os.environ.get(folder)
        if not base:
            continue
        for relative in ("Google/Chrome/Application/chrome.exe",
                         "Microsoft/Edge/Application/msedge.exe"):
            browser = Path(base) / relative
            if browser.is_file():
                try:
                    subprocess.Popen([str(browser), f"--app={TEAMS_URL}"])
                    return "web"
                except OSError:
                    continue
    if not webbrowser.open(TEAMS_URL, new=1):
        raise OSError("Could not open Teams in the default browser.")
    return "web"


def find_code_executable():
    on_path = shutil.which("Code.exe")
    if on_path:
        return on_path
    for variable, subfolder in (
        ("LOCALAPPDATA", "Programs/Microsoft VS Code"),
        ("ProgramFiles", "Microsoft VS Code"),
        ("ProgramFiles(x86)", "Microsoft VS Code"),
    ):
        base = os.environ.get(variable)
        if base:
            executable = Path(base) / subfolder / "Code.exe"
            if executable.is_file():
                return str(executable)
    return None


def open_code(path):
    executable = find_code_executable()
    if not executable:
        raise OSError("VS Code was not found. Open the project file in VS Code, "
                      "or add the directory containing Code.exe to PATH.")
    subprocess.Popen([executable, "--reuse-window", str(path.resolve())])
