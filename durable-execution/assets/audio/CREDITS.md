# Sound credits

Music runs under the whole film from chapter 1 on (`tasks/music_mix.hd`).

## Sound effects

`hd run sound_design` (`tasks/sound_design.hd`) builds the film's sound vocabulary into
`assets/audio/se/` (WAV, not committed) from short recorded hits in
`assets/audio/se-src/`: one motif per idea, at most 0.6 s, each at the same
loudness. Sources, all CC0 1.0:

| Motif | Source |
|---|---|
| record, recall, wake | Kenney Interface Sounds: glass_005, glass_001, glass_006 + glass_005 |
| remote, twice | Kenney Interface Sounds: bong_001 (twice plays it two times) |
| die, resume | Kenney Digital Audio: phaserDown2, phaserUp5 |
| wait, chapter | Kenney Interface Sounds: minimize_008, maximize_008 |
| gap, reject, rewind, idea | Kenney Interface Sounds: question_002, error_008, scratch_001, confirmation_001 |
| scatter | Kenney Interface Sounds: pluck_001, pluck_002, tick_004 |
| freeze | "iPhone Camera Capture.wav" by pooky1, https://freesound.org/people/pooky1/sounds/431588/ |
| key | "Door_Unlocking.wav" by IPaddeh, https://freesound.org/people/IPaddeh/sounds/422852/ |
| transition | synthesized in `tasks/sound_design.hd` (`trans_reverse`): soft air swelling into the cut, then falling away, 1 s |
| dissolve | synthesized in `tasks/sound_design.hd` (`dust_sigh`): a slow, dark swell and fall of soft noise, 2 s |

Kenney: https://kenney.nl (license in `se-src/kenney-interface-License.txt`).
The two Freesound files are the public HQ previews. Each source is trimmed
of leading silence, cut at 0.6 s, levelled and soft-limited. CC0 needs no
credit; the description names them anyway.

Meanings stay fixed (see `src/durable/film.hd`, `MOTIFS` and `sounds()`).

## Music

"Chill Wave" — Kevin MacLeod (incompetech.com)
Source: https://incompetech.com/music/royalty-free/index.html?Search=Search&isrc=USUAN1600048
License: Creative Commons Attribution 4.0 — https://creativecommons.org/licenses/by/4.0/
Changes: looped six times with 4 s crossfades, trimmed, faded in and out,
and levelled to the narration: low under the voice, up at each chapter
transition.
