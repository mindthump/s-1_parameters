# S-1 parameters in musical terms

What each `.PRM` parameter does to the sound and how it's used in practice. FORMAT.md covers the
file encoding; this file covers the music. Sources:

- **Manual**: `documentation/Roland S-1 Manual.pdf` (v1.02, Apr 2023), cited as (M p.N).
- **Corpus**: how the 180 distinct sample patterns use each parameter, from `s1 survey`.
- **Synth knowledge**: general subtractive-synthesis practice and the SH-101, which the S-1's voice is
  modelled on. Statements from this source alone are marked *(synth knowledge)*.

CC numbers come from the manual's MIDI implementation chart (M p.73–74). They matter twice over:
they are the numbers stored in `MOTION_CCn`, and the S-1 accepts them over USB/MIDI. That gives a
fast way to audition any parameter without an import/export round trip.

## 1. Voice architecture in one paragraph

One oscillator per voice, 4 voices. The oscillator puts out a square/pulse (or a drawn wave), a
sawtooth, a sub-oscillator and noise at the same time. A **mixer** blends them, a resonant
**low-pass filter** shapes the tone, and an **amp** sets the loudness. One **ADSR envelope** drives
both the filter (via `VCF_ENV_DEPTH`) and the amp. One **LFO** (also random and noise) modulates
pitch, pulse width and the filter. After the voice come chorus → delay → reverb. Roland added two
things the SH-101 lacked: **OSC DRAW** (a hand-drawn 16-step waveform) and **OSC CHOP** (cutting
gaps into the waveform to bring out harmonics). The sequencer adds motion recording, probability,
sub-steps, arpeggio, riser and tilt control (D-MOTION).

Most continuous sound parameters are stored as 0–255, while MIDI CC and motion lanes are 0–127.
So recorded motion moves a parameter in half-resolution steps. *(likely; check the exact scaling)*

## 2. Pattern and performance

| Key | CC | Musical role |
|---|---|---|
| `LENG` | – | Pattern length in steps (LAST), 1–64. 16 = one bar of 16ths. Corpus: 16 (92), 32 (44), 64 (29); odd lengths such as 6 or 12 give polymetric loops. |
| `SCALE` | – | Step length: 1/8, 1/16, 1/32, or triplets 8t/16t/32t (M p.68). Changes the feel without changing the tempo; 16t gives shuffle-free triplet grooves. Corpus: 1/16 in 174 of 180. |
| `TEMPO` | – | BPM × 100. The corpus spans 40–212 BPM. Ambient patterns sit low, techno around 120–130. |
| `SHUFFLE` | – | Swing, −90..90. Positive values delay the off-beats. Rarely used (5 patterns, up to 40). |
| `TRANSPOSE` | 77? | Key transpose ±60 semitones. The manual says it also shifts the filter's keyboard follow, so transposing changes the tone as well as the pitch (M p.24). Corpus: mostly 0 or +12. |
| `LEVEL` | – | Pattern volume 0–127, for balancing patterns against each other in a set. |
| `ARP_TYPE` | – | 0 = arpeggiator off; Up, Down, Up&Down, the same over 2 octaves, Random, Random 2-oct. Plays the held chord. 32 patterns use it, mostly Random (14). |
| `ARP_RATE` | – | Arp note value, 1/4 … 32t. Independent of `SCALE`. |

## 3. Oscillator

