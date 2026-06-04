"""Open the Streamlit app in Chrome or Microsoft Edge on Windows."""
from __future__ import annotations

import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

CHROME_PATHS = (
    Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
    Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
    Path.home() / "AppData" / "Local" / "Google" / "Chrome" / "Application" / "chrome.exe",
)

EDGE_PATHS = (
    Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
    Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
)


def find_browser(preference: str = "auto") -> Path | None:
    preference = preference.lower()
    chrome = next((p for p in CHROME_PATHS if p.is_file()), None)
    edge = next((p for p in EDGE_PATHS if p.is_file()), None)

    if preference == "chrome":
        return chrome
    if preference in ("edge", "microsoft", "msedge"):
        return edge
    return chrome or edge


def browser_label(exe: Path) -> str:
    name = exe.name.lower()
    if "chrome" in name:
        return "Google Chrome"
    if "msedge" in name or "edge" in str(exe).lower():
        return "Microsoft Edge"
    return exe.name


def wait_for_server(url: str, timeout: float = 45.0) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            urllib.request.urlopen(url, timeout=1)
            return True
        except (urllib.error.URLError, TimeoutError, OSError):
            time.sleep(0.4)
    return False


def open_app(
    url: str,
    preference: str = "auto",
    fullscreen: bool = False,
) -> Path | None:
    exe = find_browser(preference)
    if exe is None:
        return None

    args = [str(exe)]
    if fullscreen:
        args.append("--start-fullscreen")
    args.append(url)
    subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return exe


def ensure_windows() -> None:
    if not sys.platform.startswith("win"):
        raise OSError("Chrome/Edge auto-launch is supported on Windows only.")
