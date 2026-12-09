"""Test files for the import session (FORMAT.md §5 I1-I5, pairs/session3/CHECKLIST.md).

Every file goes to a bank-2 slot. Except the control, each sets TEMPO to 100 + its slot number
(2-02 shows 102.0) so the display shows which file loaded.
"""

import copy

from .prm import Pattern

NAME = "ULTIMATE BASS 03"
HEADER_LINES = 113


def two_per_field(name: str) -> list[int]:
    """The packing session 3 tested (two characters per field); the device kept only each low byte."""
    data = name.encode("ascii").ljust(22, b"\0")
    return [data[i] << 8 | data[i + 1] for i in range(0, 22, 2)]


def build(default: Pattern) -> dict[str, dict[str, str]]:
    """{"A" | "B": {filename: text}}. Batch A holds the mild tests, batch B the ones likelier to be rejected."""

    def variant(slot: int, **header) -> Pattern:
        p = copy.deepcopy(default)
        p.header["TEMPO"] = 10000 + slot * 100
        p.header.update(header)
        return p

    def lines(p: Pattern) -> list[str]:
        return p.to_text().splitlines()

    def text(ls: list[str]) -> str:
        return "\n".join(ls) + "\n"

    def prms(values) -> dict[str, int]:
        return {f"PRM{i}": v for i, v in enumerate(values, 1)}

    out_of_range = variant(5, LEVEL=200)
    out_of_range.notes[1].update(NOTE1=60, VELO1=200, LENG1=80, PROB=5)

    named = lines(variant(6))
    named.insert(HEADER_LINES, "NAME\t= 42")
    string_value = lines(variant(8))
    string_value.insert(HEADER_LINES, f"NAME\t= {NAME}")
    comment = lines(variant(9))
    comment.insert(0, f"# {NAME}")
    trailing = lines(variant(10)) + [f"NAME\t= {NAME}"]
    reversed_header = lines(variant(11))
    reversed_header[:HEADER_LINES] = reversed_header[:HEADER_LINES][::-1]
    # 2-04 still holds session 2's TEMPO_SYNC=0, DELAY_TIME=255: the export shows kept vs defaulted
    missing = [ln for ln in lines(variant(4)) if not ln.startswith(("TEMPO_SYNC\t", "DELAY_TIME\t"))]

    return {
        "A": {
            "S1_PTN2-01.PRM": default.to_text(),
            "S1_PTN2-02.PRM": variant(2, **prms([1, 127, 128, 255, 256, 32767, 32768, 65535, -1, -128, -32768])).to_text(),
            "S1_PTN2-03.PRM": variant(3, **prms(two_per_field(NAME))).to_text(),
            "S1_PTN2-05.PRM": out_of_range.to_text(),
            "S1_PTN2-06.PRM": text(named),
        },
        "B": {
            "S1_PTN2-07.PRM": variant(7, **prms([65536, 16777215, 2147483647, -2147483648, 4294967295, 100000])).to_text(),
            "S1_PTN2-08.PRM": text(string_value),
            "S1_PTN2-09.PRM": text(comment),
            "S1_PTN2-10.PRM": text(trailing),
            "S1_PTN2-11.PRM": text(reversed_header),
            "S1_PTN2-04.PRM": text(missing),
        },
    }
