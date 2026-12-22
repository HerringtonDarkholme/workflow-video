# Sound effects

Sound effects make the picture feel physical: a slip drops into a folder, a stamp lands, a
request walks through its stops. They work only when they follow the picture, stay rare
enough to mean something, and stay quiet enough never to startle. These rules come from
the owner's listening reviews of the Elysia film and its shorts (2026-12-18), where a first
pass was too sparse, then too loud, then too busy, and the final pass was approved:
"nice, good … amazing, nice density."

## 1. The picture decides where sounds go

Plan sounds from what is **shown**, not from the script's words or a clock.

1. **Make a visual-event inventory, by type.** Go through each scene's code and list every
   motion with its beat and time: what moves, how big it is, and what kind of motion it
   is (a strike-out, a stamp, a bar growing, an item dropping into a slot, a pass, a
   rejection).
2. **Give each type one sound.** The same kind of motion always gets the same sound,
   wherever it appears: every strike-out one strike, every stamp one stamp, every chart
   bar one rise. A viewer learns the sound and recognizes the action.
3. **Choose which events get a sound.** A sound goes only to:
   - a **big visual motion** (an object crossing the frame, a door slamming, a chart
     building, a shatter);
   - a **semantically important moment** the narration stresses (the 401 that blocks a
     request, the verdict stamp).

   These get **no** sound:
   - a label, chip, tag or caption appearing, unless it is the very thing the narration
     emphasizes;
   - a code panel expanding or scrolling: it carries no meaning of its own;
   - subtle visuals (a page fading in, a highlight sliding).

   A sound on every element is noise. The owner's words: "no each visual element all
   beep … a label appearing does not grant it SE, unless it matches your emphasis."
4. **Pair outcomes.** When two results show side by side, both get a sound: a soft buzz for
   the 401 on one lane needs an OK chime for the 200 on the other.
5. **Small repeated motions.** A sound for each step of a sequence (each stop a request
   passes, each paper filed) is fine when the sequence is the point. Then each sound is
   short and soft, and the sequence climbs a scale (§3).
6. **Density is a result, not a target.** About one sound per 10 seconds is a reference
   for what felt right. Never add a sound to fill a gap, nor drop a right one to keep
   spacing.

## 2. Timing: sound, picture and words land together

- Fire a sound on the frame where its motion **lands** (the impact, the drop, the stamp
  touching paper), not where the motion starts. Read the offset from the scene's code and
  check it on a still.
- A sound about something spoken (a laptop fan "having opinions") starts on those words.
- Tie each sound to the scene and beat that plays the motion, not to film seconds, so it
  moves when the recordings or the cut move. Make a missing beat an error: a sound whose
  beat never plays must fail the build, not vanish silently.

## 3. Designing the sounds

- **Semantic, not bare beeps.** A synthesized sound needs a body (a mallet, a pluck, an
  FM bell), stereo width, and a small room, and its gesture should carry the meaning:
  - an OK rises and a rejection falls, so they form a pair;
  - a request's stops climb a scale;
  - a strike pans as its line draws;
  - a paper drops into a folder.

  The owner rejected sounds that were "too synth and no depth". They prefer designed
  synths to stock recordings for these.
- **Musical sounds go in the music bed's key.** Measure the bed's key, then pitch chimes
  and climbing steps on its scale (a pentatonic scale is safe). Steps in a sequence are
  separate pitched files when the renderer can't change pitch (nippo's `AudioClip` can't).
- **Recordings, for what a synth can't fake** (glass breaking, a keyboard, a slap): CC0
  sources only, trimmed, and credited in the description even when the license doesn't
  ask.
- **Short.** Each sound is at most 3 seconds; frequent ones are a fraction of a second.
- **Errors are a subtle buzz, never a horn or an alarm.**
- **Rejected:** "uh-oh" stings on spoiler lines, joke sounds that comment on the
  narration (a cow's moo), anything startling.

## 4. Loudness: quiet and consistent

Sound effects sit between the music bed and the voice, well under the voice. A listener
should never flinch.

1. **Level every file to one loudness:** K-weighted, max over 200 ms windows. Elysia used
   −16 LUFS, and −18 for ringing sounds (bells, chimes), which read louder than they
   measure.
2. **Cap each file's peaks** at 10 dB over its loudness. Use a look-ahead limiter with at
   most 4 dB of gain reduction; if a short click still peaks higher, lower the whole
   sound. Short clicks otherwise peak near 0 dBFS and startle.
3. **Mix with one gain for all effects,** with at most two tiers: normal, and a quieter one
   for small repeated sounds. Elysia used −14 dB and −5 dB more for the quiet tier (−10
   was "too loud").
4. **Measure the result:** the loudest effect about 13 dB under the voice, the median
   about 19 dB under, and peaks in the mix under −20 dBFS.

## 5. Verify before asking the owner to listen

1. Render a **voice-muted stem**: the same mix with the narration's gain at −120 dB. Under
   the voice, onset detection and loudness scans are unreliable.
2. Scan the stem for onsets and momentary loudness. Compare every onset with the cue
   table: none missing, none extra, every one within its tier's loudness.
3. Take **stills at the onsets** and check that the motion is landing in each frame.
4. Run the project's checks (a cue whose beat never plays fails here), then render. The
   owner judges by ear. Record what they approve and what they reject, with their words.

## 6. In this repository (nippo)

Elysia's implementation is the reference. Copy it into a new video and change the table:

- `elysia/src/sfx.hd`:
  - a `Cue` per sound: scene, beat, sound, offsets in ms, a `small` tier flag, and
    optional pitch `steps`;
  - helpers `cue`, `soft` and `climb` (a climbing sequence, one pitched file per step);
  - `LEVEL` and `SMALL`, the mix gains;
  - `on_beats`, which places every cue on the beats the picture plays and panics when a
    cue's beat never plays.

  The film has one table (`film()`), and each short has its own (`Def.sfx`).
- `elysia/src/synth/` (`hd run sfx`): the designed synths in `semantic.hd` and `dsp.hd`
  (modal mallets, FM bells, Karplus-Strong plucks, filtered noise, stereo room). `story.hd`
  trims the CC0 recordings, and `level.hd` levels and limits every file (`level_all`, `limit`).
- `elysia/assets/sfx/README.md`: every file, where it came from, and its license.
- Sound-only changes (the cue table, the files, the gains) re-render quickly: a `job` reuses
  its cached picture segments and only rejoins the audio. A picture change made in scene
  code needs `job ... --fresh`, because the cache doesn't see it.
