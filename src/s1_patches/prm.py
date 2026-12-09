"""Read and write S-1 .PRM pattern files (layout: FORMAT.md §1)."""

from dataclasses import dataclass
from pathlib import Path

STEPS = 64
SUBSTEPS = 8  # motion slots per step
VOICES = 4
EMPTY_NOTE = -1
EMPTY_MOTION = -1
EMPTY_PB = -32768
# SUBSTEP code -> display: o = play, _ = rest, x = no such division (export session 1)
SUBSTEP_PATTERNS = ("oxxx", "ooxx", "ooox", "oooo", "oo__", "o_ox", "_o_x", "__ox", "oo_x",
                    "ooo_", "o_o_", "_o_o", "o__o", "_oo_")

Fields = dict[str, int]


@dataclass
class Pattern:
    header: dict[str, int]  # parameter -> value, in file order
    notes: dict[int, Fields]  # step 1-64 -> NOTE1 VELO1 LENG1 ... SUBSTEP PROB
    motion: dict[int, Fields]  # step*10 + substep (11..648) -> M1..M8 PB

    @classmethod
    def read(cls, path: str | Path) -> "Pattern":
        return cls.parse(Path(path).read_text())

    @classmethod
    def parse(cls, text: str) -> "Pattern":
        header, notes, motion = {}, {}, {}
        for n, line in enumerate(text.splitlines(), 1):
            key, sep, value = line.partition("\t= ")
            if not sep:
                raise ValueError(f"line {n}: expected '<KEY>\\t= <VALUE>', got {line!r}")
            if not key.startswith("STEP_"):
                header[key] = int(value)
                continue
            kind, index = key.split()
            sections = {"STEP_NOTE": notes, "STEP_MOTION": motion}
            if kind not in sections:
                raise ValueError(f"line {n}: unknown step line {kind!r}")
            sections[kind][int(index)] = {k: int(v) for k, v in (tok.split("=") for tok in value.split())}
        return cls(header, notes, motion)

    def to_text(self) -> str:
        lines = [f"{k}\t= {v}" for k, v in self.header.items()]
        for kind, rows in (("STEP_NOTE", self.notes), ("STEP_MOTION", self.motion)):
            lines += [f"{kind} {i}\t= " + " ".join(f"{k}={v}" for k, v in f.items()) for i, f in rows.items()]
        return "\n".join(lines) + "\n"

    def write(self, path: str | Path) -> None:
        Path(path).write_text(self.to_text())

    def voices(self, step: int) -> list[tuple[int, int, int]]:
        """Sounding voices of a step as (note, velocity, gate)."""
        f = self.notes[step]
        return [(f[f"NOTE{v}"], f[f"VELO{v}"], f[f"LENG{v}"])
                for v in range(1, VOICES + 1) if f[f"NOTE{v}"] != EMPTY_NOTE]


def note_name(midi: int) -> str:
    """MIDI note number -> name, Roland convention (60 = C4)."""
    return ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"][midi % 12] + str(midi // 12 - 1)


def pack_name(name: str, fields: int = 11) -> list[int]:
    """ASCII name -> 16-bit values, two characters each (high byte first), zero-padded.

    For storing a name in PRM1..11; each value stays below 32768, so it fits a signed 16-bit field.
    """
    data = name.encode("ascii")
    if len(data) > 2 * fields:
        raise ValueError(f"name longer than {2 * fields} characters: {name!r}")
    data = data.ljust(2 * fields, b"\0")
    return [data[i] << 8 | data[i + 1] for i in range(0, len(data), 2)]


def unpack_name(values: list[int]) -> str:
    return b"".join(v.to_bytes(2, "big") for v in values).rstrip(b"\0").decode("ascii")
