# Export session 1: one change per slot

Goal: settle the open questions in FORMAT.md §5 (E1–E9, plus a few calibrations) with **one backup,
one export, one restore**. Each slot in banks 3 and 4 starts as an initialized pattern (identical to
`samples/S-1 Patch Default.PRM`) and gets exactly one change, then is saved. Diffing each exported
file against Default shows where and how that change is stored.

Print this or keep it on screen, and **write the display readings in the "Seen" column as you go**.
Several answers depend on what the display showed, not just the file.

## Before you start

- [ ] **Factory reset** (manual p.62): hold [HOLD] while powering on; `FACt` shows and [D-MOTION]
      blinks; press [D-MOTION]; wait for `dOnE`; power off and on. Banks 2–4 become initialized slots
      and every system and global setting goes back to its default, so nothing on the device needs saving
      first. (Your patterns are all in `samples/`.)
- [ ] Write down the factory values of the global menu items you'll touch in slots 3-05 to 3-08, so you
      can put them back after each one:
      M.Prb ____  n.Pri ____  d.L.Md ____  GL.d.r ____

## Procedures used below (manual page numbers)

| Name | How |
|---|---|
| **Select** slot | Hold [PATTERN], press pad [3] or [4] for the bank; release; press pad [1]–[16] for the number (p.9). |
| **Init** | [SHIFT] + pad [15] MENU, choose `init`, pad [2] ENTER (p.48). |
| **Save** | [SHIFT] + pad [16] WRITE, choose `Ptn`, pad [2] ENTER; wait for `donE` (p.47). **Unsaved edits are lost at power-off.** |
| **Step input** | [REC] dark, [STEP] lit. A step pad adds a C5 note on that step (p.34). |
| **Step edit** | [STEP] and [REC] lit. Hold a step pad; [D-MOTION] cycles Note → Velocity → Gate → Prob → Substep; turn [TEMPO/VALUE] while holding (p.38). |
| **Tie** | Hold the step pad and press [HOLD]; the next step must be empty (p.38). |
| **Motion (type A)** | In step input mode, hold a step pad and turn a knob (p.44). |
| **Menu item** | [SHIFT] + pad [15] MENU, choose the item, pad [2] ENTER, set the value, pad [1] EXIT (p.67). |

Every slot: **Select → Init → make the change → Save.** Touch nothing else. Turning a knob by accident
writes its value into the pattern; if that happens, Init again.

## Bank 4: sequencer

| Slot | Question | Change | Seen |
|---|---|---|---|
| 4-01 | Control: does Init produce the Default file exactly? | Nothing (Init + Save only) | |
| 4-02 | Default note, velocity and gate for step input | Step input: step 1 only | velocity ____ gate ____ |
| 4-03 | Velocity and gate scales | Step input steps 1–6. Step edit: step 1 velocity 1; step 2 velocity 64; step 3 velocity 127; step 4 gate 1; step 5 gate 50; step 6 gate 99 | |
| 4-04 | **E1** How is a tie stored? | Step input step 1; Tie on step 1 (step 2 empty) | |
| 4-05 | **E1** Gate 100 plus the same note next, without [HOLD] | Step input steps 1 and 2; step edit step 1 gate 100 | |
| 4-06 | **E1** Gate 100 into a *different* note (legato/slide) | Step input steps 1 and 2; step 1 gate 100; step 2 note D5 | two separate notes, no slide |
| 4-07 | **E3** Probability scale (the device steps in 10s) | Step input steps 1–3; prob 90 on step 1, 50 on step 2, the lowest value it allows on step 3 | lowest 0 |
| 4-08 | **E2** Substep codes | Step input steps 1–16. On step *k*, set Substep to the *k*-th option: turn [TEMPO/VALUE] one click at a time from the start. If there are more than 16 options, continue on steps 17+ (page with [PORTA ON]/[PORTA TIME]) | 1 oxxx 2 ooxx 3 ooox 4 oooo 5 oo__ 6 o_ox 7 _o_x 8 __ox 9 oo_x 10 ooo_ 11 o_o_ 12 _o_o 13 o__o 14 _oo_ (x = blank; 14 options) |
| 4-09 | **E6** Lane order and lanes 6–8 | Step input step 1. Hold step 1 and turn, **in this order**, a little each: FREQ, RESO, filter ENV, LFO RATE, ATTACK, DECAY, DELAY, REVERB. Then try a 9th knob (NOISE): does it show `FULL`? | FULL? yes |
| 4-10 | Motion value scaling | Step input steps 1–3. Hold step 1: FREQ to minimum. Step 2: FREQ to maximum. Step 3: FREQ to the middle | display values: 1 0, 2 255, 3 127 |
| 4-11 | Draw pad byte order | Menu OSC DRAW (pad [5]): SW = StEP. ForN: **first read** pads 1, 2, 16; then set pad 1 = +50, pad 2 = −30, pad 16 = +10 | before: 1 −100, 2 −75, 16 −75 |
| 4-12 | Chop bit order | OSC CHOP (pad [6]): ovtn = 100; Sqr.P: turn off pad 1 only; SAW.P: turn off pad 16 only | |
| 4-13 | **E5** Hidden chop options (`OSC_CHOP_TYPE`, `OSC_CHOP_COMB_TYPE`) | In OSC CHOP, scroll the whole parameter list and write every name. If any isn't ovtn/Sqr.P/SAW.P/SUb.P/noi.P/CoMb, change it by one step (one unknown per slot; use 3-16 for a second) | names: only the expected ones |
| 4-14 | **E5** Hidden D-MOTION options (`DM_SENS_*`, `DM_ASSIGN_TAP/FF`) | [SHIFT] + [D-MOTION]: scroll the list and write every name. Change the first one beyond roLL/Ptch by one step (more unknowns: 3-14, 3-15) | names: |
| 4-15 | **E7** `DELAY_SW` vs delay sync | DELAY menu (pad [13]): scroll and write every name; set d.Syn = OFF | names: d.Syn, tiME, LEv, Fdbk, Lo.Ct, Hi.Ct |
| 4-16 | **E5** Riser live state (`RISER_SW/CTRL/BEAT`) | Menu rS.Md = SynC; then turn [NOISE] to about r.50 | NOISE display r.50 |

