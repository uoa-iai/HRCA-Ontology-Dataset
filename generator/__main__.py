"""Check the published HRCA dataset or build a separate working copy."""

import argparse
import csv
import json
import shutil
import tempfile
from pathlib import Path

from .dataset_generator import DESIGN_FIELDS, SEEDED_IDS, create_profile
from .dataset_validation import validate_profile

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "dataset"
FILES = ("instance.json", "tasks.csv", "edges.csv")


def csv_row(row):
    return {
        key: json.dumps(value, separators=(",", ":"))
        if isinstance(value, list)
        else ""
        if value is None
        else str(value)
        for key, value in row.items()
    }


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(csv_row(row) for row in rows)


def write_instance(folder, instance):
    for part in ("tasks", "edges"):
        write_csv(folder / f"{part}.csv", instance[part])
    (folder / "instance.json").write_bytes(
        json.dumps(instance, indent=2).encode("utf-8")
    )


def audit(folder):
    instance = json.loads((folder / "instance.json").read_bytes())
    warnings = validate_profile(instance, folder.name)
    for part in ("tasks", "edges"):
        with (folder / f"{part}.csv").open(encoding="utf-8-sig", newline="") as stream:
            reader = csv.DictReader(stream)
            if reader.fieldnames != list(instance[part][0]) or list(reader) != [
                csv_row(row) for row in instance[part]
            ]:
                raise ValueError(
                    f"{folder.name}: {part}.csv differs from instance.json"
                )
    meta = instance["profile_metadata"]
    tasks = instance["tasks"]
    index_row = {
        "ProfileID": folder.name,
        "Tasks": len(tasks),
        "Edges": len(instance["edges"]),
        **{field: meta[field] for field in DESIGN_FIELDS},
        "RobotEligibleCount": sum(t["RobotEligible"] for t in tasks),
        "ConfiguredSupport": sum(t["RequiresRobotPreAssist"] for t in tasks),
        "CriticalPath_s": round(meta["CriticalPathLength"], 6),
    }
    return index_row, warnings


def same_content(left, right):
    """Ignore CRLF/LF differences introduced during checkout."""
    return left.read_bytes().replace(b"\r\n", b"\n") == right.read_bytes().replace(
        b"\r\n", b"\n"
    )


def build(out, check):
    rows, outside, residual = [], [], []
    for i in range(1, 13):
        folder = out / f"G{i}"
        folder.mkdir()
        if i in SEEDED_IDS:
            write_instance(folder, create_profile(i))
            if check:
                for name in FILES:
                    if not same_content(folder / name, DATA / folder.name / name):
                        raise ValueError(
                            f"{folder.name}/{name}: regenerated file differs"
                        )
        else:
            for name in FILES:
                shutil.copyfile(DATA / folder.name / name, folder / name)
        row, (timing, support) = audit(folder)
        rows.append(row)
        outside.extend(timing)
        residual.extend(support)
    write_csv(out / "profiles.csv", rows)
    if check and not same_content(out / "profiles.csv", DATA / "profiles.csv"):
        raise ValueError("Recomputed index differs from dataset/profiles.csv")
    print(
        f"Checked {len(rows)} profiles, {sum(r['Tasks'] for r in rows)} tasks "
        f"and {sum(r['Edges'] for r in rows)} precedence relations."
    )
    if outside or residual:
        print(
            f"Duration warnings: {len(outside)} tasks outside the nominal ranges, "
            f"{len(residual)} assistance options with no positive residual time."
        )
        print("See dataset/README.md for the duration criteria.")
    return outside, residual


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--check",
        action="store_true",
        help="Check the release in a temporary directory.",
    )
    mode.add_argument(
        "--output", type=Path, help="New output directory (default: build/dataset)."
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Fail on duration warnings and list the affected task IDs.",
    )
    args = parser.parse_args()
    if args.check:
        with tempfile.TemporaryDirectory() as temp:
            outside, residual = build(Path(temp), check=True)
    else:
        out = (args.output or ROOT / "build" / "dataset").resolve()
        if out == DATA.resolve() or DATA.resolve() in out.parents or out.exists():
            parser.error("Choose a new directory outside dataset/ with --output.")
        out.mkdir(parents=True)
        outside, residual = build(out, check=False)
        print(f"Dataset prepared in {out}")
    if args.strict and (outside or residual):
        print("Outside nominal ranges:", ", ".join(outside))
        print("Nonpositive residual time:", ", ".join(residual))
        raise SystemExit(1)


if __name__ == "__main__":
    main()
