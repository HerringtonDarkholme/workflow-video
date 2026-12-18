# A nippo toolkit: camera, motion, props, material

How the principles are built in this workspace: the shared `channel` package (`cine`, `props`,
`material`) implements all of it, and every video depends on it. Extend the package rather than
drawing one-off props or motion inside a video.

Everything is a function of time. Cue times come from spoken words, so a re-recorded line moves
its visuals with it. The workspace has two review projects: `metaphor_sheet` (every prop and
motion primitive, moving) and `prop_bench` (the props at working size beside the host, where
polish is judged).

## The scene skeleton

```hd
use dep.channel.cine.{Move, Shot, actor, camera, pick, travel}
use dep.channel.kit.{Beat, norm}

fn video(art: Art, voice: VoiceTrack) -> Video:
    lead := ms(600)
    length := lead + voice.duration + ms(1200)
    b := Beat {
        dur: length,
        starts: [for w in voice.words => lead + w.span.start],
        keys: [for w in voice.words => norm(w.display)],
    }
    c := cues(&b)                  # a struct of Times: c.dies = b.t("dies") ...
    cam := camera(
        Shot { x: 640.0, y: 380.0, zoom: 1.6 },
        [Move { start: c.runs, over: ms(1600), to: Shot { x: 900.0, y: 560.0, zoom: 1.0 } }],
        shakes=[(c.dies, 10.0)],
    )
    clip := Clip::from_view(length, fn():
        canvas(W, H):
            stage()
            cam.view(world(c, art))     # world coordinates, under the camera
            screen_frame(...)           # screen overlays after, outside it
            caption_bar(...)
    )
```

Pass the cues struct and `Art` **by value** to the drawing functions; see
[nippo-pitfalls.md](nippo-pitfalls.md).

## Text size on a phone

The sizes in the skill's rule 9 are pixels on the final 1920×1080 frame. Text drawn inside
`cam.view(...)` is scaled by the shot's zoom, so a 28 px label in world coordinates is 45 px
under `zoom: 1.6` and 17 px under `zoom: 0.6`. Check the size at the widest shot that shows it.
Keep the minimums as named constants in the video's look module, and use them instead of literal
sizes (Elysia's `src/stage/look.hd` has `CODE`, `CODE_SM` and `LABEL`). A helper with a
`size=` default only helps where callers leave it out, so search the scene files for every
explicit `size=` below the floor.

Check a scene at phone size from its stills:

```sh
hd run --release -- still NAME --at MS --out tmp/s.png
ffmpeg -v error -y -i tmp/s.png -vf scale=854:480 tmp/s-phone.png   # then open it
```

For a whole render, take frames with `ffmpeg -ss SECONDS -i film.mp4 -frames:v 1 -vf
scale=854:480 f.png`. Don't judge legibility from a `sheet`: its tiles are smaller than any phone.

## `cine`: motion

| Need | Call |
| --- | --- |
| camera that glides between shots on cue words, with jolts | `camera(first, [Move {start, over, to: Shot {x, y, zoom}}], shakes=[(at, px)])`, then `cam.view(world)` |
| a value that holds, then eases to each new value | `glide(first, [(start, over, value)])` (a move that starts early cuts the last short) |
| a point that does the same | `travel(first, [(start, over, point)])` |
| springy appearance, 0 → ~1.05 → 1 | `pop(start)` |
| a flare: 0 → 1 → 0 | `pulse(at, rise=, hold=, fall=)` |
| a pose that changes on a word | `pick([(t0, art.curious), (cue, art.oops)])` |
| idle float | `bob(seed=, amount=, rate=)` |
| something let go | `drop(start, seed=)` → `.dy`, `.spin`, `.left` |
| a point along a polyline | `along(points, f)` |
| a route drawn on | `draw_on(points, f, color=, dash=)` |
| a stream of messages or work | `token_flow(points, start, every, count, over)`, `arrived(...)` |
| where a moving thing has been | `trail(track)` |
| dim all but one place | `spotlight(x, y, w, h, amount, reach=)` |
| a character in the world | `actor(pose, x, feet, width, enter)` |
| a label pinned to a point | `callout(target, label_at, words, start)` |
| the one line to keep | `impact(words, cx, cy, size, start)` |
| two sides of a comparison | `.clip_path(side(x0, x1))` per world, `divider(x, shown)` |
| a box becoming another | `morph(Area, Area, f)` |
| an exploded view | `apart(home, centre, amount, push)` |
| the object a code line makes | `code_spot(panel_x, panel_y, size, line, col)` as `travel`'s start; `code_area(...)` as `morph`'s start |
| something dies | `actor(...).shade(DISSOLVE, params=[burn_front(start, over, x, w), 60.0])` while the burn runs, plus `stardust(x, y, w, h, start, over)` |

## `material`: polish through one shader

Props are drawn into a `Sketch`, part by part. Each part goes in twice: its color, and its
relief (how high it stands, what it's made of). `Sketch.draw` runs one WGSL kernel (`LIT`) over
both. The kernel derives normals and rounded bevels from the relief and adds each material's
grain. It lights the part with a key, a fill and a specular highlight, occludes the creases,
draws an ink line where height steps, and adds a rim light in the meaning color. Every prop then
shares one light.

```hd
let mut k = Sketch {}
k.fill(front, linear(x, y, x, y + h, [hex("#CF9E63"), hex("#B5824B")]), card(0.6))
k.fill(tape_strip, solid(hex("#EFD9A8")), tape(0.66))          # higher: an edge, a highlight
k.fill(label, solid(hex("#FBF7EC")), paper(0.7))
k.words("order-42", lx, ly, size, hex("#2C2A26"))              # printed: color only
k.print(barcode_bar, hex("#2C2A26"))
group:
    contact(cx, floor, w)                                      # grounding
    k.draw(light=Light { rim: color, bevel: w * 0.035 })
```

Materials: `card`, `paper`, `metal`, `plastic`, `tape`, `glass`, and `lamp` (unlit, for lights).
Height steps make edges: give a raised part a higher `height` than what it sits on. Use
gradients in the color for form (lit top, shaded side) and keep detail printed (`print`,
`words`) so it sits flat on its surface.

## `props`: objects

`parcel`, `receipt`, `cards`, `ticket`, `key` (things held) · `station`, `bookmark`, `slots`,
`lane`, `counter` (where work happens) · `notebook` (`open`, `lines`, `written`), `cabinet`,
`folder`, `photo` (where things are kept) · `envelope`, `alarm`, `zzz`, `lock`, `bubble`,
`question`, `ghost_box` (signals). All draw in world coordinates, centred or cornered as their
doc comments say, through `material`, and take a `color` that carries meaning: it rims the prop
and marks it (a label stripe, a tab, a stamp) while the prop keeps its own material colors.

## Adding a piece

Add a prop or primitive to `channel/` when it recurs with a stable meaning:

1. A doc comment that says what it draws **and what idea it stands for**, drawn through
   `Sketch` to the polish standard: material, form, identifying detail, edges, grounding.
2. Its parameters in world units; time comes in as `Time` cues or 0 → 1 amounts, not frames.
3. A row in the [metaphor dictionary](metaphor-dictionary.md) if it's a new idea, a cell in
   the sheet, a place on the bench, and a line in the module header.
4. A still of `prop_bench` (full size, beside the host), of `metaphor_sheet`, and of every video
   that uses it.
