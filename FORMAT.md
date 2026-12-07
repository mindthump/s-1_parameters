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
- **[likely]** `DELAY_TIME` is used only when `TEMPO_SYNC`=0. It stays at 174 in all 170 synced
  patterns. `DELAY_TEMPO` keeps its value while unsynced. `DELAY_TIME=0` occurs once, below the
  defined minimum of 1.
- **[confirmed]** `OSC_DRAW_P1..P8`: each is a 16-bit value holding two signed bytes, one per pad. The pad
  order is as in `integer_to_twos_complement`, not re-verified. Observed bytes stay within ±100: `25700`=0x6464 → (+100,+100),
  `40092`=0x9C9C → (−100,−100). 29 patterns use the all-±100 "square" drawing.
- **[likely]** `OSC_CHOP_COMB` and `OSC_DRAW_MULT` both display as (N+1)/8 rounded to 0.1 (1.0–32.0).
  COMB readings raw → display (from the old `comb.py`): 7→1.0, 22→2.9, 49→6.2, 59→7.5, 135→17.0,
  246→30.9, 255→32.0. All seven match.
- **[likely]** `OSC_CHOP_PWM/SAW/SUB/NOISE`: a 16-bit mask, bit 0 = pad 1 (65535 = all on).
- **[confirmed]** `RISER_SHAPE` can be negative (−80, −50, −10 seen), although the manual gives a range of 0–100
  (0 = saw, 100 = square). **[guess]** The firmware range is −100..100.
- **[likely]** `MOTION_CC1..8` = the MIDI CC number recorded in motion lane n, or −1 if unassigned
  (74 cutoff, 71 resonance, 1 mod and so on, per the MIDI implementation). See §4.
- **[confirmed]** Never changed from the default in any sample, so only a device experiment can explain them:
  `PRM1..11`, `MOTION_CC6..8`, `OSC_CHOP_TYPE`, `OSC_CHOP_COMB_TYPE`, `RISER_SW`, `RISER_CTRL`,
  `RISER_BEAT`, `DM_ASSIGN_TAP`, `DM_ASSIGN_FF`, `DELAY_SW`, `CHORD_VOICE2_SW`, `CHORD_VOICE4_SW`
  (`CHORD_VOICE3_SW` changed once).
- **[guess]** The `*_SW` suffix means an on/off switch. `DM_*` = D-MOTION (gyro sensor) assignments:
  X = roll, Y = pitch. TAP and FF may be further D-MOTION gestures.

## 3. STEP_NOTE lines

`STEP_NOTE <step>\t= NOTE1= VELO1= LENG1= NOTE2= VELO2= LENG2= NOTE3= … LENG4= SUBSTEP= PROB=`

- **[confirmed]** `<step>` runs 1–64. There are 4 voices (`n` = 1–4) per step, for chords.
- **[confirmed]** An empty voice is `NOTEn=-1 VELOn=0 LENGn=0`. That held without exception.
- **[likely]** `NOTEn` = MIDI note number (12–113 seen). `VELOn` = velocity, 1–127 per the manual
  (32–127 seen).
- **[likely]** `LENGn` = gate time in percent, 1–100 per the manual. A tie = gate 100 plus the same note
  in the next step (manual). 5084 voices follow the same note at gate 100.
- **[guess]** `LENGn=0` on a sounding voice (136 cases, outside the manual's range): 121 of them follow
  the same note at gate 100, so it's probably tie-related. Meaning unknown.
- **[confirmed]** Voices usually fill from 1 upward, but 20 steps have gaps (e.g. voice 1 empty, voice 2 set).
- **[likely]** `PROB` = probability in tens: 10 = 100%, the default on every empty step. 2, 3, 4 and 5 are
  seen. The manual says the range is 1–100, so either the device steps in 10s, or the file stores a
  coarser value. Test it.
- **[likely]** `SUBSTEP` splits the step into 3 parts, each played or silent (manual: "ooÈ" = parts 1–2
  played). 0 everywhere except values 1, 2 and 9 (15 steps). **[guess]** 0 = off (no split), with the
  other values an index into the device's pattern list rather than a 3-bit mask (9 > 7).

## 4. STEP_MOTION lines

`STEP_MOTION <nn>\t= M1= M2= M3= M4= M5= M6= M7= M8= PB=`

- **[confirmed]** `<nn>` = step × 10 + substep, with step 1–64 and substep 1–8, so 8 motion slots per step.
  All 8 substeps carry data about equally.
- **[confirmed]** A lane has data exactly when its `MOTION_CCn` is set: 63 pattern×lane pairs with both,
  1377 with neither, 0 mismatches. Lanes fill in order. The manual allows up to 8 parameters plus pitch
  bend; this corpus uses at most 5.
- **[likely]** `Mn` = value of CC `MOTION_CCn`, 0–127. Empty = −1.
- **[likely]** `PB` = signed 14-bit pitch bend, −8192..8191. Empty = −32768.
- **[confirmed]** No motion data appears beyond `LENG`.

## 5. Open questions and experiments on the device

The first session's slot-by-slot plan is in `pairs/session1/CHECKLIST.md`.

Export-only experiments are cheap. Initialize the slots, make one change per slot on the device,
export once, and diff each file against Default. Up to 63 questions per export.

| # | Question | Slot setup on the device |
|---|---|---|
| E1 | How are ties stored; what is `LENGn=0`? | Two steps, same note, tie via [HOLD]; another with gate 100 and no tie |
| E2 | `SUBSTEP` encoding | One step per substep option (cycle all of them) |
| E3 | `PROB` scale | Prob 55, 99 and 1 on three steps |
| E4 | Gate scale | Gate 1, 50, 99 |
| E5 | Unchanged `UNK` header items | One slot per menu item: chord voice switches, riser switch/ctrl/beat, D-MOTION tap/FF, chop type, comb type |
| E6 | `MOTION_CC6..8` | Record motion on 8 parameters in one pattern |
| E7 | `DELAY_SW` vs `TEMPO_SYNC` | Toggle delay sync, and the delay on/off switch if one exists |
| E8 | `PRM1..11` | Unknown; perhaps per-pattern settings in the global menus (e.g. master probability) |
| E9 | `RISER_SHAPE` range | Turn the setting to both ends |

Import experiments need a full round trip, so batch them all into one session:

| # | Question | Files to load |
|---|---|---|
| I1 | Is line order significant? | A pattern with header lines shuffled |
| I2 | Are missing lines defaulted or rejected? | A pattern with header lines removed |
| I3 | Are extra lines tolerated? (Needed for storing names.) | `NAME\t= …` added; a `#` comment line added |
| I4 | Out-of-range values | `LEVEL=200`, `PROB=50` |
| I5 | Round trip | An unmodified export re-imported, then exported again; diff the files |