| Key | CC | Musical role |
|---|---|---|
| `VCO_RANGE` | 14 | Octave footage 64′ … 2′. **8′ = concert pitch** (middle C on pad 2, M p.13). 16′ is the bass register and the most common setting (76); 32′/64′ are sub-bass or effects. |
| `FINE_TUNE` | 76 | Detune around 128 = centre. Small offsets (124–145 seen) thicken the sound against the sub-osc, or tune to a recording. |
| `VCO_MOD_DEPTH` | 13 | LFO → pitch. Small amounts = **vibrato**. Large amounts with the square LFO = **trills**; with random = "computer" bleeps; with noise = grit. 110 patterns use it, mostly at low values. |
| `VCO_PWM_SOURCE` | 16 | What moves the pulse width: Env, manual (fixed), or LFO. LFO PWM is the classic chorused, string-like "moving" square (154 patterns). Env PWM gives a per-note timbral sweep. |
| `VCO_PULSE_WIDTH` | 15 | With the manual source: the fixed width. A 50% square sounds hollow and clarinet-like; narrower pulses sound thinner and more nasal. Which end of 0–255 is 50% is untested. With Env/LFO: the modulation depth. |
| `VCO_PWM_LEVEL` | 19 | Mixer level of the square/pulse (or the drawn wave when `OSC_DRAW_SW` ≠ 0). |
| `VCO_SAW_LEVEL` | 20 | Sawtooth level: all harmonics, bright, brassy; the default lead and bass tone. Full saw in 55 patterns. |
| `VCO_SUB_LEVEL` | 21 | Sub-oscillator level: adds weight an octave or two below. The SH-101 bass trick is saw or square plus full sub (41 patterns at 255). |
| `VCO_SUB_TYPE` | 22 | −2 oct asymmetric (thin, buzzy, "101 pulse sub"), −2 oct square, −1 oct square (default). |
| `VCO_NOISE_LEVEL` | 23 | Noise in the mixer: breath on pads, a "chiff" attack on plucks, or pure noise for percussion and wind. When riser mode is on, the NOISE knob controls the riser instead. |
| `NOISE_MODE` | 78 | Pink (darker, rumbling) or white (hissy, brighter). Split roughly 50/50 in the corpus. |

## 4. OSC DRAW: user waveforms (M p.29–30)

| Key | CC | Musical role |
|---|---|---|
| `OSC_DRAW_SW` | 107 | Off = normal square. **Step** = the 16 values as a staircase: digital, gritty, chiptune or wavetable flavour. **Slope** = the values joined by lines: smoother, more vocal or organ-like. 86 patterns use it. |
| `OSC_DRAW_P1..P8` | – | The 16 drawn levels (−100..100), two pads per key. Symmetrical shapes sound mellow; sharp jumps add upper harmonics. All +100 then all −100 is a square (29 patterns). |
| `OSC_DRAW_MULT` | 102 | Plays the drawn cycle 1.0–32.0 times per period. Each doubling (2, 4, 8, 16, 32) adds about an octave, so the harmonic emphasis moves up. Non-integer values give inharmonic, bell-like or formant-like tones. A popular motion target (10 patterns automate it). |

## 5. OSC CHOP: harmonic emphasis (M p.31)

| Key | CC | Musical role |
|---|---|---|
| `OSC_CHOP_OVERTONE` | 103 | Chop intensity, 0–200. 0 = off; 100 = the chopped steps are fully muted; over 100 = they flip phase, so the overtones overtake the fundamental. Turning it gives hollow, vocal or ring-mod-like tones. |
| `OSC_CHOP_PWM/SAW/SUB/NOISE` | – | Which 16ths of the cycle are cut, separately per mixer source. Regular patterns (every other step) emphasise specific harmonics; irregular ones sound metallic. On the sub the pattern repeats per oscillator cycle. |
| `OSC_CHOP_COMB` | 104 | Repeats the chop pattern 1.0–32.0 times per cycle, a comb-filter-like metallic tone that rises with the value. The manual warns of noise on high notes. No effect above about 1 kHz. |
| `OSC_CHOP_TYPE`, `OSC_CHOP_COMB_TYPE` | – | Not in the manual. Always 0. Undocumented (firmware 1.02 is current); needs an experiment. |

## 6. Filter (M p.15–17)

| Key | CC | Musical role |
|---|---|---|
| `VCF_CUTOFF` | 74 | The main tone control. Low = dark, muffled; high = bright, open. **The most-automated parameter** (14 patterns record motion on it): filter sweeps are the signature move of this kind of synth. |
| `VCF_RESONANCE` | 71 | Emphasis at the cutoff: from a nasal "wah" up to squelch, and self-oscillation (a sine at the cutoff) at maximum. Resonance plus a moving cutoff = acid. 7 patterns automate it. |
| `VCF_ENV_DEPTH` | 24 | How far the envelope opens the filter per note. High depth plus short decay = **pluck, bass or acid "bow"**; with slow attack = swells. Used in 158 of 180 patterns. |
| `VCF_MOD_DEPTH` | 25 | LFO → cutoff: wobble (dubstep at a synced rate), slow "breathing" pads, or random sample-and-hold filter steps. |
| `VCF_KEY_FOLLOW` | 26 | How much the cutoff tracks the note. 0 = high notes get relatively darker (vintage bass behaviour); 255 = constant tone across the keyboard, and lets a self-oscillating filter play in tune. |
| `VCF_BEND_SENS` | 27 | Pitch-bend or D-MOTION → cutoff depth: tilt or bend to open the filter. |

