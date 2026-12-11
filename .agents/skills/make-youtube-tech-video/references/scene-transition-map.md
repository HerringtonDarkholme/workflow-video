# Scene transition map template

Create one row for every adjacent pair of scenes. Do not omit direct cuts. Keep scene IDs stable after narration lock.

| From | To | Logical handoff | Semantic distance | Visual behavior | Carry/shared object | Outgoing frames | Incoming frames | Speech/audio anchor | Ownership and artifact risk | Status |
|---|---|---|---|---|---|---:|---:|---|---|---|
| `s01` | `s02` | The failed command establishes the symptom; now trace which subsystem returned the error. | Near | Direct cut; terminal selection exits while the call-path diagram enters. | Error token, carry only | 4 | 6 | Last error sound / start of `s02-u01` | Token belongs to `s01`; no duplicate terminal. | Planned |
| `s12` | `s13` | The implementation is clear; now test whether the documented promise holds. | Concept switch | Single-owner shared-element handoff. | Exact test-case card | 10 | 8 | Final phrase of `s12` / first phrase of `s13` | Source owns through frame N; target starts at N+1. | Planned |
| `s18` | `s19` | The criteria are measured separately; now combine them into the user decision. | Near | Criterion cards re-layout into the recommendation matrix. | Exact criterion cards | 8 | 8 | Word “怎么选” | One instance of each card at every frame. | Planned |

## Field rules

- **Logical handoff:** write a causal sentence, not “进入下一节”.
- **Semantic distance:** use `same mechanism`, `near`, `concept switch`, or `chapter change`.
- **Visual behavior:** describe the direct scene-to-scene transformation. Never use an intermediate generic transition layer.
- **Carry/shared object:** distinguish a thematic carry object from a true shared element. A similar-looking card is not automatically shared.
- **Outgoing/incoming frames:** count frames already inside the two scene ranges. Use `0` for a true hard cut.
- **Speech/audio anchor:** name the spoken phrase, pause, music accent, or sound-effect tail that motivates the timing.
- **Ownership and artifact risk:** state how duplicates, ghosting, black frames, clipping, or stale old-scene pixels are prevented.
- **Status:** use `planned`, `implemented`, `reviewed`, or `needs revision`.

## Boundary review

For each row, render or inspect:

1. the final meaningful frame of the outgoing scene;
2. the last outgoing frame;
3. the first incoming frame;
4. the first settled incoming frame.

Reject the boundary when it introduces an unexplained interstitial, hides the destination behind an overlay, duplicates a shared object, changes the timeline unexpectedly, or lacks a logical reason for the scene change.
