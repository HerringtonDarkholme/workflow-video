# Sound effects

Short hits the film and the shorts place on cue words (src/film/sfx.hd). Each is under 3 s.

Synthesized, no licence needed:
- `scripts/hook_sfx.py`: whoosh, pop, impact, sparkle, tick, scratch, gacha, swell (the cold open).
- `scripts/story_sfx.py`: power, stamp, boom_fall, bonk, double, buzzer, buzz, error, chime,
  chime_star, swish, switch, shimmer, reveal, subscribe, ding, poof, fan, deflate, rise.

`story_sfx.py` then levels every file here (the hook's too) to one loudness: its loudest
200 ms, K-weighted, at -16 LUFS, a sound that rings on over 1 s at -18. The mix gives them
all one gain (`LEVEL` in src/sfx.hd).

Recorded, CC0 (public domain, no attribution required), from Freesound. `story_sfx.py` trims
them from the previews `hd run se_candidates` saves:

| File | Freesound | Title |
| --- | --- | --- |
| laugh.wav | 417826 | Witch Cackle |
| keys.wav | 348239, 194799 | MECH-KEYBOARD-01.wav, keyboard5.wav: single keystrokes, sequenced into 1 s of typing and an Enter |
| slap.wav | 444407 | Slap.wav |
| rip.wav | 181773 | tearing paper4.wav |
| crack.wav | 418194 | Hard Glass Impact |
| shatter.wav | 221528 | Glass Break |

Pages: https://freesound.org/s/ID/
