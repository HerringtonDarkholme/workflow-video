# nippo starter

A video project for [nippo](https://herringtondarkholme.github.io/nippo/), the video library
for [hd](https://github.com/HerringtonDarkholme/hd-lang): a five-second video, a title over a
ribbon of light and a frame counter, in its own font, with tests. A video is an hd program, and
every frame is a function of time, drawn on the GPU.

## Start

You need [hd](https://github.com/HerringtonDarkholme/hd-lang) 0.0.11 or later, `ffmpeg`, and a
GPU (Metal, Vulkan or DX12).

```sh
hd new -t HerringtonDarkholme/nippo-starter my-video
cd my-video
hd fetch      # nippo, and its prebuilt renderer for this machine
hd test
hd run --release -- render hello --out hello.mp4
```

Or press **Use this template** on GitHub, clone your copy, and start from `hd fetch`.

`hd fetch` downloads nippo and the renderer built for your machine (macOS on Apple silicon and
Intel, Linux on x86_64 and arm64). `hd.sum` already holds each renderer's hash, so a download that
doesn't match is refused. Commit `hd.sum`.

On other platforms, no release carries a renderer, so build one from nippo's source:
[getting started](https://herringtondarkholme.github.io/nippo/docs/getting-started.html#on-another-platform)
shows how.

## Work on it

```sh
hd run --release -- list                                     # the videos
hd run --release -- check hello                              # the video's checks and shaders
hd run --release -- still hello --at 2000 --out frame.png    # one frame, at 2 s
hd run --release -- sheet hello --every 500 --out sheet.png  # a frame every 500 ms
hd run --release -- render hello --out hello.mp4             # the video
```

Look at a frame or a sheet after each change; render when the frames are right.

| File | What |
| --- | --- |
| `src/hello.hd` | the video: its scene, its fonts, its project, and tests |
| `src/main.hd` | the command line: nippo's commands over the videos it lists |
| `hd.toml` | the nippo dependency, and what the program may reach |
| `hd.sum` | the hashes of nippo and its renderer; commit it |
| `fonts/` | Figtree, the font the text names, and its license |

To add a video, write `src/intro.hd` with its own `project()` and list it in `src/main.hd`:
`command_line!([hello.project(), intro.project()])`. Fonts, images, footage, sound and SVG are files
of the project, read once before the first frame:
[getting started](https://herringtondarkholme.github.io/nippo/docs/getting-started.html) shows how,
and the [design](https://herringtondarkholme.github.io/nippo/docs/design/index.html) covers the API.

## With an AI agent

Most agents don't know hd yet, so the project carries two skills in `.agents/skills/`: `hd-lang`
for the language and `nippo` ([nippo-skill](https://github.com/HerringtonDarkholme/nippo-skill)) for videos. `.claude/skills/` links to them for Claude Code, and
[AGENTS.md](AGENTS.md) tells any agent how to work here. Ask for the video you want.

`npx skills update` brings both skills up to date; `skills-lock.json` records their versions.
