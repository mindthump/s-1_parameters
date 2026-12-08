# The .PRM pattern file format

Status tags: **[confirmed]** holds in every sample, or the device or manual says so directly ·
**[likely]** strong evidence, not tested on the device · **[guess]** a plausible reading only.
Evidence comes from `s1 survey` (src/s1_patches/survey.py) (output in `example_runs/survey.txt`) over 180 distinct
non-Default patterns, plus the manual (`documentation/`). Per-parameter names, panel locations, value
lists and defaults are in `PARAMS` in `src/s1_patches/params.py`. This file covers structure,
encodings and evidence.

## 1. File layout

- **[confirmed]** ASCII, LF line endings, a trailing newline, exactly 689 lines in a fixed order:

  | Lines | Count | Section |
  |---|---|---|
  | 1–113 | 113 | Header: pattern, sound and FX parameters, `LENG` … `PRM11` |
  | 114–177 | 64 | `STEP_NOTE 1` … `STEP_NOTE 64` |
  | 178–689 | 512 | `STEP_MOTION 11` … `STEP_MOTION 648` |

- **[confirmed]** Line grammar: `<KEY>\t= <VALUE>`, a tab before `=` and one space after it. For step
  lines, KEY is `STEP_NOTE <n>` or `STEP_MOTION <nn>` (a space before the index), and VALUE is
  space-separated `FIELD=int` tokens. Every value in the corpus is a decimal integer, possibly negative.
- **[likely]** No checksum, length or count field. Nothing varies except the values.
- **[guess]** Data persists beyond the pattern's last step (`LENG`). 3 patterns have notes after
  `LENG`, probably left over from shortening the pattern on the device.
- Unknown: whether the device needs every line, needs this order, or tolerates extra lines
  (see the import experiments below).

## 2. Header

Mostly covered by `PARAMS`. Findings from the survey:

- **[confirmed]** `TEMPO` = BPM × 100 (4000–21200 seen).
- **[likely]** `LFO_RATE` depends on `LFO_SYNC`. Sync=1 means it's a position in the note-value list
  (0–25 seen; the list has 31 entries). Sync=0 means a free rate from 0 to 255.
- **[confirmed]** `TEMPO_SYNC` is the delay's sync switch (`d.Syn`), not a global tempo setting (export session 1 (`pairs/session1/`)).
- **[likely]** `DELAY_TIME` is used only when `TEMPO_SYNC`=0. It stays at 174 in all 170 synced
  patterns. `DELAY_TEMPO` keeps its value while unsynced. The file range is 0–255, roughly linear to
  the display's 1–740 ms: default 174 shows 500 ms (174 × 740/255 ≈ 505), and 255 was saved at
  740 ms. The minimum still needs a clean reading (slot 3-12 was noted as minimum but stored 255).
- **[confirmed]** `OSC_DRAW_P1..P8`: each is a 16-bit value holding two signed bytes, one per pad: low byte
  = odd pad, high byte = even pad, so P1 = pads 1/2 and P8 = pads 15/16 (export session 1 (`pairs/session1/`): Default reads
  −100, −75 … −75 on the device; setting pads 1, 2, 16 changed exactly those bytes). Observed bytes stay within ±100: `25700`=0x6464 → (+100,+100),
  `40092`=0x9C9C → (−100,−100). 29 patterns use the all-±100 "square" drawing.
- **[likely]** `OSC_CHOP_COMB` and `OSC_DRAW_MULT` both display as (N+1)/8 rounded to 0.1 (1.0–32.0).
  COMB readings raw → display (from the old `comb.py`): 7→1.0, 22→2.9, 49→6.2, 59→7.5, 135→17.0,
  246→30.9, 255→32.0. All seven match.
- **[confirmed]** `OSC_CHOP_PWM/SAW/SUB/NOISE`: a 16-bit mask, bit 0 = pad 1, bit 15 = pad 16
  (65535 = all on; export session 1 (`pairs/session1/`)).
