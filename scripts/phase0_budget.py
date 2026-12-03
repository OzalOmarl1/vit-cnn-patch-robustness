"""Phase 0 budget measurements driver (prereg 8; DV5). Resumable.

Runs each measurement in a fresh process (scripts/phase0_timing_worker.py),
skipping measurements whose JSON already exists. Logs GPU temperature, SM
clock, power and utilisation every 15 s to results/phase0/gpu_log.csv and the
AC/battery status to results/phase0/power_status.json.

Order: training timing for (resnet18, vit) x (A, B) in default and
deterministic mode (recipe B-mix has the same cost as B); attack-step timing
per architecture and mode; 30-minute thermal test (ViT, recipe B).
If an effective batch of 512 does not fit in memory, micro-batches of 256,
then 128 are tried (gradient accumulation, prereg 2.3).

Usage: python scripts/phase0_budget.py
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "phase0"
TIMING = OUT / "timing"
PY = sys.executable
WORKER = str(ROOT / "scripts" / "phase0_timing_worker.py")


def run(args: list[str]) -> int:
    print(">>", " ".join(args), flush=True)
    return subprocess.call([PY, "-X", "utf8", WORKER, *args], cwd=ROOT)


def power_status() -> dict:
    cmd = ["powershell", "-NoProfile", "-Command",
           "Get-CimInstance Win32_Battery | Select-Object BatteryStatus,EstimatedChargeRemaining | ConvertTo-Json"]
    try:
        raw = subprocess.run(cmd, capture_output=True, text=True, timeout=60).stdout.strip()
        return {"raw": json.loads(raw) if raw else None,
                "note": "BatteryStatus 2 = on AC power (Win32_Battery documentation)"}
    except Exception as e:  # noqa: BLE001
        return {"error": repr(e)}


def main() -> None:
    TIMING.mkdir(parents=True, exist_ok=True)
    (OUT / "power_status.json").write_text(json.dumps(power_status(), indent=1) + "\n", encoding="utf-8", newline="\n")
    gpu_log = open(OUT / "gpu_log.csv", "a", encoding="utf-8", newline="\n")
    mon = subprocess.Popen(["nvidia-smi", "--query-gpu=timestamp,temperature.gpu,clocks.sm,power.draw,utilization.gpu,memory.used",
                            "--format=csv,noheader", "-l", "15"], stdout=gpu_log, stderr=subprocess.DEVNULL)
    try:
        for mode in ("default", "deterministic"):
            for arch in ("resnet18", "vit"):
                for recipe in ("A", "B"):
                    done = list(TIMING.glob(f"train_{arch}_{recipe}_{mode}_mb*.json"))
                    if done:
                        continue
                    micros = [None] if recipe == "A" else [None, 256, 128]
                    for micro in micros:
                        a = ["train", "--arch", arch, "--recipe", recipe, "--mode", mode]
                        if micro:
                            a += ["--micro", str(micro)]
                        if run(a) == 0:
                            break
                    else:
                        print(f"!! training timing failed for {arch}/{recipe}/{mode}", flush=True)
            for arch in ("resnet18", "vit"):
                if not (TIMING / f"attack_{arch}_{mode}.json").exists():
                    run(["attack", "--arch", arch, "--mode", mode])
        if not list(TIMING.glob("thermal_*.json")):
            a = ["thermal", "--minutes", "30"]
            vb = sorted(TIMING.glob("train_vit_B_default_mb*.json"))
            if vb:
                micro = json.loads(vb[0].read_text(encoding="utf-8")).get("micro_batch")
                if micro:
                    a += ["--micro", str(micro)]
            run(a)
    finally:
        mon.terminate()
        gpu_log.close()
    print("phase0 budget measurements finished", flush=True)


if __name__ == "__main__":
    main()
