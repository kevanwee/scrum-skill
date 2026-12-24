#!/usr/bin/env python3
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIAGRAMS = ("orchestration", "team", "sprint-loop", "story-life")
ASSETS = ("icon.svg", "social-preview.png", *(f"{name}{theme}.svg" for name in DIAGRAMS for theme in ("", "-dark")))
GENERATOR = ROOT / "skills/scrum-dashboard/scripts/generate_dashboard.py"


def publish(output: Path) -> None:
    shutil.copytree(ROOT / "site", output)
    (output / "assets").mkdir()
    for name in ASSETS:
        shutil.copy(ROOT / "assets" / name, output / "assets" / name)
    subprocess.run([sys.executable, str(GENERATOR), "--demo", "--output", str(output / "records/index.html")], check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Collect the website and the files it shows into a new folder.")
    parser.add_argument("output", type=Path)
    publish(parser.parse_args().output)
