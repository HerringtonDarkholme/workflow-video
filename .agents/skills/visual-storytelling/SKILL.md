---
name: visual-storytelling
description: Turn narration into visual storytelling for any explainer video, whatever its topic, art style or tool - a two-track script (what the audience hears beside what it sees happening), visual metaphors that make abstract ideas into persistent, well-polished physical objects, a host or character who acts in the world instead of presenting, semantic motion and cinematography, and the rhythm of visual change. Covers finding the mechanism, choosing and stress-testing a metaphor world, a cross-domain metaphor dictionary, the polish standard for every object, compositions, a mute-test review, and (for nippo projects) a toolkit of camera, motion, props and a material shader. Use when scripting, storyboarding, designing or reviewing scenes, when a video "feels like slides", when visuals don't match the content, or when building reusable props and motion.
---

# Visual storytelling

An explainer should be **visual storytelling with narration**, not slides with narration. A
slide restates the sentence: a headline, labelled boxes, a caption. A story shows the sentence
*happening*: something the viewer can watch move, change hands, fill up, break, come back.

This skill is the standard for every video in this workspace, whatever its subject (systems,
algorithms, maths, biology, economics) or look (painted, flat vector, 3D, papercraft, blueprint,
pixel art). Choose the look once per video or series, then keep it.

## The test

**Mute it.** With the sound off, a viewer should still follow part of the explanation: what
exists, who has what, what moved, what was lost, what survived. If the picture only makes sense
with the narration, it is a slide.

## Principles

1. **Animate the mechanism, not decoration.** Every motion is the idea moving: a request
   travels, memory fills, a value is copied, a process dies and drops what it held. Idle
   breathing, particles and build-ins do not count as change.
2. **Abstract things become persistent physical objects.** An object keeps its identity and
   moves: the same parcel leaves the code, sits in a worker's hands, falls when she dies. Never
   redraw "the same" thing as a new box in the next scene.
3. **One metaphor world per stretch, and keep it.** Map each concept to one object, keep the
   mapping, and let the world's own physics carry the logic (things held can be dropped; things
   filed survive; a newcomer arrives empty-handed). See the
   [metaphor dictionary](references/metaphor-dictionary.md).
4. **A character is an actor, not a news anchor.** If the video has a host or mascot, they do
   the work in the world: carry, hold, wait, fail, discover. Several copies can be several
   workers. Reactions come *after* their cause. Without a character, objects themselves act.
5. **Cinematography carries attention.** Push in to what matters, pull back to reveal context,
   track a moving object, jolt on an impact, match-cut from a symbol (a code line, a formula
   term) to the thing it makes. One continuous world under a moving camera beats a new layout
   per sentence.
6. **Color keeps meaning.** Give a handful of colors fixed roles for the whole video (for
   example: transient, durable, external, failure) and never spend them on decoration.
7. **Every metaphor is well polished.** A metaphor object is a crafted illustration, never an
   icon or a placeholder: an outline with a flat fill cheapens the idea. Whatever the style,
   each object needs:
   - a **material** with its texture: card, paper, metal, plastic, glass, fabric, wood;
   - **light that models its form**: a lit side, a shade side, rounded edges, a highlight, all
     from one key light shared by every object in the frame;
   - **identifying detail**, the specific features that make it *that* thing (a parcel's tape,
     flaps and shipping label; a cabinet's drawer fronts, label holders and handles; a clock's
     bells, ticks and hands);
   - an **edge treatment** in the art's own manner (an ink line, a rim light, a cel edge);
   - **grounding**: a contact shadow or a surface it rests on.

   Judge each at full size beside the host or the busiest object of the art: it must belong in
   the same picture. Build objects once, polished, and reuse them across videos.
8. **Text is a last resort.** Labels name objects (`order-42`, `pid 4172`); they do not restate
   the narration. Captions carry the words. A slammed-in phrase is for the one line to keep, at
   most once a chapter.
