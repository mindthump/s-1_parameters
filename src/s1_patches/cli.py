"""`s1` command: survey, show, diff and csv for S-1 .PRM pattern files."""

import argparse
import csv
import json
import sys
from pathlib import Path

from . import importtests, survey
from .params import PARAMS, display, is_default
from .prm import EMPTY_MOTION, EMPTY_PB, SUBSTEP_PATTERNS, Pattern, note_name


def pattern_label(path: Path) -> str:
    """'1-01' from S1_PTN1-01.PRM, plus the pack's name from patch_names.json beside BACKUP/ if any."""
    slot = path.stem.removeprefix("S1_PTN")
    names_file = path.parent.parent / "patch_names.json"
    name = json.loads(names_file.read_text()).get(slot, "") if names_file.exists() else ""
    return f"{slot} {name}".strip()


def show(args) -> None:
    p = Pattern.read(args.file)
    print(f"== {args.file}")
    for key, value in p.header.items():
        if args.all or not is_default(key, value):
            d = PARAMS.get(key, {})
            print(f"  {key:24} {value:>7}  {display(key, value, p.header)!s:<20} {d.get('NAME', '')}")
    print("== Notes (step: note/velocity/gate ..., substep, probability)")
    for step in p.notes:
        if voices := p.voices(step):
            f = p.notes[step]
            notes = "  ".join(f"{note_name(n)}/{v}/{g}" for n, v, g in voices)
            extra = "".join([f"  substep={SUBSTEP_PATTERNS[f['SUBSTEP']]}" if f["SUBSTEP"] else "",
                             f"  prob={f['PROB'] * 10}%" if f["PROB"] != 10 else ""])
            after = "  (after LAST)" if step > p.header["LENG"] else ""
            print(f"  {step:>2}: {notes}{extra}{after}")
    lanes = {i: p.header[f"MOTION_CC{i}"] for i in range(1, 9) if p.header[f"MOTION_CC{i}"] != -1}
    pb = sum(f["PB"] != EMPTY_PB for f in p.motion.values())
    if lanes or pb:
        print("== Motion")
        for i, cc in lanes.items():
            points = [f[f"M{i}"] for f in p.motion.values() if f[f"M{i}"] != EMPTY_MOTION]
            print(f"  M{i}: CC{cc} {display(f'MOTION_CC{i}', cc)}: {len(points)} points, "
                  f"range {min(points, default='-')}..{max(points, default='-')}")
        if pb:
            print(f"  PB: {pb} points")


def diff(args) -> int:
    """Diff A against B; if B is a folder, diff A against every .PRM in it (e.g. Default vs an export)."""
    if not args.b.is_dir():
        return diff_patterns(Pattern.read(args.a), Pattern.read(args.b))
    a, status = Pattern.read(args.a), 0
    for f in sorted(args.b.glob("*.PRM")):
        print(f"\n## {f.name}")
        status |= diff_patterns(a, Pattern.read(f))
    return status


def diff_patterns(a: Pattern, b: Pattern) -> int:
    changes = 0
    for key in [*a.header, *(k for k in b.header if k not in a.header)]:
        va, vb = a.header.get(key), b.header.get(key)
        if va != vb:
            changes += 1
            print(f"{key:24} {va!s:>7} -> {vb!s:<7} ({display(key, va, a.header)} -> {display(key, vb, b.header)})")
    for kind, ra, rb in (("STEP_NOTE", a.notes, b.notes), ("STEP_MOTION", a.motion, b.motion)):
        for i in sorted(ra.keys() | rb.keys()):
            fa, fb = ra.get(i, {}), rb.get(i, {})
            fields = [f"{k}={fa.get(k)}->{fb.get(k)}" for k in fa.keys() | fb.keys() if fa.get(k) != fb.get(k)]
            if fields:
                changes += 1
                print(f"{kind} {i}: " + " ".join(sorted(fields)))
    print(f"{changes} differing lines")
    return 1 if changes else 0


def to_csv(args) -> None:
    files = sorted(f for d in args.dirs for f in Path(d).glob("*.PRM"))
    patterns = {pattern_label(f): Pattern.read(f) for f in files}
    with open(args.output, "w", newline="") as out:
        w = csv.writer(out)
        w.writerow(["PARAMETER", "NAME", "LOCATION", "DEFAULT", *patterns])
        for key, d in PARAMS.items():
            if d["TYPE"] == "UNK" and not args.unknown:
                continue
            dflt = int(d["DEFAULT"])
            cells = [display(key, p.header[key], p.header)
                     if args.all or p.header[key] != dflt else "" for p in patterns.values()]
            w.writerow([key, d["NAME"], d["LOCATION"], display(key, dflt), *cells])
    print(f"{len(patterns)} patterns -> {args.output}")


def import_tests(args) -> None:
    for batch, files in importtests.build(Pattern.read(survey.DEFAULT_FILE)).items():
        folder = args.outdir / batch
        folder.mkdir(parents=True, exist_ok=True)
        for name, text in files.items():
            (folder / name).write_text(text)
        print(f"batch {batch}: {len(files)} files -> {folder}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="s1", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    s = sub.add_parser("survey", help="statistics over every pattern in a folder tree")
    s.add_argument("root", nargs="?", type=Path, default=survey.SAMPLES)
    s.set_defaults(func=lambda a: survey.run(a.root))

    s = sub.add_parser("show", help="decode one pattern (non-default values unless --all)")
    s.add_argument("file", type=Path)
    s.add_argument("--all", action="store_true", help="include values equal to the default")
    s.set_defaults(func=show)

    s = sub.add_parser("diff", help="line-by-line differences between two patterns, or one pattern and each file in a folder (exit 1 if any)")
    s.add_argument("a", type=Path)
    s.add_argument("b", type=Path)
    s.set_defaults(func=diff)

    s = sub.add_parser("csv", help="parameters x patterns spreadsheet of display values")
    s.add_argument("dirs", nargs="+", type=Path, help="folders of S1_PTN*.PRM files")
    s.add_argument("-o", "--output", default="patterns.csv")
    s.add_argument("--all", action="store_true", help="include values equal to the default")
    s.add_argument("--unknown", action="store_true", help="include parameters of unknown type")
    s.set_defaults(func=to_csv)

    s = sub.add_parser("import-tests", help="write the import-test files (batches A and B) into a folder")
    s.add_argument("outdir", type=Path)
    s.set_defaults(func=import_tests)

    args = parser.parse_args(argv)
    return args.func(args) or 0


if __name__ == "__main__":
    sys.exit(main())