## 7. Amp and envelope (M p.18–21)

| Key | CC | Musical role |
|---|---|---|
| `VCA_ENV_MODE` | 28 | **Env** = the volume follows the ADSR. **Gate** = organ-style on/off at full level while the filter still follows the ADSR. Gate is the classic 101 trick for a punchy bass whose filter plucks but whose level doesn't (24 patterns). |
| `ENV_ATTACK` | 73 | 0 = percussive; higher = swells, pads, bowed sounds. 102 patterns are at 0. |
| `ENV_DECAY` | 75 | Time to fall to sustain. Short = plucks, blips; long = pianos, bells. Matters only when sustain < max (M p.19). |
| `ENV_SUSTAIN` | 30 | The level held while the note is down. 0 = a pure decay shape (plucks, percussion: 51 patterns); max = organ or sustained pad. |
| `ENV_RELEASE` | 72 | The tail after note-off. Long = pads, ambient; short = tight sequences. With the step sequencer, gate length (`LENGn`) decides when the release starts. |
| `ENV_TRG_MODE` | 29 | What restarts the envelope. **Gate+Trig** (default) = every note, even legato. **Gate** = in mono, unison or chord mode, legato notes don't retrigger, giving smooth or "slurred" phrasing. **LFO** = the envelope repeats at the LFO rate while a note is held, a **tremolo or trance-gate** effect that is rhythmic when `LFO_SYNC` is on. 33 patterns use LFO trigger, half of them synced. |

All four ADSR stages at 0 gives a click (M p.20). Useful for percussion.

## 8. LFO (M p.22–23)

| Key | CC | Musical role |
|---|---|---|
| `LFO_WAVE_FORM` | 12 | Rising or falling saw (ramps: sirens, pumping), triangle (smooth vibrato or wobble, the default), square (trills, gating), random (sample-and-hold "computer" steps), noise (rough grit). |
| `LFO_RATE` | 3 | Free rate 0–255 when `LFO_SYNC` = Off; a note value (8 bars … 1/128) when On. Synced rates make wobbles and gates lock to the groove: 1/8 and 1/16 are the most common synced choices. |
| `LFO_SYNC` | 106 | Tempo-sync on/off (43 patterns on). |
| `LFO_MODE` | 79 | Fast mode pushes the free LFO into audio-like speeds: FM-ish growls and metallic buzz. Rare (2). |
| `LFO_KEY_TRIG` | 105 | Restart the LFO on each note, so every note gets the same vibrato or wobble phase. Essential for consistent plucks with LFO movement (33 patterns). |
| `LFO_MOD_DEPTH` | 17 | Depth of the LFO's *sine* output when modulation arrives from the mod wheel (CC1) or D-MOTION "Mod". Expressive vibrato on demand. |

## 9. Voicing and playing (M p.24–25)

| Key | CC | Musical role |
|---|---|---|
| `ASSIGN_MODE` | 80 | **Mono**: one note, classic bass or lead; works with note priority and legato. **Unison**: all 4 voices stacked on one note, fat and detuned. **Poly**: up to 4-note chords (the default, 135 patterns). **Chord**: one key plays a fixed chord shape. |
| `CHORD_VOICE2..4_SW` | 81–83 | Turn chord voices on or off in Chord mode (2-, 3- or 4-note shapes). |
| `CHORD_VOICE2..4_KEY_SHIFT` | 85–87 | Interval of each chord voice in semitones (±12). The default +12/+7/+5 = octave, fifth, fourth: a "power" or stacked-fourths sound. Minor or major triads need 3/4 plus 7. |
| `PORTAMENTO_MODE` | 31 | Off; On (always glide); **Auto** = glide only on legato notes. Auto is the **acid slide**: in the sequencer, a step with gate 100 running into a *different* note should be legato and glide *(synth knowledge; untested)*. |
| `PORTAMENTO_TIME` | 5 | Glide speed. Short (10–40) for slides, long for swoops. |
| `VCO_BEND_SENS` | 18 | Pitch-bend range: 120 = ±1 octave, 240 = ±2 octaves (M p.25), so **10 = one semitone**. The default 20 = ±whole tone, the usual guitar-like bend. |

