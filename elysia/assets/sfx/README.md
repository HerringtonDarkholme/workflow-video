# Sound effects

Short sounds the film and the shorts place on the beats of their scenes (the `Cue` tables in
src/sfx.hd and src/shorts/v_*.hd). Each is under 3 s.

Synthesized, no licence needed, by `hd run sfx` (src/synth/):
- `semantic.hd`: the frequent ones, each with a body, stereo and a small room, built
  for what it means. Musical ones are in C major pentatonic, the music bed's key. `dot0`..`dot8`
  climb the scale for a request's stops; `paper0`..`paper7` climb for cards filed in order; `ok`
  (a marimba rising a major third) and `buzz` (a soft buzz falling a minor third) are a pair;
  strike (a felt-tip stroke panning left to right), stamp, pop, clack, whoosh, swish, sparkle,
  chime, chime_star, ding, switch, poof, rise, shimmer.
- `hook.hd`: impact, tick, scratch, gacha, swell (the cold open; its pop, whoosh and sparkle
  are replaced by semantic.hd's).
- `story.hd`: power, boom_fall, bonk, double, buzzer, error, reveal, subscribe, fan,
  deflate.

`hd run sfx` runs all of them, then levels every file here to one loudness (`level.hd`): its loudest
200 ms, K-weighted, at -16 LUFS, a sound that rings on over 1 s at -18. No peak may stand more
than 10 dB over that: a limiter rounds spikes off, and a short click plays quieter instead of
startling. The mix gives them all one gain (`LEVEL` in src/sfx.hd).

Recorded, CC0 (public domain, no attribution required), from Freesound. `story.hd` trims
them from the previews `hd run se_candidates` saves:

| File | Freesound | Title |
| --- | --- | --- |
| laugh.wav | 417826 | Witch Cackle |
| keys.wav | 348239, 194799 | MECH-KEYBOARD-01.wav, keyboard5.wav: single keystrokes, sequenced into 1 s of typing and an Enter |
| key.wav | 348239 | MECH-KEYBOARD-01.wav: one keystroke, for text typed a character at a time |
| slap.wav | 444407 | Slap.wav |
| rip.wav | 181773 | tearing paper4.wav |
| crack.wav | 418194 | Hard Glass Impact |
| shatter.wav | 221528 | Glass Break |

Pages: https://freesound.org/s/ID/
