"""Survey every .PRM under samples/: structure, per-field value stats, cross-line relationships.

Stdlib only. Duplicates (by content hash) are counted once. Prints a plain-text report.
Usage: python survey.py [samples_dir] > report.txt
"""

import hashlib
import sys
from collections import Counter, defaultdict
from pathlib import Path

from patch_parameters import PatchParameters

REPO = Path(__file__).resolve().parent.parent
DEFAULT_FILE = REPO / "samples" / "S-1 Patch Default.PRM"
DEFS = PatchParameters.param_definitions
EMPTY_MOTION, EMPTY_PB = -1, -32768


def parse(path: Path):
    """Return (header dict, notes {step: fields}, motion {index: fields}, key order list)."""
    header, notes, motion, order = {}, {}, {}, []
    for line in path.read_text().splitlines():
        key, sep, value = line.partition("\t= ")
        if not sep:
            raise ValueError(f"{path}: unexpected line {line!r}")
        order.append(key)
        if key.startswith("STEP_"):
            kind, idx = key.split()
            fields = {k: int(v) for k, v in (tok.split("=") for tok in value.split())}
            (notes if kind == "STEP_NOTE" else motion)[int(idx)] = fields
        else:
            header[key] = int(value)
    return header, notes, motion, order


def stats(values) -> str:
    c = Counter(values)
    if not c:
        return "(no values)"
    top = ", ".join(f"{v}×{n}" for v, n in c.most_common(6))
    return f"n={len(values):<6} distinct={len(c):<4} min={min(c):<7} max={max(c):<7} top: {top}"


def in_definition(key, value) -> bool:
    d = DEFS.get(key)
    if d is None:
        return False
    if "VALUES" in d:
        return str(value) in d["VALUES"]
    if "RANGE" in d:
        return d["RANGE"][0] <= value <= d["RANGE"][1]
    return True