## 10. Effects (M p.26–28)

| Key | CC | Musical role |
|---|---|---|
| `CHORUS` | 93 | 1 standard, 2 faster, 3 rotary (organ Leslie), 4 relaxed. Widens and thickens; Juno-style pads and strings rely on it. 69 patterns use it, mostly type 2. |
| `DELAY_LEVEL` | 92 | Echo amount. |
| `TEMPO_SYNC` | – | Delay synced to tempo (`DELAY_TEMPO`) or free in ms (`DELAY_TIME`). |
| `DELAY_TEMPO` | – | Synced time: dotted 8th (the default) gives the classic syncopated "U2" echo; 1/4 or 1/8 for straight echoes; triplets for rolling ones. |
| `DELAY_TIME` | 90 | Free time 1–740 ms: short (<50 ms) = doubling or comb flanging; long = dub echoes. |
| `DELAY_FEEDBACK` | – | Number of repeats; high values give dub-style build-ups. |
| `DELAY_LOW_CUT` / `DELAY_HIGH_CUT` | – | Filter the echoes. Cutting lows keeps the bass clean; cutting highs gives darker, tape-like repeats. Corpus favourites: low cut at 800 Hz (24) and high cut at 630 Hz (20), i.e. thin, distant "telephone" echoes. |
| `REVERB_TYPE` | – | Ambience, Room, Hall 1 (clear), Hall 2 (mild), Plate (bright, vocal), Spring (twangy, the default), Modulated (lush and wavering, for ambient). |
| `REVERB_LEVEL` / `REVERB_TIME` | 91 / 89 | Size and amount of space. |
| `REVERB_PRE_DELAY` | – | 0–100 ms gap before the reverb. More = the dry note stays clear in front of a big space. |
| `REVERB_LOW_CUT` / `HIGH_CUT` / `DENSITY` | – | Tone and thickness of the tail. Low density = grainy, early-echo character. |
| `DELAY_SW` | – | Not in the manual. Always 1. Possibly a delay on/off. |

**System overrides.** The global delay/reverb switch (`GL.d.r`) and delay level mode (`d.L.Md`, pre or
post) are system settings, not pattern settings (M p.68). With global on, a pattern's FX values are
ignored, so the same file can sound different on two units.

## 11. Riser (M p.57)

A built-in **build-up/drop** effect played on the NOISE knob: the first half of the knob travel gives a rising,
intermittent sound, the second half a continuous "downer".

| Key | Musical role |
|---|---|
| `RISER_MODE` | Off (NOISE knob = noise level), Sync (bursts on the off-beat of quarter notes), Quick Interval (bursts speed up as you turn), Quick Pan (pans faster as you turn). |
| `RISER_RESO` | Shrillness, 0–100. |
| `RISER_SHAPE` | Envelope of each burst: 0 = saw, 100 = square. Samples have negatives (down to −80), so the real range is probably −100..100, undocumented. |
| `RISER_LEVEL` | Volume of the riser. |
| `RISER_SW`, `RISER_CTRL`, `RISER_BEAT` | **Likely live state, not saved**: the manual says the riser's position on the NOISE knob "is not saved to the pattern". These are always 0. |

## 12. D-MOTION: tilt control (M p.55–56)

Hold the D-MOTION button and tilt the unit: **roll** (left/right) = `DM_ASSIGN_X`, **pitch**
(forward/back) = `DM_ASSIGN_Y`. Targets: Mod (vibrato or growl at `LFO_MOD_DEPTH`), filter
cutoff, resonance, pitch bend (range `VCO_BEND_SENS` / `VCF_BEND_SENS`), pan, expression (volume, down only), delay
level, reverb level. The defaults are roll = pan and pitch = expression; the corpus most often changes pitch to
Freq (18). `DM_SENS_X/Y` and `DM_ASSIGN_TAP/FF` aren't in the manual, and 1.02 is the latest firmware, so they're undocumented: likely tilt
sensitivity and extra gestures.

