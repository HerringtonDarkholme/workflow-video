# Miku Teach Tech videos

Videos for the Miku Teach Tech channel, made with [nippo](https://herringtondarkholme.github.io/nippo/),
the video library for [hd](https://github.com/HerringtonDarkholme/hd-lang). Every frame is a
function of time, drawn on the GPU.

| Folder | What |
| --- | --- |
| `channel/` | the library every video shares: the look, fonts, host art, transitions, scene parts, the channel intro, and the production tools and voice scripts |
| `durable-execution/` | "Durable execution", a 22-minute explainer, and its four shorts |

The root `hd.toml` is the workspace: it lists the packages, and `hd.sum` records the hashes of
nippo and its renderer for all of them. Commit `hd.sum`.

## Start

You need [hd](https://github.com/HerringtonDarkholme/hd-lang) 0.0.11 or later, `ffmpeg`, and a
GPU (Metal, Vulkan or DX12).

```sh
hd fetch      # nippo, and its prebuilt renderer for this machine
hd check      # every package
hd test
```

## Work on a video

Run a video's commands from its folder: nippo reads fonts and assets relative to it.

```sh
cd durable-execution
hd run --release -- list                                                   # its videos
hd run --release -- check durable_execution                                # checks and shaders
hd run --release -- still durable_execution --at 40000 --out frame.png     # one frame, at 40 s
hd run --release -- render durable_execution --out durable_execution.mp4   # the video
hd run timeline                                                            # a task in tasks/
```

To start a new video, see "Add a video" in [AGENTS.md](AGENTS.md).

## With an AI agent

Most agents don't know hd yet, so the workspace carries skills in `.agents/skills/`: `hd-lang`
for the language and `nippo` ([nippo-skill](https://github.com/HerringtonDarkholme/nippo-skill))
for videos. Two more are the channel's own: `make-youtube-tech-video` (making an episode, from
research to release) and `visual-storytelling` (two-track scripts, visual metaphors, semantic
motion). `.claude/skills/` links to them for Claude Code, and [AGENTS.md](AGENTS.md) tells any
agent how to work here.

`npx skills update` brings `hd-lang` and `nippo` up to date; `skills-lock.json` records their
versions. The channel's own two skills live only here.
