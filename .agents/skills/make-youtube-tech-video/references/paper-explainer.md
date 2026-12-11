# Editorial and evidence guide

## 1. Preserve truth while changing the explanation

Use three layers:

| Layer | Freedom | Requirement |
|---|---:|---|
| Fact | Low | Preserve definitions, theorem scope, assumptions, versions, evidence type, limitations, and chronology. |
| Explanation | Medium | Reorder material, translate terminology, select examples, and compress derivations without changing the claim. |
| Performance | High | Use characters, jokes, metaphors, reactions, and fictional incidents, clearly as creative framing. |

Write `not shown`, `future work`, or `engineering inference` explicitly when that distinction matters. Never upgrade adoption evidence into a benchmark, a motivating example into validation, or a conditional theorem into a universal guarantee.

## 2. Construct an internal argument

Draft the narration without visuals first. For every sentence, ask:

1. What prior statement makes this sentence necessary?
2. What new question does it answer?
3. What unresolved question does it hand to the next sentence?

For every paragraph, require one of these logical jobs:

- expose a failure in the current mental model;
- introduce the missing concept;
- show how the mechanism works;
- state what the mechanism guarantees;
- constrain the guarantee with assumptions;
- map the result back to engineering practice.

Delete ceremonial transitions such as “next, let us discuss...” when they do not express a change in reasoning. Prefer a causal bridge: “cleanup solves one component; now we must ask whether two cleanups interfere.”

## 3. Introduce concepts in audience order

For engineering audiences without specialist theory background, use:

1. concrete failure or familiar code;
2. one-sentence intuition;
3. formal term;
4. mechanism diagram or minimal formula;
5. conditions and non-goals;
6. memorable summary.

Avoid opening with a notation table, historical survey, or dense definition. Use familiar ideas such as cleanup, event listeners, dependency injection, HMR, service registries, rollback, and lifecycle hooks as bridges, then state where the analogy stops.

## 4. Choose formulas by explanatory value

Keep a formula only if it lets the viewer answer a question they could not answer from prose alone. For each retained formula:

- state what each symbol represents before or while it appears;
- add no more than roughly three new symbols in one beat;
- morph symbols into plain-language objects in the same screen location;
- put the explanatory sentence below the formula;
- show the theorem conditions with the theorem, not several scenes later;
- omit routine derivation steps unless the reasoning technique is the point.

Use the paper page or original equation briefly as evidence, then let a redrawn diagram become the main reading surface.

## 5. Write voice and captions separately

Write spoken text for sound:

- spell or phoneticize abbreviations when needed;
- test English technical words in the chosen TTS voice;
- use punctuation for natural phrasing rather than subtitle layout;
- stress the key phrase in the recording or regenerate that unit.

Write subtitles for reading:

- prefer one clause and one line;
- remove filler that is audible but unnecessary to read;
- preserve technical names and disambiguating words;
- split compound thoughts instead of shrinking type or accepting a large two-line block;
- keep subtitle changes at natural speech boundaries.

## 6. Use humor as compression

Aim for “one rigorous statement, one plain translation, half a punchline.” Make the joke identify the failure mode. Target systems, brittle behavior, or marketing overreach; do not mock the audience or substitute jokes for the missing explanation.

Repeat a running gag sparingly and pay it off. After joking that a paper is a “book of heaven,” immediately demonstrate that one selected formula can become an understandable engineering rule.

## 7. Close the loop

End by recovering:

- the initial incident or question;
- the formal concepts learned;
- the guarantees and their conditions;
- the exact relationship between the paper and the topical hook;
- one useful discussion question for the audience.

Do not end on a list of names. Turn the concepts back into a compact mental model viewers can reuse.
