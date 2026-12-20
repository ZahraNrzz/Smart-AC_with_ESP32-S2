"""
Builds the GitHub Pages website in _site/.
"""

import json
import shutil
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / "index.html"
RAW_PAGE = ROOT / "raw-data.html"
DATA = ROOT / "esp32-logs"
OUT = ROOT / "_site"
OUT_DATA = OUT / "data"

if not INDEX.is_file():
    raise FileNotFoundError(f"index.html was not found: {INDEX}")
if not RAW_PAGE.is_file():
    raise FileNotFoundError(f"raw-data.html was not found: {RAW_PAGE}")

shutil.rmtree(OUT, ignore_errors=True)
OUT.mkdir(parents=True, exist_ok=True)

shutil.copy2(INDEX, OUT / "index.html")
shutil.copy2(RAW_PAGE, OUT / "raw-data.html")

for folder in ("assets", "css", "js", "images"):
    source = ROOT / folder
    if source.is_dir():
        shutil.copytree(source, OUT / folder, dirs_exist_ok=True)

manifest = {
    "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    "devices": {}
}

if DATA.is_dir():
    shutil.copytree(DATA, OUT_DATA, dirs_exist_ok=True)

    for device_path in sorted(DATA.iterdir()):
        if not device_path.is_dir():
            continue

        sensor_days = {}
        for sensor_path in sorted(device_path.iterdir()):
            if not sensor_path.is_dir():
                continue

            days = []
            # Expected: esp32-logs/DEVICE/SENSOR/YYYY-MM/YYYY-MM-DD.csv
            for month_path in sorted(sensor_path.iterdir()):
                if month_path.is_dir():
                    days.extend(
                        f.stem for f in month_path.glob("*.csv") if f.is_file()
                    )
            sensor_days[sensor_path.name] = sorted(set(days))

        manifest["devices"][device_path.name] = {
            "sensors": sorted(sensor_days.keys()),
            "days": sensor_days.get("combined", []),
            "sensor_days": sensor_days
        }

with open(OUT / "manifest.json", "w", encoding="utf-8") as file:
    json.dump(manifest, file, indent=2, ensure_ascii=False)

print("Website build completed.")
print({
    device: {sensor: len(days) for sensor, days in info["sensor_days"].items()}
    for device, info in manifest["devices"].items()
})