9. **Every word on screen reads on a phone.** Many viewers watch on a phone, where a 1080p
   frame shows about 850 px wide, so text shrinks to under half its size. At 1080p:
   - code the narration is about is at least **34 px** (36–40 for the one line that matters);
   - code on objects (a request slip, a tile, a terminal, a hover) is at least **28 px**;
   - any label, caption, tag or value a viewer needs is at least **24 px**.

   Scale these with the frame height for other landscape sizes. A vertical short fills the
   phone's width, so use the same pixel sizes or larger. Measure the size as drawn on screen,
   after the camera's zoom, not in world coordinates.

   Big text doesn't fit dense layouts, so cut rather than shrink:
   - A code card shows only the lines being spoken, about 8 at most. Fold the rest into `…`,
     or scroll and zoom onto the lines as they are said, and keep the code real.
   - Stage labels one after another instead of piling them up.
   - Show fewer bars, rows or columns, and make the objects bigger to match.

   Smaller text is allowed only as texture that carries nothing the viewer needs (a wall of
   code whose point is its length, machine-code bytes). Then a big label says what it means.

## Rhythm and composition

- A meaningful visual change every **3–6 s**: a new object, a move, a state change, a reaction.
- A bigger change of composition every **10–20 s**: camera to a new place, a new world, a split.
- Alternate six compositions:
  - **Presentation:** the host faces us with one clean idea.
  - **World:** wide, the metaphor's whole place, the camera free.
  - **Microscope:** pushed in on one mechanism: a symbol, a slot, a token.
  - **Character:** the host acts or reacts; the emotional beat.
  - **Comparison:** two worlds side by side; same event, different outcome.
  - **Impact:** one phrase or one consequence, full frame, briefly.

## Workflow

1. **Find the mechanism.** For each idea: what physically happens? Which things exist, who
   holds them, what moves, what is lost, what survives, what waits?
2. **Choose the metaphor world.** Start from the dictionary or invent one whose physics obeys
   the same rules. Write the mapping at the top of the script. Stress-test it: list what the
   world implies that is false, and either avoid showing it or say where the metaphor breaks.
3. **Choose the look** if the series hasn't: one art style, one key light, one palette with
   fixed meanings, matched to the host's art.
4. **Write two tracks**, unit by unit: what the audience hears beside what it sees happening,
   with the cue word for each visual change. Design the visuals with the narration, never after
   it. Format and examples: [two-track-script.md](references/two-track-script.md).
5. **Block the camera**: a shot list keyed to cue words.
6. **List the objects** the stretch needs and build or polish each to the standard above before
   animating; check them together on one "prop bench" frame beside the host.
7. **Build the scene**: one world in world coordinates, every motion cued from spoken words,
   shown through the camera.
8. **Look before rendering**: stills before, during and after each motion; a tiled sheet of the
   whole stretch; then a short preview clip of one stretch beside the old version, never a full
   build for a visual idea. Shrink the stills of each scene's busiest moments to phone size
   (854×480 for a landscape frame) and read every line of code and every label there.
9. **Review** with the checklist.

## Review checklist

- [ ] The mute test passes for the stretch.
- [ ] Every object keeps its identity while on screen; nothing pops out and back as a copy.
- [ ] Each concept maps to one object for the whole stretch.
- [ ] The character *does* something in each of their scenes, and reacts after the cause.
- [ ] Visual change every 3–6 s; composition change every 10–20 s.
- [ ] Each camera move has a reason: reveal, follow, focus or jolt.
- [ ] Colors keep their meaning.
- [ ] No headline restates the narration; labels only name objects.
- [ ] Captions and essential information don't collide.
- [ ] Every line of code and every needed label reads in a still shrunk to 854×480: code
      ≥ 34 px, code on objects ≥ 28 px, labels ≥ 24 px at 1080p, as drawn after the camera's
      zoom; no code card over about 8 lines.
- [ ] The metaphor says nothing false, or the breakage is called out.
- [ ] Every object is polished: material, modelled light from the shared key, identifying
      detail, edge treatment, grounding. A full-size crop of each sits with the host's art and
      reads as a crafted object, not an icon.

## Implementing it

Build with the workspace's `channel` package: read
[nippo-toolkit.md](references/nippo-toolkit.md) for its camera, motion, props and material
shader, and [nippo-pitfalls.md](references/nippo-pitfalls.md) before building a
world-and-camera scene. A new prop or motion goes into `channel/`, polished to the standard
above, so every video shares it.
