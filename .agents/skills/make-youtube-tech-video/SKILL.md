---
name: make-youtube-tech-video
description: Research, plan, script, storyboard, produce, review, render, and package evidence-grounded YouTube technology videos, including explainers, tutorials, reviews, engineering case studies, and source-code analysis. Use for YouTube audience research, evidence and claim maps, narration, captions, segmented TTS, two-track scripts, nippo scenes, thumbnails, metadata, publishing checks, and post-publication review.
---

# Make a YouTube Technology Video

Build each video around a question and a verified payoff, not around slides, feature lists, or whatever source material happens to be available. Keep factual, editorial, temporal, and visual authority separate so an episode remains maintainable after revisions.

## Preserve the Miku Teach Tech channel identity

The channel name is **Miku Teach Tech**. Its core promise is: **Miku makes complex tech click.** Treat it as a broad technology channel rather than an AI-only channel. Suitable subjects include software, developer tools, open-source projects, research papers, AI, and the systems behind everyday technology.

Make each episode clear, visual, carefully researched, and enjoyable. Use real examples and source code when they help the audience understand how something works, with light humor that supports the explanation. Keep the first sentence of channel and profile copy concise and strong because YouTube may show it without the rest of the description.

Use this approved channel description as the default unless the user requests a platform-specific adaptation:

> Miku makes complex tech click.
>
> Explore software, developer tools, open-source projects, research papers, AI, and the systems behind everyday technology—through clear visuals, real examples, source code, careful research, and a little humor.
>
> Come curious. Leave understanding how it works.
>
> *Miku Teach Tech is an independent, fan-made channel.*

## Load the relevant guidance

- Read [research-and-evidence.md](references/research-and-evidence.md) before researching a topic, product, repository, paper, competitor set, or claim.
- Read [formats.md](references/formats.md) before choosing an episode shape or outlining. For a paper, also read [paper-explainer.md](references/paper-explainer.md).
- Read [spoken-language-and-host-voice.md](references/spoken-language-and-host-voice.md) before defining a host persona, choosing a narration voice, localizing technical material, or rewriting a manuscript for style.
- Read [retention-and-packaging.md](references/retention-and-packaging.md) before designing the opening, pacing, title, thumbnail, chapters, CTA, or series identity.
- Read [platform-and-publishing.md](references/platform-and-publishing.md) before relying on platform behavior, preparing a submission, or making compliance and rights claims.
- Read [project-layout.md](references/project-layout.md) before creating or reorganizing an episode in this repository.
- Read [motion-and-timing.md](references/motion-and-timing.md) before choosing or switching BGM, or changing scenes, narration clips, captions, highlights, transitions, or audio timing.
- Read [sound-effects.md](references/sound-effects.md) before placing, designing, leveling or reviewing sound effects.
- Read the `visual-storytelling` skill before writing scene descriptions or a two-track script, and before designing or reviewing any scene's visuals. The video is visual storytelling with narration, never slides with narration.
- Read [channel-look.md](references/channel-look.md) before using, adapting, or extending the `channel` package's look, props and motion.
- Use [scene-transition-map.md](references/scene-transition-map.md) when translating a locked script into scene boundaries.
- Read [generated-character-assets.md](references/generated-character-assets.md) before generating, editing, placing, or reviewing presenter or reaction art. This repository has a persistent character-art style authority recorded there; do not infer or replace that style from an episode prompt.
- Read [review-checklist.md](references/review-checklist.md) before declaring a preview, act, thumbnail, upload package, or final render complete.
- Also read the nearest repository `AGENTS.md`, and the `nippo` and `hd-lang` skills before writing code.

## Establish authority before writing

Use this hierarchy:

1. Verified primary sources and pinned versions are factual authority.
2. The approved spoken manuscript is editorial authority.
3. Measured segmented audio is temporal authority.
4. Structured timing data is the source for captions and visual cues.
5. Rendered frames are review evidence, never a replacement for the sources above.

Label each material claim as fact, external observation, demonstration result, inference, analogy, opinion, or joke. Never upgrade a demo into a benchmark, adoption into performance evidence, correlation into causation, a repository implementation into universal design advice, or an analogy into equivalence.

## Choose one primary format

Select the format by the viewer's promised outcome:

- **Paper explainer:** understand a problem, mechanism, guarantee, assumptions, and implications.
- **AI or technology explainer:** replace a fuzzy mental model with a causal one and expose trade-offs.
- **Tool guide:** complete a real task, understand failure modes, and know when the tool fits.
- **Tool review:** make a decision from declared criteria and reproducible demonstrations.
- **Source-code analysis:** follow a behavior through a pinned revision and extract design consequences.
- **Engineering case study:** explain what changed, why it changed, evidence of the outcome, and what remains context-specific.

Use a hybrid only when one format clearly owns the promise. State secondary sections explicitly so a topical hook does not misrepresent the actual video.

## Follow the production gates

Do not begin a later gate while an earlier one is materially undecided.

### 1. Direction and evidence boundary

