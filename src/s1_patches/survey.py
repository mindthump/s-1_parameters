"""Survey every .PRM under a folder: structure, per-field value stats, cross-line relationships.

Duplicates (by content hash) and Default-identical files are counted once / skipped.
"""

import hashlib
from collections import Counter, defaultdict
from pathlib import Path

from .params import PARAMS
from .prm import EMPTY_MOTION, EMPTY_PB, EMPTY_NOTE, Pattern

REPO = Path(__file__).resolve().parents[2]
SAMPLES = REPO / "samples"
DEFAULT_FILE = SAMPLES / "S-1 Patch Default.PRM"

CONDITIONAL = [("LFO_RATE", "LFO_SYNC"), ("DELAY_TIME", "TEMPO_SYNC"), ("DELAY_TEMPO", "TEMPO_SYNC"),
               ("VCO_PULSE_WIDTH", "VCO_PWM_SOURCE"), ("VCO_MOD_DEPTH", "VCO_PWM_SOURCE"),
               ("DELAY_SW", "TEMPO_SYNC"), ("OSC_DRAW_MULT", "OSC_DRAW_SW"),
               ("OSC_CHOP_COMB", "OSC_CHOP_TYPE"), ("RISER_SW", "RISER_MODE")]


def distinct_patterns(root: Path) -> tuple[list[Path], dict[str, list[Path]], dict[Path, Pattern]]:
    """All .PRM files, files grouped by content hash, and one parsed Pattern per non-Default content."""
    files = sorted(root.rglob("*.PRM"))
    groups = defaultdict(list)
    for f in files:
        groups[hashlib.md5(f.read_bytes()).hexdigest()].append(f)
    default_hash = hashlib.md5(DEFAULT_FILE.read_bytes()).hexdigest()
    patterns = {g[0].relative_to(root): Pattern.read(g[0]) for h, g in groups.items() if h != default_hash}
    return files, groups, patterns


def stats(values) -> str:
    c = Counter(values)
    if not c:
        return "(no values)"
    top = ", ".join(f"{v}×{n}" for v, n in c.most_common(6))
    return f"n={len(values):<6} distinct={len(c):<4} min={min(c):<7} max={max(c):<7} top: {top}"


def in_definition(key: str, value: int) -> bool:
    d = PARAMS.get(key)
    if d is None:
        return False
    if "VALUES" in d:
        return str(value) in d["VALUES"]
    if "RANGE" in d:
        return d["RANGE"][0] <= value <= d["RANGE"][1]
    return True


def rule(title: str) -> None:
    print("\n" + "=" * 78 + f"\n{title}\n" + "=" * 78)


