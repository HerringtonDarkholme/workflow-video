# Motion, timing, audio, and visual guide

## 1. Use a single timing hierarchy

Use this authority order:

`measured audio clips -> spoken units -> scenes -> captions -> visual cues`

Assign a stable ID such as `s13-u04` to every spoken unit. Store at least its clip path, spoken text, caption text, measured start, measured end, and optional word anchors. Make components read this data instead of duplicating absolute seconds.

Generate separate clips by semantic unit. This enables local regeneration, intentional pauses, reliable caption timing, and precise visual synchronization. Keep music and sound effects on independent tracks.

For a list containing multiple words inside one spoken unit, anchor each item to the word or phrase within the clip. Do not divide the subtitle duration evenly and call that speech synchronization.

## 2. Make every scene a state machine

Define each scene as observable states, for example:

`normal -> fault -> intervention -> residual fault -> principle`

or:

`provider present -> dependent bound -> provider withdraws -> dependent pauses -> rebind -> active`

For each spoken unit, specify:

| Field | Meaning |
|---|---|
| Intent | The sentence's logical job. |
| Visual change | The new state or transition it causes. |
| Main focus | The one object viewers should read. |
| Carry object | The object that motivates or visually connects to the next beat. |

Require a meaningful information change within any long static stretch. Background breathing, particles, and idle zoom do not count.

## 3. Animate state changes, not decorations

Give new elements a short frame-driven entrance: opacity, translate, and a small scale settle. Do not render the item at full size for one frame and only then begin its entrance.

Give disappearing elements an exit when disappearance is meaningful. For a disabled component, interpolate the color to its disabled state and add a brief restrained shake. For reactivation, reverse the color loss, add a clean pulse, and settle without moving neighboring layout.

Use transform scale for emphasis. Keep the layout box fixed. Center content explicitly (`center_in`) and verify that scaling, mixed Chinese/Latin fonts, and long labels do not shift text off center.

Keep previous list items at normal readable contrast after their turn. Only remove glow and scale. Lower opacity only when the data itself is inactive, invalid, historical, or intentionally de-emphasized for a new full-screen focus.

## 4. Synchronize by speech

Start an anticipatory visual 2–5 frames before the associated word when it helps attention. Reach full highlight as the word is spoken. Begin settling near the phrase end.

Use audio anchors for:

- list-item highlights;
- keyword enlargement;
- strikethrough animations;
- mount/unmount or effect/cleanup appearances;
- formula symbol-to-language morphs;
- status transitions such as deactivate and reactivate.

Use subtitles only as a reading layer. Never use the full subtitle interval as a proxy when it contains two or more separately spoken concepts.

## 5. Choose transitions semantically

Default to a direct cut with a subtle local exit/entry. Do not add an extra `scene -> transition -> scene` segment.

- Within one proof or mechanism, carry motion or an object forward for a fast continuation.
- Between related concepts, use a brief wipe, page, replace, or diagram re-layout.
- At a genuine act change, use a clearer chapter treatment that still occupies existing scene time.
- Use a shared-element transition only when the exact semantic object exists in both layouts.

For shared elements, maintain single ownership:

1. Render the object in the source layout.
2. Move and resize it toward the target geometry.
3. Hand ownership to the target layout on the next frame.
4. Never crossfade two visible copies.

Avoid global sweep lines, generic glitch overlays, or chapter cards that leave the old scene visible beneath them. A transition should reveal the destination or preserve an actual object, not add an unrelated visual layer.

Do not add transition duration to the timeline unless the editorial timing explicitly includes it. Prefer overlapping exit and entry inside adjacent scene bounds.

### Record every scene boundary

Create a scene transition map before implementation. Add exactly one row for every adjacent scene pair, including ordinary hard cuts. Use [scene-transition-map.md](scene-transition-map.md) as the template.

Record two separate decisions:

- **Logical handoff:** the unresolved question, conclusion, object, or contrast that makes the next scene necessary.
- **Visual handoff:** how the current layout becomes the next layout.