def main():
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else REPO / "samples"

    # Self-check on the known baseline before trusting the parser on everything else.
    d_header, d_notes, d_motion, d_order = parse(DEFAULT_FILE)
    assert (len(d_header), len(d_notes), len(d_motion)) == (113, 64, 512)
    assert sorted(d_motion) == [s * 10 + sub for s in range(1, 65) for sub in range(1, 9)]

    files = sorted(root.rglob("*.PRM"))
    groups = defaultdict(list)
    for f in files:
        groups[hashlib.md5(f.read_bytes()).hexdigest()].append(f)
    default_hash = hashlib.md5(DEFAULT_FILE.read_bytes()).hexdigest()
    patterns = {g[0].relative_to(root): parse(g[0]) for h, g in groups.items() if h != default_hash}

    out = print
    out("=" * 78, "\nFILES\n" + "=" * 78)
    out(f"{len(files)} files, {len(groups)} distinct; {len(groups[default_hash])} identical to Default; "
        f"{len(patterns)} distinct non-Default patterns analysed below.")
    for g in groups.values():
        if len(g) > 1 and g[0] != groups[default_hash][0]:
            out("  duplicate set: " + " == ".join(str(p.relative_to(root)) for p in g))
    odd_order = [p for p, (_, _, _, o) in patterns.items() if o != d_order]
    out(f"Files whose line keys/order differ from Default: {len(odd_order)} {odd_order[:5]}")

    # ---- header parameters
    out("\n" + "=" * 78, "\nHEADER PARAMETERS (default value, then stats over patterns)\n" + "=" * 78)
    for key in d_order[:113]:
        vals = [h[key] for h, _, _, _ in patterns.values()]
        changed = sum(v != d_header[key] for v in vals)
        bad = sorted({v for v in vals if not in_definition(key, v)})
        flag = f"  OUTSIDE DEF: {bad[:10]}" if bad else ""
        typ = DEFS.get(key, {}).get("TYPE", "-")
        const = "  CONSTANT" if len(set(vals)) == 1 else ""
        out(f"{key:24} {typ:8} def={d_header[key]:<6} changed={changed:<4} {stats(vals)}{const}{flag}")

    # ---- dependent pairs worth eyeballing
    out("\n" + "=" * 78, "\nCONDITIONAL VALUES\n" + "=" * 78)
    for key, cond in [("LFO_RATE", "LFO_SYNC"), ("DELAY_TIME", "TEMPO_SYNC"), ("DELAY_TEMPO", "TEMPO_SYNC"),
                      ("VCO_PULSE_WIDTH", "VCO_PWM_SOURCE"), ("VCO_MOD_DEPTH", "VCO_PWM_SOURCE"),
                      ("DELAY_SW", "TEMPO_SYNC"), ("OSC_DRAW_MULT", "OSC_DRAW_SW"),
                      ("OSC_CHOP_COMB", "OSC_CHOP_TYPE"), ("RISER_SW", "RISER_MODE")]:
        by = defaultdict(list)
        for h, _, _, _ in patterns.values():
            by[h[cond]].append(h[key])
        for cv in sorted(by):
            out(f"{key:16} when {cond}={cv:<3} {stats(by[cv])}")

    # ---- STEP_NOTE
    out("\n" + "=" * 78, "\nSTEP_NOTE\n" + "=" * 78)
    field_vals = defaultdict(list)
    inactive_nonzero = gap_voices = beyond_leng = total_active = 0
    voices_per_step = Counter()
    substep_active, prob_active = Counter(), Counter()
    substep_idle, prob_idle = Counter(), Counter()
    last_vs_leng = Counter()
    for name, (h, notes, _, _) in patterns.items():
        last_active = 0
        for step, f in notes.items():
            active = [v for v in range(1, 5) if f[f"NOTE{v}"] != -1]
            voices_per_step[len(active)] += 1
            if active != list(range(1, len(active) + 1)):
                gap_voices += 1
            for v in range(1, 5):
                if f[f"NOTE{v}"] == -1:
                    inactive_nonzero += (f[f"VELO{v}"], f[f"LENG{v}"]) != (0, 0)
                else:
                    for fld in ("NOTE", "VELO", "LENG"):
                        field_vals[fld].append(f[f"{fld}{v}"])
            if active:
                total_active += 1
                last_active = step
                beyond_leng += step > h["LENG"]
                substep_active[f["SUBSTEP"]] += 1
                prob_active[f["PROB"]] += 1
            else:
                substep_idle[f["SUBSTEP"]] += 1
                prob_idle[f["PROB"]] += 1
        last_vs_leng["last == LENG" if last_active == h["LENG"] else
                     "last < LENG" if last_active < h["LENG"] else "last > LENG"] += 1
    for fld in ("NOTE", "VELO", "LENG"):
        out(f"{fld + 'n (active voices)':24} {stats(field_vals[fld])}")
    out(f"Voices per step:         {dict(sorted(voices_per_step.items()))}")
    out(f"Steps with voice gaps (e.g. NOTE1=-1, NOTE2 set): {gap_voices}")
    out(f"Inactive voices with VELO/LENG != 0: {inactive_nonzero}")
    out(f"SUBSTEP on active steps: {dict(sorted(substep_active.items()))}")
    out(f"SUBSTEP on empty steps:  {dict(sorted(substep_idle.items()))}")
    out(f"PROB on active steps:    {dict(sorted(prob_active.items()))}")
    out(f"PROB on empty steps:     {dict(sorted(prob_idle.items()))}")
    out(f"Active steps beyond header LENG: {beyond_leng} of {total_active}")
    out(f"Last active step vs LENG (per pattern): {dict(last_vs_leng)}")

    # ---- STEP_MOTION
    out("\n" + "=" * 78, "\nSTEP_MOTION\n" + "=" * 78)
    lane_vals = defaultdict(list)
    sub_used = Counter()
    lane_vs_cc = Counter()
    motion_beyond_leng = 0
    for name, (h, _, motion, _) in patterns.items():
        used = set()
        for idx, f in motion.items():
            step, sub = divmod(idx, 10)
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
                sub_used[sub] += 1
                motion_beyond_leng += step > h["LENG"]
        for lane in range(1, 9):
            lane_vs_cc[(lane in used, h[f"MOTION_CC{lane}"] != -1)] += 1
    for lane in [f"M{i}" for i in range(1, 9)] + ["PB"]:
        out(f"{lane:4} {stats(lane_vals[lane])}")
    out(f"Motion rows with data, by substep 1-8: {dict(sorted(sub_used.items()))}")
    out(f"Motion rows with data beyond header LENG: {motion_beyond_leng}")
    out("Lane has data vs MOTION_CCn assigned (count of pattern×lane):")
    for (has, cc), n in sorted(lane_vs_cc.items()):
        out(f"  data={has!s:5} CC assigned={cc!s:5} : {n}")
    cc_vals = [h[f"MOTION_CC{i}"] for h, _, _, _ in patterns.values() for i in range(1, 9)]
    out(f"MOTION_CCn values (all lanes): {stats(cc_vals)}")


if __name__ == "__main__":
    main()
