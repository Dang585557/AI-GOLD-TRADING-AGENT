"""Publish one approved signal to MT5 Common\\Files using atomic replacement."""
import csv
import os
import tempfile
from pathlib import Path
from datetime import datetime, timezone

def write_signal(common_files_path: str, symbol: str, decision: dict,
                 volume: float, signal_max_age_seconds: int) -> Path:
    folder = Path(common_files_path) / "AI_GOLD"
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / "signal.csv"
    fd, temp_name = tempfile.mkstemp(prefix="signal_", suffix=".tmp", dir=folder)
    try:
        with os.fdopen(fd, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow([
                decision["action"], symbol, f"{volume:.2f}",
                f'{float(decision["stop_loss"]):.3f}',
                f'{float(decision["take_profit"]):.3f}',
                int(datetime.now(timezone.utc).timestamp()),
                signal_max_age_seconds
            ])
        os.replace(temp_name, target)
    finally:
        if os.path.exists(temp_name):
            os.unlink(temp_name)
    return target
