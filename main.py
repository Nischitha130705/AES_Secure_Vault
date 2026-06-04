"""
AES Secure Vault — entry point

Default: Streamlit web UI (opens in Chrome or Microsoft Edge)
Legacy desktop UI: python main.py --desktop
"""
import argparse
import base64
import os
import subprocess
import sys
from pathlib import Path

if sys.platform.startswith("win"):
    python_root = Path(sys.base_prefix)
    tcl_root = python_root / "tcl"
    if tcl_root.exists():
        os.environ.setdefault("TCL_LIBRARY", str(tcl_root / "tcl8.6"))
        os.environ.setdefault("TK_LIBRARY", str(tcl_root / "tk8.6"))

ROOT = Path(__file__).parent
ASSETS_DIR = ROOT / "assets"
ASSETS_DIR.mkdir(parents=True, exist_ok=True)
DEFAULT_PORT = 8501

MIN_PNG_B64 = (
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR4nGNgYAAAAAMAASsJTYQAAAAASUVORK5CYII="
)


def _write_asset_if_missing(name: str, b64data: str) -> None:
    path = ASSETS_DIR / name
    if path.exists():
        return
    try:
        path.write_bytes(base64.b64decode(b64data))
    except Exception:
        path.write_bytes(
            b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01"
            b"\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\nIDATx\x9cc``\x00"
            b"\x00\x00\x04\x00\x01\x0b\x0b\x02\x9b\xdd\x00\x00\x00\x00IEND\xaeB`\x82"
        )


_write_asset_if_missing("logo.png", MIN_PNG_B64)
_write_asset_if_missing("background.png", MIN_PNG_B64)


def run_streamlit(browser: str, fullscreen: bool, port: int) -> None:
    from backend.browser_launch import (
        browser_label,
        find_browser,
        open_app,
        wait_for_server,
    )

    app_path = ROOT / "streamlit_app.py"
    url = f"http://localhost:{port}"

    exe = find_browser(browser)
    if exe is None:
        print(
            "Could not find Google Chrome or Microsoft Edge.\n"
            "Install Chrome or Edge, or open this URL manually after the server starts:\n"
            f"  {url}\n"
        )
    else:
        print(f"Will open in {browser_label(exe)}: {url}")

    proc = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "streamlit",
            "run",
            str(app_path),
            "--server.headless",
            "true",
            "--server.port",
            str(port),
        ],
        cwd=str(ROOT),
    )

    if exe and wait_for_server(url):
        open_app(url, preference=browser, fullscreen=fullscreen)
        print(f"Opened {browser_label(exe)}.")
    elif exe:
        print(f"Server is slow to start. Open manually: {url}")

    try:
        proc.wait()
    except KeyboardInterrupt:
        proc.terminate()


def main() -> None:
    parser = argparse.ArgumentParser(description="AES Secure Vault")
    parser.add_argument(
        "--desktop",
        action="store_true",
        help="Launch CustomTkinter desktop UI instead of Streamlit",
    )
    parser.add_argument(
        "--browser",
        choices=["auto", "chrome", "edge"],
        default="auto",
        help="Browser to open (default: Chrome, else Edge)",
    )
    parser.add_argument(
        "--fullscreen",
        action="store_true",
        help="Open browser in full screen (F11-style)",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=DEFAULT_PORT,
        help=f"Streamlit port (default: {DEFAULT_PORT})",
    )
    args = parser.parse_args()

    if args.desktop:
        from frontend.login import LoginApp

        LoginApp().run()
        return

    if not sys.platform.startswith("win"):
        print("Tip: On Windows, the app opens in Chrome or Edge automatically.")
        subprocess.run(
            [
                sys.executable,
                "-m",
                "streamlit",
                "run",
                str(ROOT / "streamlit_app.py"),
                "--server.port",
                str(args.port),
            ],
            cwd=str(ROOT),
            check=False,
        )
        return

    run_streamlit(args.browser, args.fullscreen, args.port)


if __name__ == "__main__":
    main()