Confirm audience, primary language, localization targets, one-sentence promise, topic hook, primary format, scope, non-claims, duration, freshness date, and required depth. Create the source ledger and claim map. Identify what must be tested or inspected rather than merely cited.

**Approval artifact:** direction brief, source ledger, claim map, and explicit non-claims.

### 2. Style

Confirm host persona, humor density, visual world, palette, typography, motion grammar, presenter policy, code/demo treatment, and mobile readability target.

**Approval artifact:** creative brief and visual-language sheet.

### 3. Causal outline

Choose the format spine from `formats.md`. Give every chapter one audience question, evidence or demonstration, mechanism, takeaway, and reason the next chapter is necessary. Select only formulas, code paths, features, or benchmarks that answer the central question.

**Approval artifact:** timed outline with section takeaways and logical transitions.

### 4. Narration manuscript

Write and approve the complete spoken manuscript without depending on visuals to repair missing logic. Audit sentence-to-sentence causality, terminology introduction, evidence labels, versions, limitations, and the final synthesis. A narration-language change reopens manuscript, subtitle, audio, timing, visual-cue, on-screen-copy, and render gates.

Keep spoken text and subtitle text separate. Only after narration approval, derive compact one-clause subtitle units.

**Approval artifact:** locked spoken manuscript and separate subtitle source.

### 5. Scene descriptions and the two-track script

Write what the audience hears beside what the audience sees happening, unit by unit, following the `visual-storytelling` skill. Choose the episode's metaphor world first, then translate every spoken unit into intent, visible state change, main focus, carry object, camera, asset need, and logical handoff. Reveal cause, transition, and result; do not begin each scene with the final diagram already complete. Test the visual track alone: with the sound off, a viewer should follow part of the explanation.

Create one transition-map row for every adjacent scene pair, including direct cuts. Create the asset manifest with source, license, prompt, generator, edits, and approval state.

**Approval artifact:** two-track script, metaphor map, cue table, transition map, and asset manifest. For a new visual idea, a short preview clip of one stretch beside the old version.

### 6. Audio and measured timing

Generate one narration clip per semantic spoken unit. Measure real duration and derive scene, caption, word-anchor, highlight, and animation timing from the clips. Regenerate only changed units. Keep narration, BGM, and sound effects on separate tracks and preserve designed audio effects.

Choose BGM by the scene's purpose and emotional intensity, using the shared audio library as a candidate pool. Plan musical handoffs as well as visual ones; retain narration alone when no track fits. Follow the selection, transition, and listening guidance in [motion-and-timing.md](references/motion-and-timing.md#7-select-and-mix-bgm-by-scene).

Place sound effects from the picture: inventory the visual events by type, give each type one sound, and give one only to big motions and the moments the narration stresses. Keep them semantic, short, leveled to one loudness and well under the voice, then verify on a voice-muted stem. See [sound-effects.md](references/sound-effects.md).

**Approval artifact:** segmented clips and canonical timing data.

### 7. nippo implementation

Implement cue-driven scenes and semantic transitions in hd with nippo. Every spoken unit must change visible information. Every frame is a pure function of time: drive motion from `now()`, `progress()`, `Track`, `Spring`, and cue times taken from spoken words (`Beat.t`), never from hand-typed seconds.

Use scale for emphasis, retain previously discussed items at readable contrast, keep the caption band clear, and maintain one dominant focus. Prefer one continuous world under a moving camera to a new layout per unit.

Use the `channel` package (`cine`, `props`, `look`, `kit`) rather than copying its pieces into the episode. Treat it as a vocabulary for staging the approved two-track script, not as layouts to reproduce.

Do not add generic chapter/unit progress bars, pagination counters, or decorative completion indicators. Use progress UI only when completion state is itself part of the explanation; otherwise spend that space on evidence, mechanism, or the current takeaway.

**Approval artifact:** locally reviewed scenes with representative stills and targeted frame-range renders.

### 8. Review, render, and packaging

Run project checks, inspect edited boundaries, verify phone readability (every line of code and every label reads in a still shrunk to 854×480; see the review checklist for sizes), and review with audio-only and visual-only passes. Treat factual overclaim, version ambiguity, unreproducible demo, caption mismatch, unsynchronized cue, black frame, overlap, render exception, or shared-element duplication as blocking.

Render the full video only when explicitly requested or at a reviewed milestone. Package the real payoff: concise title and thumbnail candidates, corrected captions, chapters, primary sources, version/date scope, corrections, audience and synthetic-content decisions, asset and music credits, an end-screen plan, and one relevant discussion prompt.

## Preserve reuse

- Keep every episode inside its own video folder; do not leak episode-specific paths into `channel/`, shared tooling, or skills.
- Prefer structured timing (`units.json`, the generated `narration.hd`), manifests, and reusable tasks over duplicated constants.
- Keep raw research snapshots with the episode; keep generalized method in this skill.
- Preserve user annotations and reviewed wording. Return to the earliest affected gate when revising.
- Do not claim there is a universal ideal duration, title formula, upload time, engagement weight, or visual style. Treat such choices as hypotheses to test on the channel's own data.
