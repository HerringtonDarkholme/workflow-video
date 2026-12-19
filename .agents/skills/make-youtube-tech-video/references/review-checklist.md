# Review checklist

## Stage-gate integrity

- [ ] Confirm direction and evidence boundaries before writing the long-form script.
- [ ] Confirm host and visual style before designing scenes or generating character assets.
- [ ] Confirm the causal chapter outline before drafting the full narration.
- [ ] Lock the spoken manuscript before converting it into scene descriptions.
- [ ] Approve scene descriptions and asset needs before generating final TTS or implementing scenes.
- [ ] Derive timing from measured clips rather than forcing audio into preassigned scene lengths.
- [ ] Avoid solving an editorial problem with extra motion or a technical problem with rewritten claims.

## Editorial

- [ ] State the audience promise within the opening section.
- [ ] Establish the hook with enough context to understand the incident.
- [ ] Give every paragraph a causal reason to follow the previous one.
- [ ] Introduce specialist terms only after the viewer knows the problem they solve.
- [ ] End every major section with a named concept or reusable takeaway.
- [ ] Reconcile the conclusion with the opening hook.

## Evidence

- [ ] Trace every technical claim to a primary source, direct inspection, or an explicitly labeled inference.
- [ ] Display theorem assumptions, benchmark conditions, demo setup, and version scope with the result they constrain.
- [ ] Preserve version differences and evidence type.
- [ ] Avoid claiming that a related project, tool, or approach was tested or proven when it was only motivation, application, adoption, or future work.
- [ ] Keep analogies and jokes visibly separate from factual claims and demonstrations.

## Voice, captions, and cues

- [ ] Use one audio clip per semantic spoken unit.
- [ ] Confirm pronunciation of abbreviations and English technical words.
- [ ] Verify every clip path, measured duration, and scene assignment.
- [ ] Keep captions as short one-line clauses whenever possible.
- [ ] Verify caption text and audio meaning match even when wording differs.
- [ ] Anchor every list highlight and keyword emphasis to spoken audio.
- [ ] Preserve required sound effects after any voice regeneration.

## Sound effects

- [ ] Every sound is on a big visual motion or a moment the narration stresses. No label, chip or caption appearing gets one, and no code panel expanding.
- [ ] The same kind of motion has the same sound everywhere, and paired outcomes have paired sounds.
- [ ] Each sound lands on the frame where its motion lands (checked on stills at the onsets of a voice-muted stem).
- [ ] Every cue is tied to a scene beat, and a cue whose beat never plays fails the build.
- [ ] Files are leveled to one loudness with peaks capped; the loudest effect sits about 13 dB under the voice. Nothing startles.
- [ ] Recordings are CC0 and credited; musical sounds are in the music bed's key.
- [ ] Keep animation triggers independent from translated caption wording when an episode may be localized.
- [ ] Export upload captions from the same measured JSON used by the composition.

## Visuals

- [ ] Watch with the sound off: the visual track alone explains part of the idea (see the `visual-storytelling` skill's review).
- [ ] No stretch reads as a slide: a headline restating the narration over labelled boxes.
- [ ] Abstract things are persistent objects that keep their identity and move, not boxes that fade in.
- [ ] A meaningful visual change every 3–6 s, and a bigger change of composition every 10–20 s.
- [ ] Give every spoken unit a meaningful visual response.
- [ ] Show cause, state transition, and result rather than the final state only.
- [ ] Animate all meaningful entries and exits.
- [ ] Keep emphasis transforms from changing layout.
- [ ] Keep completed list items readable.
- [ ] Maintain one dominant focus.
- [ ] Keep type within containers and inside safe areas.
- [ ] Place important definitions, theorem names, and plain-language conclusions at a visibly larger hierarchy.
- [ ] Make character-led scenes contain actual explanatory content.
- [ ] Use shared elements only for true identity continuity and prevent duplicate-frame artifacts.
- [ ] Use direct scene changes instead of decorative intermediate transition scenes.
- [ ] Include one reviewed transition-map row for every adjacent scene pair, including hard cuts.
- [ ] Separate the logical handoff from the visual behavior at every boundary.

## Technical QA

- [ ] Compile or bundle successfully.
- [ ] Run repository cue, list-highlight, and timeline audits.
- [ ] Check that all interpolation input ranges are strictly increasing, including very short cues.
- [ ] Check every scene boundary for one-frame gaps, overlaps, black frames, or ownership duplication.
- [ ] Compare implemented outgoing/incoming frames and audio anchors against the transition map.
- [ ] Render representative stills and changed ranges.
- [ ] Read every scene at phone size: shrink stills of each scene's busiest moments to 854×480
      (`ffmpeg -i still.png -vf scale=854:480 small.png`). Every line of code and every label a
      viewer needs must read there. At 1080p that means code ≥ 34 px, code on objects ≥ 28 px,
      and labels ≥ 24 px, measured on screen after any camera zoom. A code card holds about 8
      lines at most. Text that fails is a blocking defect: cut lines or stage the labels; don't
      shrink further.
- [ ] Confirm total video duration, audio tail, BGM fade, and output metadata.
- [ ] Render the full episode only after the above items pass or the user explicitly requests it.

## YouTube packaging

- [ ] Keep thumbnail text short, large, and legible at phone size.
- [ ] Review every thumbnail as a 16:9 preview with essential content clear of the edges.
- [ ] Make each title/thumbnail test variant a meaningful, truthful hypothesis.
- [ ] Use official logos or favicons when available; do not fabricate an “official” mark.
- [ ] Make the title attractive without overstating the source, implementation, test, or conclusion.
- [ ] Include corrected captions, chapters, primary sources, scope disclaimer, asset disclosure, music credit, corrections path, and one relevant prompt.
- [ ] Record language, category, audience, license, paid-promotion, altered-content, playlist, visibility, and end-screen decisions.
- [ ] Check title and description limits against the current YouTube Studio UI.
- [ ] Verify the final upload file's codecs, dimensions, frame rate, audio format, duration, pixel format, and color metadata.
- [ ] Label the rights state as monetization-ready, non-monetized-pilot, or technical-demo-only.

Treat a factual overclaim, missing audio cue, subtitle mismatch, render crash, or frame-boundary artifact as a blocking failure.
