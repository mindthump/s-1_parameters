# S-1 pattern file reverse-engineering

Reverse-engineering the `.PRM` pattern files of the Roland AIRA Compact S-1 "Tweak"
synthesizer ("the S-1"). A pattern = sound (preset) + sequence (notes, steps, motion/automation).
Plain text, line-oriented, bespoke format.

## Goal

Understand the format well enough to read and eventually write patterns reliably.
The CSV report from `patches.py` was a means (comparing values while listening to the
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
- The owner has already mined the manual's MIDI implementation for parameter meanings.

## Repo layout

- `FORMAT.md`: the format spec. Every claim is tagged **confirmed / likely / guess** with its evidence,
  followed by open questions and the experiments on the hardware that would settle them.
- `patch_analysis/patch_parameters.py`: `PatchParameters.param_definitions` holds per-parameter
  name, panel location, type, range and default. It's the working knowledge base. Entries typed
  `UNK` are the owner's to-do list, not oversights.
- `patch_analysis/patches.py`: folder → CSV report (uses pandas). Defaults to a folder under `samples/`.
- `samples/`: working copies of every pattern file (all are copies of originals stored elsewhere).
  `samples/S-1 Patch Default.PRM` is the init pattern. The ULTIMATE volumes carry `patch_names.json`
  beside their `BACKUP/` folders. Code must reference only paths inside this repo.
- `example_runs/`: old CSV outputs from `patches.py`, usable as regression baselines.
- `documentation/`: manual PDF, deep-dive video.
- `pairs/`: reserved for controlled hardware experiments (one change per pattern vs. Default).
  Practicality is still under discussion because of the slow import/export.

## Structural facts already established (see FORMAT.md for status)

- Every file is 689 LF-terminated ASCII lines in identical order: 113 header lines
  (`NAME\t= value`), 64 `STEP_NOTE n` lines, 512 `STEP_MOTION nn` lines.
- `STEP_MOTION` index = step×10 + substep (11–18, 21–28, …, 641–648).
- No checksum, length or count fields have been seen.
- Duplicates: 257 files, 181 distinct. 75 are byte-identical to Default (initialized slots).
  Analysis must dedupe by content hash. Don't delete files: a bank is loaded as a whole set of 64.

## Working conventions

- Python ≥3.13, managed with uv. Prefer stdlib for new analysis scripts. Keep pandas in
  `patches.py` only (declare it in `pyproject.toml` if it stays).
- Phase 1 is analysis: survey scripts, FORMAT.md updates. Editing/writing tools come later.
- How tests run is TBD. New parsing logic still gets a small assert-based check.
