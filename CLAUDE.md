# S-1 pattern file reverse-engineering

Reverse-engineering the `.PRM` pattern files of the Roland AIRA Compact S-1 "Tweak"
synthesizer ("the S-1"). A pattern = sound (preset) + sequence (notes, steps, motion/automation).
Plain text, line-oriented, bespoke format.

## Goal

Understand the format well enough to read and eventually write patterns reliably.
The CSV report (`s1 csv`) was a means (comparing values while listening to the
sounds), not the end product.

## Device facts

- 4 banks × 16 patterns. File name `S1_PTN<bank>-<nn>.PRM` (e.g. `S1_PTN1-01.PRM`) sets the slot.
- Import/export is a whole directory at a time: dump to internal storage, mount as a drive on
  macOS, copy, reload. It takes minutes, so experiments on the hardware must be batched and
  planned carefully (one change per slot, up to 64 per round trip).
- Factory patterns live in ROM and come back on "Factory Reset". The factory set is small;
  the other slots are initialized (identical to Default).
- The ULTIMATE volumes and the Ambient set are purchased packs. Some of the owner's own patterns
  may be mixed in. `patch_names.json` was typed from the packs' spec sheets. Many patterns have no name.
- Wish: carry the pattern name inside the .PRM file. Whether the device tolerates an extra or
  unknown line is an open question (an import test).
- The owner's unit runs system program 1.02 (checked 2026-12-07: hold [STEP] at power-on), the latest
  release, matching `documentation/`'s manual. Settings missing from the manual are undocumented.
- The owner has already mined the manual's MIDI implementation for parameter meanings.
- To read a stored value without changing it (manual p.70, "Value displayed only"): hold [STEP] or [PATTERN]
  and turn the knob; for a [SHIFT]-layer parameter, hold [PATTERN] + [STEP] and turn the knob.
- Display codes are 7-segment spellings; the manual's text extraction renders the "M" glyph as "N"
  and its "W" glyph (an upside-down A) as "ľ" (`M.Prb` = Master Probability, `rS.Md` = Riser Mode, `CoMb`, `tiME`, `LoW`). Write them with M and W.

## Repo layout

- `FORMAT.md`: the format spec. Every claim is tagged **confirmed / likely / guess** with its evidence,
  followed by open questions and the experiments on the hardware that would settle them.
- `src/s1_patches/` (package, `pyproject.toml` at the root, uv-managed):
  - `prm.py`: `Pattern` reads and writes .PRM files (header dict, notes, motion). Every sample
    round-trips byte-exact; keep it that way.
  - `params.py`: `PARAMS` holds per-parameter name, panel location, type, range, default and MIDI CC.
    It's the working knowledge base. Entries typed `UNK` are the owner's to-do list, not oversights.
    `display()` decodes values (context-aware, e.g. `LFO_RATE` vs `LFO_SYNC`).
  - `survey.py`: corpus statistics. `cli.py`: the `s1` command (`survey`, `show`, `diff`, `csv`).
- `tests/`: pytest. Sample-based tests skip when `samples/` is absent.
- `SOUND_GUIDE.md`: what each parameter does musically, with CC numbers and recipes.
- `samples/`: working copies of every pattern file (all are copies of originals stored elsewhere).
  `samples/S-1 Patch Default.PRM` is the init pattern. The ULTIMATE volumes carry `patch_names.json`
  beside their `BACKUP/` folders. Code must reference only paths inside this repo.
- `example_runs/`: `survey.txt` (tracked baseline of `s1 survey`) and old CSV reports (untracked).
- `documentation/`: manual PDF, deep-dive video.
- `pairs/`: exports from controlled experiments on the device (one change per slot vs. Default, see
  FORMAT.md §5). Compare with `s1 diff`. Local only for now.

## Structural facts already established (see FORMAT.md for status)

- Every file is 689 LF-terminated ASCII lines in identical order: 113 header lines
  (`NAME\t= value`), 64 `STEP_NOTE n` lines, 512 `STEP_MOTION nn` lines.
- `STEP_MOTION` index = step×10 + substep (11–18, 21–28, …, 641–648).
- No checksum, length or count fields have been seen.
- Duplicates: 257 files, 181 distinct. 75 are byte-identical to Default (initialized slots).
  Analysis must dedupe by content hash. Don't delete files: a bank is loaded as a whole set of 64.

## Working conventions

- Python ≥3.13, uv. Stdlib only at runtime; pytest is the one dev dependency.
- Run: `uv run s1 <command>`; test: `uv run pytest`. Add a test with any new parsing or decoding logic.
- Phase 1 is analysis: survey scripts, FORMAT.md updates. Editing/writing tools come later.
