"""Freeze the pre-Stage-4 tracked baseline before Stage 4 metadata edits.

Only status/index README files and 00_admin/contribution_log.md are allowed to
change in place during Stage 4. Every other file already tracked at the Stage 4
start is listed here so the non-interactive Stage 4 audit can prove that
scientific tables, reports, slides, scripts, and calculation records were
preserved.
"""

from __future__ import annotations

import csv
import hashlib
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "04_analysis" / "stage4_protected_hashes.csv"
MUTABLE_METADATA = {
    "README.md",
    "00_admin/contribution_log.md",
    "04_analysis/README.md",
    "04_analysis/scripts/README.md",
    "05_report/README.md",
    "06_defense/README.md",
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest().upper()


def main() -> None:
    tracked = subprocess.check_output(
        ["git", "ls-files", "-z"],
        cwd=ROOT,
    ).decode("utf-8").split("\0")
    rows = []
    for relative_path in sorted(path for path in tracked if path):
        if relative_path in MUTABLE_METADATA or relative_path == OUTPUT.relative_to(ROOT).as_posix():
            continue
        absolute_path = ROOT / relative_path
        if not absolute_path.is_file():
            raise FileNotFoundError(relative_path)
        rows.append(
            {
                "relative_path": relative_path,
                "sha256": sha256(absolute_path),
                "category": "pre_stage4_tracked_baseline",
            }
        )
    with OUTPUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=["relative_path", "sha256", "category"],
            lineterminator="\n",
        )
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {OUTPUT.relative_to(ROOT)} with {len(rows)} protected rows")


if __name__ == "__main__":
    main()
