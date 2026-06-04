"""Recent activity log shared by UI layers."""
import time
from pathlib import Path

ACTIVITY_LOG = Path(__file__).parents[1] / "output" / "recent_activity.log"


def append_activity(message: str) -> None:
    ACTIVITY_LOG.parent.mkdir(parents=True, exist_ok=True)
    ts = time.strftime("%Y-%m-%d %H:%M:%S")
    with open(ACTIVITY_LOG, "a", encoding="utf-8") as f:
        f.write(f"[{ts}] {message}\n")


def read_activity(limit: int = 50) -> str:
    if not ACTIVITY_LOG.exists():
        return "No activity yet."
    lines = ACTIVITY_LOG.read_text(encoding="utf-8").strip().splitlines()
    return "\n".join(lines[-limit:]) if lines else "No activity yet."
