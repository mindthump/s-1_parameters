# Export session 2: redos and leftovers

Goal: settle what session 1 left open (FORMAT.md §5: E1, E5, E10, E11) with **one export**. Same
method: each slot starts from Init, gets exactly one change, and is saved. This time the slots are in
**bank 2**, which is still all initialized, so the session 1 slots in banks 3–4 stay as they are.

**Write the display readings in the "Seen" column as you go**, and say so if you skip or redo a slot.

## Before you start

- [ ] No factory reset needed. If you've loaded other patterns since session 1, check that slot
      2-01 plays nothing (an initialized slot); if it doesn't, do a factory reset first (manual p.62).

## Procedures (manual page numbers)

| Name | How |
|---|---|
| **Select** slot | Hold [PATTERN], press pad [2] for bank 2; release; press pad [1]–[16] (p.9). |
| **Init** | [SHIFT] + pad [15] MENU, choose `init`, pad [2] ENTER (p.48). |
| **Save** | [SHIFT] + pad [16] WRITE, choose `Ptn`, pad [2] ENTER; wait for `donE` (p.47). Use `Ptn`, never `ALL`. |
| **Step input** | [REC] dark, [STEP] lit. A step pad adds a C5 note on that step (p.34). |
| **Step edit** | [STEP] and [REC] lit. Hold a step pad; [D-MOTION] cycles Note → Velocity → Gate → Prob → Substep; turn [TEMPO/VALUE] while holding (p.38). |
| **Tie** | Hold the step pad and press [HOLD]; the next step must be empty (p.38). |
| **Menu item** | [SHIFT] + pad [15] MENU, choose the item, pad [2] ENTER, set the value, pad [1] EXIT (p.67). |

Every slot: **Select → Init → make the change → Save → check `donE`.** If you lose track of a slot,
Init it and start that slot again; that's cheaper than a confusing result.

## Bank 2

| Slot | Question | Change | Seen |
|---|---|---|---|
| 2-01 | **E10** `DELAY_TIME` minimum | DELAY menu (pad [13]): d.Syn = OFF; tiME fully down | display 1 |
| 2-02 | `DELAY_TIME` scale, low | d.Syn = OFF; tiME as close to 100 as you can get | display 100 |
| 2-03 | `DELAY_TIME` scale, middle | d.Syn = OFF; tiME as close to 250 as you can get | display 250 |
| 2-04 | `DELAY_TIME` maximum (clean redo of session 1) | d.Syn = OFF; tiME fully up | display 740 |
| 2-05 | **E11** Synced LFO rate list, last entry | Menu LFO.S = On; then the **RATE knob in the LFO section** fully clockwise | display 128 |
| 2-06 | Synced LFO rate list, first entry | Menu LFO.S = On; LFO section RATE fully counter-clockwise | display 8_1 |
| 2-07 | Free LFO rate maximum | LFO section RATE fully clockwise (LFO.S stays Off) | display r. 0 (turned CCW by mistake: min, not max) |
| 2-08 | **E1** Does gate 100 slide in Mono mode with portamento? | [SHIFT] + [POLY]: `Mono`. [SHIFT] + [PORTA ON]: `On`. Step input steps 1 and 2; step edit: step 1 gate 100, step 2 note D5 | glide heard? yes |
| 2-09 | **E1** Same, Mono without portamento | [SHIFT] + [POLY]: `Mono`; step input steps 1 and 2; step 1 gate 100; step 2 note D5 | two distinct notes (retriggered) |
| 2-10 | **E1** Tie across three steps | Step input step 1. Tie on step 1 (fills step 2). Then tie on step 2 (step 3 must be empty) | |
| 2-11 | **E1** The other tie method (Ver. 1.02, p.35) | [STEP] dark, [REC] lit, step 1 selected: hold keyboard pad C and press [HOLD] | pad B3 (probably; file stores 59 = B3); tie reached step 2 |
| 2-12 | **E1** Real-time recording of a long note | [REC] lit, then [PLAY] (`rEc`): hold one keyboard pad for about three steps once, release, stop | 5 steps (4–8); sounded as one note |
| 2-13 | **E5** Riser mode values | Menu rS.Md = `qUiv` | |
| 2-14 | **E5** Riser mode values | Menu rS.Md = `qvPn` | |
| 2-15 | **E5** D-MOTION items | [SHIFT] + [D-MOTION]: **write every name in the list**. Change the second item after roLL/Ptch (the first was r.SnS in session 1) by one step | names: roLL, Ptch, r.SnS, P.SnS (nothing else). Set r.SnS = 6 |
| 2-16 | **E5** D-MOTION items | Same list: change the next item after the one in 2-15 by one step | P.SnS = 6 |

## Export

- [ ] Power off. Hold [PLAY] while powering on (p.63) and wait for the "S-1" drive to appear in Finder
      (1–2 minutes). **Don't press [HOLD]**: that starts a restore.
- [ ] Copy the `BACKUP` folder to `pairs/session2/after/` (so the files end up in
      `pairs/session2/after/BACKUP/`).
- [ ] Eject and power off.

## Analysis (back at the computer)

```bash
uv run s1 diff "samples/S-1 Patch Default.PRM" pairs/session2/after/BACKUP
```

Bank 2 holds this session's slots. Copy them to `pairs/session2/results/`, commit them with this
checklist (filled in) and a `diff.txt` made from `results/`, and update FORMAT.md.
