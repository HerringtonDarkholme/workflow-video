# Pitfalls building a world under a camera

Each of these cost a round of debugging while building a world-and-camera scene and a prop library.

## A `Child` belongs to the block that drew it

`actor(...)`, `text(...)` and the rest add a node to the current block and return a handle to
*that position*. Modify it only in the block that drew it.

```hd
# wrong: drawn in the function's block, modified inside group: (a panic, index out of bounds)
body := actor(pose, x, feet, w, enter)
group:
    body.shade(DISSOLVE, params=[front, 60.0])

# right: draw it where you shade it
group:
    actor(pose, x, feet, w, enter).shade(DISSOLVE, params=[front, 60.0])
```

## A `group:` block can't be chained on the next line

```hd
g := group:
    ...
g.scale(s, about=.Some(p)).opacity(shown)
```

## `group:` is a closure: no reference parameters inside

A drawing function that takes `c: &Cues` and reads `c` inside `group:` fails with
`local-reference-escapes`. Take small structs (cues, `Art`, a `Track`) by value.

## `DISSOLVE` keeps what is left of its front

Pixels left of `param(0)` stay, with a hot rim; pixels right of it burn to grains. A burn sweeps
right to left: `burn_front` already does, and `stardust` times its motes to match. A front that
sweeps the other way erases the thing at once and then *restores* it.

## Centre text with `center_in`

`text(..., max_width=, align=.Center)` doesn't centre a single line. Use
`text(...).center_in(w, h).translate(x, y)`.

## A world wider than the screen

`Check::text_inside_canvas()` fails as soon as the camera pans past text. Use
`Check::no_missing_glyphs()` for camera scenes and look at stills instead.

## Names that shadow the prelude

`box` is a prelude name: a local called `box` is an error. `card`, `span` and `cell` are free.

## Looking

- Tile stills every 1.5 s into a sheet (`ffmpeg ... -vf "scale=480:270,tile=4x3"`), then look at
  both sides of every cue: before, during and after each motion.
- Stills of the same frame differ slightly run to run (GPU noise): compare by eye, not bytes.
- Tune with stills and a short preview clip; never a full film build for a visual idea.

## Sketches and shaders

- A `Sketch` is built with `&mut self` methods: bind it `let mut k = Sketch {}`.
- A `##` doc comment inside a function body is an error; use `#`.
- A module-level `let` (a WGSL string) must be defined above the functions that use it.
- A shader's inputs arrive premultiplied in working (linear) space: to read a value encoded
  in a color, divide by alpha and convert with `display(...)`.
- Text has no relief unless you add it (`raised`); printed words sit flat and get no ink line.

