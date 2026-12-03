"""Collect license metadata of planned Python packages from the PyPI JSON API
and the CIFAR-10 dataset page text (for docs/licenses.md). Read-only network.

Usage: python scripts/collect_licenses.py
Writes results/licenses_raw.json. Nothing is installed.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import littools as lt  # noqa: E402
from fetch_fulltext import html_to_text  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
# Planned versions = latest on PyPI on 2026-11-10 (torch CUDA wheel from download.pytorch.org
# shares the version number; license metadata is taken from PyPI).
PACKAGES = {"torch": "2.15.0", "torchvision": "0.29.2", "numpy": "2.5.4",
            "matplotlib": "3.11.2", "pyyaml": "6.0.3", "pytest": "9.2.0"}
CIFAR_URL = "https://www.cs.toronto.edu/~kriz/cifar.html"


def main() -> None:
    out = {"packages": {}, "cifar10": {}}
    for name, ver in PACKAGES.items():
        info = json.loads(lt.http_get(f"https://pypi.org/pypi/{name}/{ver}/json"))["info"]
        classifiers = [c for c in info.get("classifiers") or [] if c.startswith("License")]
        lic = (info.get("license") or "")
        out["packages"][name] = {
            "version": ver,
            "license_expression": info.get("license_expression"),
            "license_field": lic[:200] + ("..." if len(lic) > 200 else ""),
            "license_classifiers": classifiers,
            "home_page": info.get("home_page") or (info.get("project_urls") or {}).get("Homepage"),
        }
        print(name, ver, out["packages"][name]["license_expression"], classifiers[:2])
    html = lt.http_get(CIFAR_URL).decode("utf-8", "replace")
    text = html_to_text(html)
    keep = [l for l in text.splitlines()
            if re.search(r"licen|cite|citation|copyright|terms|permission|tech report|"
                         r"Learning Multiple Layers", l, re.I)]
    out["cifar10"] = {"url": CIFAR_URL, "relevant_lines": keep[:20],
                      "mentions_license": any(re.search(r"licen", l, re.I) for l in keep)}
    print("CIFAR lines:", *keep[:10], sep="\n  ")
    (ROOT / "results" / "licenses_raw.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
