# Spoken language and host voice

Use this guide when defining the host, choosing a narration voice, adapting established reasoning into another language, or revising a manuscript whose facts and argument already exist.

## Localize the reasoning

Preserve claims, evidence types, causal order, technical names, and editorial boundaries. Rebuild sentences as natural speech in the target language rather than preserving the source word order or caption count.

- Prefer a visible actor and action over stacked abstract nouns.
- State the decisive distinction early, then show the mechanism or evidence that earns it.
- Let technical terms remain exact when viewers need them for documentation, code, or search.
- Adapt jokes by function: preserve the trigger, analytical point, and pause rather than translating the words mechanically.
- Read the passage aloud. Rewrite anything a fluent technology presenter would not naturally say.
- Keep stable semantic spoken-unit IDs across localization when the argument and scene function remain the same. Caption units and measured duration may change.

A strong explanatory passage often moves through:

```text
observable event or contradiction
-> precise distinction
-> consequence or judgment
-> unresolved question that pulls the next passage forward
```

## Make the host sound intelligent

Intelligence comes from noticing a hidden premise, choosing the decisive distinction, and saying what the evidence does not establish. It does not come from extra jargon or hostility.

- Put the useful conclusion near the front.
- Aim sharpness at inflated labels, brittle behavior, missing comparisons, and convenient ambiguity.
- Make jokes carry analytical content and give them room to land.
- During safety, cost, licensing, benchmark methodology, or other critical boundaries, prefer exact judgment over comic performance.

## Reusable reasoning modes

Choose one primary mode for continuity, a secondary mode for specific reasoning jobs, and at most light seasoning from another.

- **Dry precision:** a composed observation exposes the mismatch between a label and the mechanism.
- **Concise capability accounting:** split a vague promise into concrete capabilities, then refuse to round them into a larger unsupported claim.
- **Causal explanation:** start from a familiar engineering event and turn it into a compact causal model.
- **Reviewer questions:** ask the smallest question that narrows the claim: what changed, how it entered the next action, what was measured, and what remains unproven.

## Slang, bait and exaggeration

The host talks like a developer on a good day, not a textbook. Loose is the default.

- **Slang is welcome**: "slaps a header on", "milks one schema for four jobs", "unvalidated
  garbage", "killer types". Cut it only where it stands in for the explanation.
- **Bait is welcome**: provocative questions, open loops ("hold that thought, it gets worse in
  act three"), teasers, hot takes, a cliffhanger before a cut. The video must pay off every
  loop it opens.
- **Jokes target technology, at most.** Tools, frameworks, benchmarks, landing pages and the claims
  made about them are fair game: "every JS framework claims this on its landing page", "the
  'beats Rust' line is pure Twitter bait". People never are: not fans, users, maintainers,
  authors, a language's community, people who post or reply, or viewers. "Spoiler: Rust keeps
  its crown" jokes about the technology; "Rust fans, put the pitchforks down" mocks people.
- **Exaggerate freely when it's obviously a joke**: "your laptop fan files a complaint", "a
  pile of boilerplate the size of a novel". A viewer must never mistake it for a measurement, so
  a joke never wears a precise number, a benchmark or a citation.
- **Compare without naming the other project in a jab.** Keep the comparison, drop the name:
  "no controller classes", not "no NestJS-style controllers". Name another project where it's
  evidence, as on a sourced chart.
- **Describe a design choice neutrally.** A scope "reaches" the parent app; it doesn't "leak".
- **The facts stay exact.** Claims, numbers, quotes and caveats keep their sourced wording, however
  wild the sentences around them. Bait can promise a surprise. It can't promise a fact the
  video doesn't have.

## Select and implement a voice

Record the approved blend in the creative brief:

```text
Primary host voice: <mode>
Secondary reasoning mode: <mode and where it appears>
Optional seasoning: <mode and maximum role>
Sharpness target: <low / medium / high>
Humor target: <low / medium / high>
Targets of criticism: <claims, systems, or evidence gaps>
Never target: <viewer groups or protected editorial boundaries>
```

Keep voice identity, performance intent, implemented synthesis controls, and post-processing controls separate. A voice-design prompt defines a candidate; it does not prove identity consistency across clips. Before broad generation, compare a short audition containing neutral explanation, curiosity, restrained excitement, and a serious passage. Freeze the approved reference audio, matching transcript, provenance, and SHA-256 when reference cloning will be used for the episode.

In this workspace, narration uses the `fish-voice` skill (Fish Audio S2 Pro cloning the series reference, directed by `voiceover/delivery.json`). Qwen3-TTS (`channel/scripts/tts.py`) stays as the fallback.

## Revision audit

After localization or a style rewrite, check:

1. Facts, evidence types, and non-claims are unchanged.
2. Every paragraph still performs a necessary logical job.
3. The target language sounds spoken rather than translated.
4. Sharp lines identify a real mismatch or boundary.
5. Humor follows its trigger and yields to the consequence.
6. Technical names remain available for later reference.
7. The host sounds like one person throughout.
8. The closing resolves the opening question.
