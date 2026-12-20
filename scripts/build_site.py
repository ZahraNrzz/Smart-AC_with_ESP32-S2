"""Builds _site/ : copies the dashboard page + all CSVs and writes manifest.json.
Repo layout expected (written by the ESP32): data/<device>/<sensor>/<YYYY-MM>/<YYYY-MM-DD>.csv
"""
import json
import os
import shutil
from datetime import datetime, timezone

SRC, DATA, OUT = "site_src", "data", "_site"

shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(OUT)
for name in os.listdir(SRC):
    shutil.copy(os.path.join(SRC, name), OUT)

manifest = {"generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "devices": {}}
if os.path.isdir(DATA):
    shutil.copytree(DATA, os.path.join(OUT, "data"))
    for dev in sorted(os.listdir(DATA)):
        dpath = os.path.join(DATA, dev)
        if not os.path.isdir(dpath):
            continue
        sensors, days = [], []
        for sensor in sorted(os.listdir(dpath)):
            spath = os.path.join(dpath, sensor)
            if not os.path.isdir(spath):
                continue
            sensors.append(sensor)
            if sensor == "combined":
                for month in sorted(os.listdir(spath)):
                    for f in sorted(os.listdir(os.path.join(spath, month))):
                        if f.endswith(".csv"):
                            days.append(f[:-4])
        manifest["devices"][dev] = {"sensors": sensors, "days": sorted(days)}

with open(os.path.join(OUT, "manifest.json"), "w") as f:
    json.dump(manifest, f)
print("site built:", {d: len(v["days"]) for d, v in manifest["devices"].items()}, "days")
