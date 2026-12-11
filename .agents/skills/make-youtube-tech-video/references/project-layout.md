# Repository project layout

This repository is an hd workspace. `channel/` is the library every video shares; each video is a
folder beside it, listed under `members` in the root `hd.toml`. The root `AGENTS.md` has the
commands and the steps to add a video.

```text
<video>/
├── hd.toml                   package: nippo and `channel = { path = "../channel" }`
├── src/main.hd               the projects nippo's CLI can list, check, still and render
├── src/<episode>/            scenes, film timing, narration.hd (generated), the episode's kit
├── src/tools/                names the episode's files; re-exports dep.channel.tools
├── tasks/                    `hd run NAME`: narration, timeline, package, cues ...
├── docs/                     direction brief, source ledger, claim map, storyboard, two-track script
├── voiceover/                spoken-script.md (the one approved spoken source), units.json
├── speech/                   measured narration clips (ignored)
├── assets/                   cover art, the episode's sound effects and music cuts
├── scripts/                  the episode's sound design and render helpers
├── release/                  subtitles, chapters, description
├── review/                   review stills and notes
└── tmp/                      ignored scratch, stills and preview clips
```

Run a video's commands from inside its folder: nippo reads fonts, images, sound and footage
relative to the folder `hd` runs in. `channel` code reaches its own files through `HOME`
(`../channel`), so a video folder must sit beside `channel/`.

Move code into `channel/` when a second video needs it, not before. Something that names one
episode's subject (its worker cards, its sound cues, its chapter titles) stays in that video.
Never move an episode's assumptions or hard-coded cue IDs into shared code.

## Create a video

Follow "Add a video" in the root `AGENTS.md`: a folder with `hd.toml` and `src/main.hd`, the
folder added to the workspace `members`, the channel's `fonts()`, `load_art!(cover)` and the
episode's name passed to `screen_frame` and `chapter_card`. Fill the direction brief, claim map
and creative brief before replacing the placeholder project.

## Name and version artifacts

- Use a stable lowercase folder name for the video.
- Pin paper, product, model, tool, and repository versions in the source ledger.
- Give mutable Markdown and structured editorial sources stable semantic filenames. Do not create `v1`, `v2`, `v3`, `final`, `final2`, `current`, or date-suffixed copies for history; use Git history and record workflow status inside the document when needed.
- Designate exactly one approved spoken source. Delete generated Markdown mirrors and superseded review notes once their conclusions are incorporated; keep reproducible checks as tasks, tests or structured data.
- Write final renders to explicit versioned filenames. Renders, stills and WAVs are ignored by Git.
- Source-control manifests, prompts, timing, captions, and small reference assets required to reproduce editorial decisions.

## The loop

After every change: `hd check` and `hd test` from the root, then `hd run --release -- check NAME`
from the video's folder. Look before rendering (`still NAME --at MS`, `sheet NAME --every MS`),
and render only when the frames are right.