- **[confirmed]** `RISER_SHAPE` = display − 100: the file range is −100..0 for the manual's 0–100
  (0 = saw, 100 = square). Display 0 stored −100; the default 0 displays 100 (export session 1 (`pairs/session1/`)). The corpus
  (−80..0) fits.
- **[confirmed]** `FINE_TUNE` runs 0–255, centre 128. `RISER_MODE` 1 = `SynC`. `ASSIGN_MODE` 3 = Chord;
  the chord voice switches and key shifts are stored as set (export session 1 (`pairs/session1/`)).
- **[confirmed]** The slot number isn't in the file: a pattern copied with COPY is byte-identical to
  its source (export session 1 (`pairs/session1/`)). Init and a factory reset both give exactly the Default file.
- **[likely]** `MOTION_CC1..8` = the MIDI CC number recorded in motion lane n, or −1 if unassigned
  (74 cutoff, 71 resonance, 1 mod and so on, per the MIDI implementation). See §4.
- **[confirmed]** Never changed from the default in any sample: `PRM1..11`, `OSC_CHOP_TYPE`,
  `OSC_CHOP_COMB_TYPE`, `RISER_SW`, `RISER_CTRL`, `RISER_BEAT`, `DM_ASSIGN_TAP`, `DM_ASSIGN_FF`,
  `DELAY_SW`. Session 1 ruled out these sources (export session 1 (`pairs/session1/`)):
  - `PRM1..11` aren't the global menu items: master probability, note priority, delay level mode and
    the global delay/reverb switch are system settings and leave the pattern unchanged.
  - The OSC CHOP and DELAY menus have no hidden items (delay lists d.Syn, tiME, LEv, Fdbk, Lo.Ct,
    Hi.Ct), so `OSC_CHOP_TYPE`, `OSC_CHOP_COMB_TYPE` and `DELAY_SW` aren't set there.
  - `RISER_SW/CTRL/BEAT` don't record the riser's live state ([NOISE] at r.50 left them unchanged),
    as the manual says.
- **[guess]** The `*_SW` suffix means an on/off switch. `DM_*` = D-MOTION (gyro sensor) assignments:
  X = roll, Y = pitch. TAP and FF may be further D-MOTION gestures.

## 3. STEP_NOTE lines

`STEP_NOTE <step>\t= NOTE1= VELO1= LENG1= NOTE2= VELO2= LENG2= NOTE3= … LENG4= SUBSTEP= PROB=`

- **[confirmed]** `<step>` runs 1–64. There are 4 voices (`n` = 1–4) per step, for chords.
- **[confirmed]** An empty voice is `NOTEn=-1 VELOn=0 LENGn=0`. That held without exception.
- **[confirmed]** `NOTEn` = MIDI note number, 60 = C4 (12–113 seen; step input enters 72 = C5).
  `VELOn` = velocity as displayed, 1–127. `LENGn` = gate as displayed, 1–100. Step input enters
  velocity 100, gate 80 (export session 1 (`pairs/session1/`)).
- **[confirmed]** A tie = gate 100 plus the same note in the next step. A tie made with [HOLD] stores
  exactly that, with the second step at gate 90 (80 when entered by hand). Gate 100 into a different
  note sounds as two separate notes in Poly mode: no slide (export session 1 (`pairs/session1/`)). 5084 corpus voices follow the same
  note at gate 100.
