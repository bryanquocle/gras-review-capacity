"""Rebuild every output in this repository from the shipped data.

Usage:
    python reproduce.py            # both versions, using the shipped letter dates
    python reproduce.py --parse    # also re-extract dates from the FDA letter PDFs
                                   # (needs data/letters/, included in the Zenodo archive)

Each version (as_filed, corrected) is rebuilt in build/<version>/ and its
stdout is written to build/<version>/outputs/. Compare those files with
<version>/outputs/ to confirm the published numbers.
"""
import os
import pathlib
import shutil
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent
GRAS_DATE = "2026-12-07"
SHARED = [f"GRAS_inventory_{GRAS_DATE}.csv", "coding_final.csv", "letter_dates.csv"]
STEPS = ["analysis_v1.py", "survival_v1.py", "queue_model.py"]


def run(script, cwd, out, args=()):
    env = dict(os.environ, GRAS_DATE=GRAS_DATE, PYTHONIOENCODING="utf-8")
    res = subprocess.run([sys.executable, str(script), *args], cwd=cwd, env=env,
                         capture_output=True, text=True, encoding="utf-8")
    out.write_text(res.stdout, encoding="utf-8")
    if res.returncode != 0:
        sys.exit(f"{script.name} failed:\n{res.stderr}")


def build(version, parse):
    src = ROOT / version
    work = ROOT / "build" / version
    shutil.rmtree(work, ignore_errors=True)
    (work / "data").mkdir(parents=True)
    (work / "analysis").mkdir()
    outs = work / "outputs"
    outs.mkdir()
    for name in SHARED:
        shutil.copy(ROOT / "data" / name, work / "data" / name)
    if parse:
        letters = ROOT / "data" / "letters"
        if not letters.is_dir():
            sys.exit("data/letters/ not found: download the Zenodo archive, or run without --parse")
        shutil.copytree(letters, work / "data" / "letters")
        run(src / "scripts" / "parse_letters.py", work, outs / "parse_letters.txt", [str(work / "data")])
    else:
        shutil.copy(src / "data" / "letter_dates_v2.csv", work / "data" / "letter_dates_v2.csv")
    for step in STEPS:
        run(src / "scripts" / step, work, outs / step.replace(".py", ".txt"))
    print(f"{version}: outputs in {outs.relative_to(ROOT)}")


if __name__ == "__main__":
    parse = "--parse" in sys.argv
    for v in ("as_filed", "corrected"):
        build(v, parse)
