
"""
Builds the GitHub Pages website in _site/.

Expected ESP32 data structure:

esp32-logs/
└── DEVICE_ID/
    ├── combined/
    │   └── YYYY-MM/
    │       └── YYYY-MM-DD.csv
    ├── sht35/
    │   └── YYYY-MM/
    │       └── YYYY-MM-DD.csv
    └── ...
"""

import json
import shutil
from pathlib import Path
from datetime import datetime, timezone

# Project root: parent of the scripts directory
ROOT = Path(__file__).resolve().parent.parent

# Source paths
INDEX = ROOT / "index.html"
DATA = ROOT / "esp32-logs"

# Build output
OUT = ROOT / "_site"
OUT_DATA = OUT / "data"

# Check dashboard file
if not INDEX.is_file():
    raise FileNotFoundError(
        f"index.html was not found: {INDEX}"
    )

# Clean previous build
shutil.rmtree(OUT, ignore_errors=True)
OUT.mkdir(parents=True, exist_ok=True)

# Copy dashboard
shutil.copy2(INDEX, OUT / "index.html")

# Copy additional static assets if present
for folder in ("assets", "css", "js", "images"):
    source = ROOT / folder

    if source.is_dir():
        shutil.copytree(
            source,
            OUT / folder,
            dirs_exist_ok=True
        )

manifest = {
    "generated_utc": datetime.now(timezone.utc).strftime(
        "%Y-%m-%dT%H:%M:%SZ"
    ),
    "devices": {}
}

# Copy sensor data and build manifest
if DATA.is_dir():

    shutil.copytree(
        DATA,
        OUT_DATA,
        dirs_exist_ok=True
    )

    for device_path in sorted(DATA.iterdir()):

        if not device_path.is_dir():
            continue

        device = device_path.name
        sensors = []
        days = []

        for sensor_path in sorted(device_path.iterdir()):

            if not sensor_path.is_dir():
                continue

            sensor = sensor_path.name
            sensors.append(sensor)

            # Dashboard currently loads combined CSV files
            if sensor == "combined":

                for month_path in sorted(sensor_path.iterdir()):

                    if not month_path.is_dir():
                        continue

                    for csv_file in sorted(month_path.glob("*.csv")):
                        days.append(csv_file.stem)

        manifest["devices"][device] = {
            "sensors": sensors,
            "days": sorted(set(days))
        }

# Write manifest
with open(
    OUT / "manifest.json",
    "w",
    encoding="utf-8"
) as file:

    json.dump(
        manifest,
        file,
        indent=2,
        ensure_ascii=False
    )

print("Website build completed.")
print(
    "Devices and CSV days:",
    {
        device: len(info["days"])
        for device, info in manifest["devices"].items()
    }
)