## 13. Sequencer data (M p.32–46)

- **Notes.** Up to 4 per step (chords). `VELOn` affects level (and the filter? untested). `LENGn` is gate %.
  - *Short gates* = staccato and bouncy.
  - *80–100* = smooth.
  - *100 plus the same note next* = **tie** (a held note).
- **`PROB`** (per step) = chance the step plays. The master probability (system, ±100 in steps of 10)
  shifts every step below 100. Use it for generative variation: ghost notes at 30–50% keep a loop
  from repeating exactly. Only 13 steps in the corpus use it.
- **`SUBSTEP`** splits a step into three parts, each played or not, giving **ratchets and rolls**
  ("ooo" = triplet roll, "o-o" = flam-like). Barely used in the corpus.
- **Motion** records knob moves at 8 points per step, so filter sweeps and wobbles are captured smoothly.
  Corpus targets, by frequency:

  | Rank | CC | Target | Patterns |
  |---|---|---|---|
  | 1 | 74 | cutoff | 14 |
  | 2 | 102 | draw multiply | 10 |
  | 3 | 1 | mod wheel | 8 |
  | 4 | 71 | resonance | 7 |
  | 5 | 23 | noise or riser | 5 |
  | 6 | 19 | square level | 4 |
  | 7 | 30 | sustain | 3 |

  Then decay, attack and reverb level. Pitch bend is recorded separately (`PB`).

## 14. Recipes *(synth knowledge, untested on the S-1)*

Starting points expressed as file values; the rest stay at Default.

| Sound | Key settings |
|---|---|
| **101 bass** | `ASSIGN_MODE`=0, `VCO_RANGE`=2 (16′), saw 255 + sub 255 (`VCO_SUB_TYPE`=2), cutoff ~60, reso ~40, `VCF_ENV_DEPTH` ~180, decay ~70, sustain 0, `VCA_ENV_MODE`=0 (gate) |
| **Acid line** | As above, but saw only, reso 180–220, cutoff low, `PORTAMENTO_MODE`=2, time ~20; automate `VCF_CUTOFF` (CC74) and `VCF_RESONANCE`; mix gate-100 steps for slides |
| **Pluck** | Poly, saw + a little noise, env depth high, attack 0, decay short, sustain 0, release short, reverb plate |
| **PWM pad** | Poly, `VCO_PWM_SOURCE`=2 (LFO), pulse width ~150, slow triangle LFO, attack ~120, sustain high, release long, chorus 1 or 4, hall reverb |
| **Trance gate** | Poly or chord, `ENV_TRG_MODE`=0 (LFO), `LFO_SYNC`=1, `LFO_RATE`=21 (1/16), square LFO, short decay, sustain 0 |
| **Wobble** | Mono, saw + sub, `VCF_MOD_DEPTH` high, `LFO_SYNC`=1 with rate 1/8 or 8t, `LFO_KEY_TRIG`=1, reso moderate |
| **Metallic or bell** | `OSC_DRAW_SW`=2 with an uneven drawing, `OSC_DRAW_MULT` non-integer (e.g. 23 ≈ 3.0, 36 ≈ 4.6), or `OSC_CHOP_OVERTONE` 150 + comb 59 (7.5), decay long, sustain 0 |
| **Chord stabs** | `ASSIGN_MODE`=3, voices +3/+7/+12 (minor) or +4/+7/+12 (major), short envelope, synced dotted-8th delay |

## 15. Implications for the format work

- The CC chart gives a name for almost every header key, confirming most `PARAMS` mappings.
  Keys with no CC: the sequencer and pattern items, the riser and D-MOTION items, the reverb
  sub-parameters and the `PRM*` keys.
- **Fast auditioning without file round trips:** send CCs over USB MIDI to hear a parameter change, then
  save the pattern and export once to see the stored value. That gives the mapping from 0–127 CC
  values to 0–255 file values directly.
- The unit runs firmware 1.02, the latest Roland has released, and the manual matches it. So
  `DM_SENS_*`, `DM_ASSIGN_TAP/FF`, negative `RISER_SHAPE` and the chop types are undocumented,
  and only experiments on the device will explain them.