def run(root: Path = SAMPLES) -> None:
    default = Pattern.read(DEFAULT_FILE)
    files, groups, patterns = distinct_patterns(root)
    layout = (list(default.header), list(default.notes), list(default.motion))

    rule("FILES")
    n_default = sum(len(g) for g in groups.values() if Pattern.read(g[0]) == default)
    print(f"{len(files)} files, {len(groups)} distinct; {n_default} identical to Default; "
          f"{len(patterns)} distinct non-Default patterns analysed below.")
    for g in groups.values():
        if len(g) > 1 and Pattern.read(g[0]) != default:
            print("  duplicate set: " + " == ".join(str(p.relative_to(root)) for p in g))
    odd = [n for n, p in patterns.items() if (list(p.header), list(p.notes), list(p.motion)) != layout]
    print(f"Files whose line keys/order differ from Default: {len(odd)} {odd[:5]}")

    rule("HEADER PARAMETERS (default value, then stats over patterns)")
    for key, dflt in default.header.items():
        vals = [p.header[key] for p in patterns.values()]
        changed = sum(v != dflt for v in vals)
        bad = sorted({v for v in vals if not in_definition(key, v)})
        flag = f"  OUTSIDE DEF: {bad[:10]}" if bad else ""
        const = "  CONSTANT" if len(set(vals)) == 1 else ""
        typ = PARAMS.get(key, {}).get("TYPE", "-")
        print(f"{key:24} {typ:8} def={dflt:<6} changed={changed:<4} {stats(vals)}{const}{flag}")

    rule("CONDITIONAL VALUES")
    for key, cond in CONDITIONAL:
        by = defaultdict(list)
        for p in patterns.values():
            by[p.header[cond]].append(p.header[key])
        for cv in sorted(by):
            print(f"{key:16} when {cond}={cv:<3} {stats(by[cv])}")

    rule("STEP_NOTE")
    field_vals = defaultdict(list)
    inactive_nonzero = gaps = beyond_leng = total_active = 0
    voices_per_step, last_vs_leng = Counter(), Counter()
    sub = {True: Counter(), False: Counter()}
    prob = {True: Counter(), False: Counter()}
    for p in patterns.values():
        leng, last_active = p.header["LENG"], 0
        for step, f in p.notes.items():
            active = [v for v in range(1, 5) if f[f"NOTE{v}"] != EMPTY_NOTE]
            voices_per_step[len(active)] += 1
            gaps += active != list(range(1, len(active) + 1))
            for v in range(1, 5):
                if f[f"NOTE{v}"] == EMPTY_NOTE:
                    inactive_nonzero += (f[f"VELO{v}"], f[f"LENG{v}"]) != (0, 0)
                else:
                    for fld in ("NOTE", "VELO", "LENG"):
                        field_vals[fld].append(f[f"{fld}{v}"])
            sub[bool(active)][f["SUBSTEP"]] += 1
            prob[bool(active)][f["PROB"]] += 1
            if active:
                total_active += 1
                last_active = step
                beyond_leng += step > leng
        last_vs_leng["last == LENG" if last_active == leng else
                     "last < LENG" if last_active < leng else "last > LENG"] += 1
    for fld in ("NOTE", "VELO", "LENG"):
        print(f"{fld + 'n (active voices)':24} {stats(field_vals[fld])}")
    print(f"Voices per step:         {dict(sorted(voices_per_step.items()))}")
    print(f"Steps with voice gaps (e.g. NOTE1=-1, NOTE2 set): {gaps}")
    print(f"Inactive voices with VELO/LENG != 0: {inactive_nonzero}")
    for label, counters in (("SUBSTEP", sub), ("PROB", prob)):
        print(f"{label} on active steps: {dict(sorted(counters[True].items()))}")
        print(f"{label} on empty steps:  {dict(sorted(counters[False].items()))}")
    print(f"Active steps beyond header LENG: {beyond_leng} of {total_active}")
    print(f"Last active step vs LENG (per pattern): {dict(last_vs_leng)}")

    rule("STEP_MOTION")
    lane_vals = defaultdict(list)
    sub_used, lane_vs_cc = Counter(), Counter()
    motion_beyond_leng = 0
    for p in patterns.values():
        used = set()
        for idx, f in p.motion.items():
            step, substep = divmod(idx, 10)
            row_used = False
            for lane in range(1, 9):
                if f[f"M{lane}"] != EMPTY_MOTION:
                    lane_vals[f"M{lane}"].append(f[f"M{lane}"])
                    used.add(lane)
                    row_used = True
            if f["PB"] != EMPTY_PB:
                lane_vals["PB"].append(f["PB"])
                row_used = True
            if row_used:
                sub_used[substep] += 1
                motion_beyond_leng += step > p.header["LENG"]
        for lane in range(1, 9):
            lane_vs_cc[(lane in used, p.header[f"MOTION_CC{lane}"] != -1)] += 1
    for lane in [f"M{i}" for i in range(1, 9)] + ["PB"]:
        print(f"{lane:4} {stats(lane_vals[lane])}")
    print(f"Motion rows with data, by substep 1-8: {dict(sorted(sub_used.items()))}")
    print(f"Motion rows with data beyond header LENG: {motion_beyond_leng}")
    print("Lane has data vs MOTION_CCn assigned (count of pattern×lane):")
    for (has, cc), n in sorted(lane_vs_cc.items()):
        print(f"  data={has!s:5} CC assigned={cc!s:5} : {n}")
    cc_vals = [p.header[f"MOTION_CC{i}"] for p in patterns.values() for i in range(1, 9)]
    print(f"MOTION_CCn values (all lanes): {stats(cc_vals)}")