## Bank 3: sound and global settings

| Slot | Question | Change | Seen |
|---|---|---|---|
| 3-01 | **E9** `RISER_SHAPE` minimum | Menu rS.Sh to minimum | min 0 |
| 3-02 | **E9** `RISER_SHAPE` maximum | Menu rS.Sh to maximum | max 100 (= the default; no change stored) |
| 3-03 | `FINE_TUNE` maximum | [SHIFT] + [RANGE] knob fully clockwise | display ____ |
| 3-04 | `FINE_TUNE` minimum | [SHIFT] + [RANGE] knob fully counter-clockwise | display ____ |
| 3-05 | **E8** Master probability: pattern or system? (`PRM1..11`?) | Menu M.Prb = +30. Save, **then set it back** | |
| 3-06 | **E8** Note priority | Menu n.Pri = LoW. Save, then set it back | |
| 3-07 | **E8** Delay level mode | Menu d.L.Md = PoSt. Save, then set it back | |
| 3-08 | **E8** Global delay/reverb switch | Menu GL.d.r = On. Save, then set it back | |
| 3-09 | **E5** `CHORD_VOICE2_SW` | [SHIFT] + [POLY] = Chd; ENTER; v2 SW = OFF | |
| 3-10 | **E5** `CHORD_VOICE4_SW` and a key shift | Chd; v4 SW = OFF; v3 key shift = 3 | |
| 3-11 | Synced LFO rate list length | Menu LFO.S = On; LFO [RATE] knob to maximum | 255 (wrong knob: OSC mod depth turned; redo) |
| 3-12 | `DELAY_TIME` range ends | DELAY: d.Syn = OFF; tiME to minimum | display 1 (but stored 255; redo) |
| 3-13 | `DELAY_TIME` maximum | DELAY: d.Syn = OFF; tiME to maximum | display 740 (no change stored; default was 500) |
| 3-14 | Spare: second unknown D-MOTION item | | |
| 3-15 | Is the slot number stored in the file? | **Select 1-01** (factory preset) → menu COPY → destination 3-15 → ENTER. (No Init.) Then Select 3-15 and Save, in case COPY doesn't write to storage | |
| 3-16 | Spare: second unknown chop item | | |

## Export

- [ ] Power off. Hold [PLAY] while powering on (p.63); copy the whole `BACKUP` folder to
      `pairs/session1/after/`. Note any files in it that aren't `S1_PTN*.PRM` (system settings?).
- [ ] Eject and power off. Restoring the purchased packs to the device is optional and can wait.

## Analysis (back at the computer)

```bash
uv run s1 diff "samples/S-1 Patch Default.PRM" pairs/session1/after/BACKUP
```

Each slot gets a `## S1_PTNb-nn.PRM` section listing every line that differs from Default.
Slot 4-01 should show `0 differing lines`. If not, Init isn't the same as the Default file, and every
other result needs reading against 4-01 instead:

```bash
uv run s1 diff pairs/session1/after/BACKUP/S1_PTN4-01.PRM pairs/session1/after/BACKUP
```

Banks 1–2 were untouched since the factory reset, so they are free baselines:

- Bank 2 should match Default in every slot (a factory-reset slot is the same as an Init slot).
- Bank 1 against the factory backup you already have shows whether the ROM presets match it:

```bash
for f in pairs/session1/after/BACKUP/S1_PTN1-*.PRM; do cmp -s "$f" "samples/S-1 Factory BACKUP/${f##*/}" || echo "differs: ${f##*/}"; done
```

Keep the evidence: copy the experiment slots (banks 3–4 only, which are your own work) into
`pairs/session1/results/`, commit them with `diff.txt` and this checklist (filled in), and update
FORMAT.md. The `after/` folder holds the full export, factory presets included, and stays out of git.