- **[guess]** `LENGn=0` on a sounding voice (136 cases, outside the manual's range): 121 of them follow
  the same note at gate 100, so it's probably tie-related. Meaning unknown.
- **[confirmed]** Voices usually fill from 1 upward, but 20 steps have gaps (e.g. voice 1 empty, voice 2 set).
- **[confirmed]** `PROB` = displayed probability ÷ 10, 0–10. The device steps in 10s from 0 to 100%,
  although the manual says 1–100. 10 = 100% is the default on every empty step (export session 1 (`pairs/session1/`)).
- **[confirmed]** `SUBSTEP` is an index (0–13) into the device's list of step divisions, not a bit mask
  (export session 1 (`pairs/session1/`)). Display: `o` = play, `_` = rest, blank (`x` here) = no such division.

  | Code | Display | Code | Display | Code | Display |
  |---|---|---|---|---|---|
  | 0 | `oxxx` (off) | 5 | `o_ox` | 10 | `o_o_` |
  | 1 | `ooxx` | 6 | `_o_x` | 11 | `_o_o` |
  | 2 | `ooox` | 7 | `__ox` | 12 | `o__o` |
  | 3 | `oooo` | 8 | `oo_x` | 13 | `_oo_` |
  | 4 | `oo__` | 9 | `ooo_` | | |

  So the step divides into 1, 2, 3 or 4 parts. The corpus uses 1, 2 and 9.

## 4. STEP_MOTION lines

`STEP_MOTION <nn>\t= M1= M2= M3= M4= M5= M6= M7= M8= PB=`

- **[confirmed]** `<nn>` = step × 10 + substep, with step 1–64 and substep 1–8, so 8 motion slots per step.
  All 8 substeps carry data about equally.
- **[confirmed]** A lane has data exactly when its `MOTION_CCn` is set: 63 pattern×lane pairs with both,
  1377 with neither, 0 mismatches. Lanes are assigned in the order the knobs are first turned; all 8
  can be used, and a 9th knob shows `FULL` (export session 1 (`pairs/session1/`)). This corpus uses at most 5.
- **[confirmed]** `Mn` = value of CC `MOTION_CCn`, 0–127, i.e. half the knob's 0–255 display: display
  0 / 127 / 255 stored 0 / 63 / 127 (export session 1 (`pairs/session1/`)). Empty = −1.
- **[likely]** `PB` = signed 14-bit pitch bend, −8192..8191. Empty = −32768.
- **[confirmed]** No motion data appears beyond `LENG`.

## 5. Open questions and experiments on the device

The first session's slot-by-slot plan is in `pairs/session1/CHECKLIST.md`.

Export-only experiments are cheap. Initialize the slots, make one change per slot on the device,
export once, and diff each file against Default. Up to 63 questions per export.

| # | Question | Slot setup on the device |
|---|---|---|
Session 1 (2026-12-07) settled E2–E4, E6, E7 and E9 and most of E1 and E5; results are in §2–§4.
Still open:

| # | Question | Slot setup on the device |
|---|---|---|
| E1 | What is `LENGn=0` on a sounding voice? Does gate 100 slide in Mono mode? | Mono + portamento, gate 100 into a different note; look for a device action that stores gate 0 |
| E5 | `OSC_CHOP_TYPE`, `OSC_CHOP_COMB_TYPE`, `RISER_SW/CTRL/BEAT`, `DM_ASSIGN_TAP/FF`, `DELAY_SW` | Not in their menus; try the remaining D-MOTION items and shortcut button combinations |
| E8 | `PRM1..11` | Not the global menu items. Unknown |
| E10 | `DELAY_TIME` minimum | d.Syn OFF, tiME to minimum (redo of slot 3-12) |
| E11 | Synced `LFO_RATE` list length | LFO.S On, the LFO section's RATE knob to maximum (redo of 3-11, which turned the OSC mod depth) |

Import experiments need a full round trip, so batch them all into one session:

| # | Question | Files to load |
|---|---|---|
| I1 | Is line order significant? | A pattern with header lines shuffled |
| I2 | Are missing lines defaulted or rejected? | A pattern with header lines removed |
| I3 | Are extra lines tolerated? (Needed for storing names.) | `NAME\t= …` added; a `#` comment line added |
| I4 | Out-of-range values | `LEVEL=200`, `PROB=50` |
| I5 | Round trip | An unmodified export re-imported, then exported again; diff the files |
