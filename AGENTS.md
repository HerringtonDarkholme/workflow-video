# Working in this project

This is a workspace of [nippo](https://herringtondarkholme.github.io/nippo/) videos for the Miku
Teach Tech channel, written in hd.

- hd is a new language: read the skills in `.agents/skills/` before writing code.
  `hd-lang/SKILL.md` covers hd, and `nippo/SKILL.md` covers nippo videos.
- `make-youtube-tech-video` is how an episode is made, from research to release.
  `visual-storytelling` is how it looks: a two-track script (heard beside seen), visual metaphors,
  the host as an actor, semantic motion. Read it before scripting or designing any scene: these
  videos are visual storytelling with narration, never slides with narration.
- `channel/` is a library of what every video shares. `durable-execution/` is one video, and each
  new video is another folder beside it. The root `hd.toml` lists them all under `members`.
- Run a video's commands from inside its folder (`cd durable-execution`). nippo reads fonts,
  images, sound and footage relative to the folder `hd` runs in. `hd run -p NAME` from the root
  can't find them.

## The shared package: `channel/`

| Module | What |
| --- | --- |
| `look` | the palette, fonts, HUD bezel (`screen_frame`), panels, pills, code panels |
| `fx` | GPU transitions: `shatter`, `shatter_out`, `DISSOLVE`; `rnd` |
| `kit` | `Beat` and `rise` (word-cued timing), `Art`, `load_art`, `host`, `chibi`; headings, cards, checklists, chips, flows, small marks |
| `film` | a chaptered film's timing (`lead`, `tail`, `xfade`, `GAP`), caption `paginate`, `chapter_card`, `word_time` |
| `cine` | semantic motion: camera and shots on cue words, `travel`, `token_flow`, `spotlight`, `actor`, `callout`, `impact`, `morph`, `burn_front` + `stardust` |
| `props` | the metaphor objects, polished: parcel, receipt, cards, ticket, station, bookmark, slots, lane, counter, notebook, cabinet, folder, photo, envelope, alarm, lock, key, bubble ... |
| `material` | the shader that lights props: a `Sketch` of color and relief per part, lit with material grain, bevels, ink lines and a rim light |
| `sheet` | `metaphor_sheet` (every prop and motion primitive, moving) and `prop_bench` (the props at working size beside the host, for judging polish) |
| `intro` | the channel ident a film plays after its cold open; `seam` tests the cut into it |
| `tools` | the production pipeline for a video's tasks: manuscript, recordings, timeline, placeholders, subtitles and chapters (`release`), Freesound search (`freesound`), images through ffmpeg (`image`), keying art off blue or green (`chroma`) and host art off yellow (`cutout`), 16-bit WAV files (`wav`), the memory watchdog for model runs (`watchdog`, `hd run watchdog -- CMD`) |

Its files are `channel/fonts/`, `channel/assets/` (host art, badge, intro plate, sting and tag)
and `channel/voice/` (the series voice's reference). Its code reaches them through
`HOME = "../channel"`, so a video folder must sit beside `channel/`. The Python voice scripts are
in `channel/scripts/`. Run them from a video's folder, for example
`../../papers/projects/hd-intro/scripts/py.sh ../channel/scripts/tts.py synth`.
Narration uses `tts.py` (Qwen3-TTS 1.7B Base cloning the series reference; CAPITALS for
emphasis). Fish Audio S2 Pro was removed on 2026-12-21, but the Elysia film's takes are Fish's,
so its descriptions keep "Built with Fish Audio". Ask the owner before loading any voice model
(TTS, Whisper, the aligner), and run it under `hd run watchdog --`.

Move something into `channel/` when a second video needs it, not before. Something that names
one episode's subject (worker cards, its sound cues, its chapter titles) stays in that video.

## Each video

- Each video project is a module in the video's `src/` with a `project()`, listed in its
  `src/main.hd`. List `dep.channel.intro.project()`, `dep.channel.seam.project()` and
  `dep.channel.sheet.project()` and `dep.channel.sheet.bench_project()` there too, to render the
  intro, the metaphor sheet and the prop bench from that video.
- Tasks are in the video's `tasks/`, run with `hd run NAME` from its folder. Its `src/tools/`
  names its files (`voiceover/spoken-script.md`, `voiceover/units.json`, its `narration.hd`) and
  re-exports `dep.channel.tools`.
- A video's folders: `src/`, `tasks/`, `scripts/`, `assets/`, `voiceover/`, `speech/`
  (recordings), `docs/`, `release/`, `review/`, `tmp/`.
- Python is only for the voice models (in `channel/scripts/`). Sound and image scripts are hd
  tasks in a video's `tasks/`, with [num-hd](https://github.com/HerringtonDarkholme/num-hd) for
  the NumPy and SciPy parts: `hd run sfx` (elysia) and `hd run sound_design`
  (durable-execution) for sound effects, `hd run cutout` for host art. A video's own sound
  design stays with the video. Shared pieces (WAV files, images through ffmpeg, keying, the
  memory watchdog) are in `channel/src/tools/`.

## Add a video

1. Make a folder beside `channel/`, say `new-video/`, with `src/main.hd` and an `hd.toml` that
   grants what `durable-execution/hd.toml` grants (`Http = []` included: `Commands` needs it).
   Its dependencies are:

   ```toml
   [dependencies]
   nippo = "github.com/HerringtonDarkholme/nippo@0.2.5"
   channel = { path = "../channel" }
   ```

2. Add `"new-video"` to `members` in the root `hd.toml`.
3. Use the channel's `fonts()` from `dep.channel.look`. Load the host with
   `load_art!("assets/cover/key-art.png")`, where the path is the video's own cover. Pass the
   episode's name to `screen_frame` and `chapter_card`.

## The loop

- After every change: `hd check` and `hd test` (from the root, they cover every package), then
  `hd run --release -- check NAME` from the video's folder.
- Look before rendering: `hd run --release -- still NAME --at MS --out frame.png`, and open the
  PNG. Check the moments that matter: before a motion, during it, after it settles, and both
  sides of each cut. `sheet NAME --every MS` shows the whole video at once.
- Render only when the frames are right: `hd run --release -- render NAME --out NAME.mp4`.
- Text names a font family loaded in that video's `fonts()`. An unknown family falls back to a
  system font with no error, so look at a still. A change to `channel/` changes every video:
  look at a still of each one.
- Don't commit renders: `.gitignore` leaves out `*.mp4`, `*.png`, `*.wav` and every `tmp/`.