Do not write “transition” as a visual decision. Name the actual behavior: `direct cut`, `source exits while destination enters`, `object continues moving`, `page replace`, `wipe revealing destination`, or `single-owner shared element`.

The map is a design record, not a request to add a third scene. Implement the boundary inside the outgoing and incoming scenes unless the timeline explicitly contains a genuine chapter beat.

## 6. Balance presenter and information

Use one large presenter image per act as a rough ceiling, not a quota. Let it establish the chapter, react to a major surprise, or reset attention. Put meaningful diagrams or claims in the negative space; a character scene cannot become “a wallpaper plus subtitles.”

Use transparent chibi reactions for brief confusion, contempt, relief, or overload. Keep them small, remove backgrounds, and time the expression after the triggering information. Avoid one on every slide.

Lock character identity before generating variants. Keep hair, glasses, headphones, outfit, age presentation, and color palette consistent. Generate art without text or logos, then typeset exact text and official logos deterministically in nippo or image compositing.

## 7. Select and mix BGM by scene

Choose music for the scene's purpose, emotional intensity, and reading load. A calm explanation, an active demonstration, a comic pause, and a result reveal may need different treatment. A scene can also use narration alone: lower or stop BGM when no candidate fits, when dense code needs attention, or when silence makes a pause more effective. Do not force continuous music or a new track at every visual cut.

Start with the music library in the sibling papers repository, `../papers/shared/assets/audio/` from this repository's root (`README.md`, `manifest.json`, `audition.html`); copy attribution from its `CREDITS.md` for tracks actually used, and copy the cut a video uses into that video's `assets/audio/`. The catalog's scene suggestions are candidates, not proof of listening approval. Audition the intended excerpt under the actual narration before settling on it. Keep the shared originals intact; episode-specific cuts and mixing belong to that episode. Confirm source and reuse terms for any additional music before importing it.

### Plan musical handoffs

- Keep a track running across related scenes when it supports the same idea. Switch at a meaningful change in subject, energy, or mood, preferably at a musical phrase boundary that fits the measured narration timeline.
- Choose explicitly between continuation, crossfade, fade-out then fade-in, or a deliberate stop. Crossfade compatible excerpts; use a short quiet gap when overlapping rhythms or harmonies clash. Reserve abrupt stops for intentional emphasis and check for clicks or accidental truncation.
- Match perceived loudness between tracks and leave headroom during overlaps. Do not assume equal gain values produce equal loudness. Pick fade lengths by listening to the actual excerpts, not a universal preset.
- Do not stretch narration or add scene time merely to finish a musical phrase. Trim or fade the music to the approved timing. Loop only after checking the join; a full MP3 is not automatically a seamless loop.

Record the selected asset ID, source hash, excerpt bounds, speech/scene anchors, gain, fades, and any intentional BGM-free intervals in episode-owned structured audio cues. Derive implementation timing from the canonical measured timeline; avoid independent hard-coded scene seconds.

### Review the mix

- Keep narration clips independent and sample-aligned. Preserve intentional voice effects when regenerating clips.
- Lower or duck BGM so technical terms stay clear; avoid distracting volume pumping between short spoken phrases.
- Listen through each changed entrance, switch, loop, and stop with surrounding narration. Check for loudness jumps, clashing overlaps, clipped musical phrases, unwanted silence, and interference with speech. Review a short affected range rather than rerendering the whole video.
- Distinguish successful decoding from listening review. Record unreviewed mixing honestly; do not declare scene suitability from metadata alone.
- Credit used music and actual edits, and disclose synthesized voice or generated imagery where appropriate.
- Sound effects have their own rules (placement, design, loudness and the stem check): see [sound-effects.md](sound-effects.md).

## 8. Render economically

During iteration:

- render stills at the beginning, middle, and end of the changed state;
- render a short range around scene boundaries;
- inspect mobile-scale readability and subtitle-safe areas;
- run compile, cue, highlight, and timeline audits.

Render the full video only when requested or after a milestone passes local review. Keep the final output under a new filename unless overwriting was explicitly requested.
