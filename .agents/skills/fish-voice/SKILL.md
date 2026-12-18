---
name: fish-voice
description: Narrate a video in this workspace with Fish Audio S2 Pro (4-bit MLX) cloning the series Miku voice, in the delivery style the owner approved by ear - writing voiceover/delivery.json (one instruct per sentence, emotion tags and [emphasis]), validating it, synthesizing one running conversation per unit, previewing for the owner, the Whisper word check, forced alignment into speech/, setup (model, codec conversion, license credit) and memory safety. Use for any narration, voiceover, TTS, voice, re-recording or delivery.json work, before loading a voice model, and when a manuscript changes. Qwen3-TTS (channel/scripts/tts.py) is only the fallback.
---

# Fish voice

The narrator is the Miku Teach Tech series voice: Fish Audio S2 Pro, 4-bit MLX, cloning
`channel/voice/english-series-reference.wav` (its words are `referenceText` in
`channel/voice/reference.json`). Fish's inline tags give the emotion Qwen3 couldn't. Qwen3-TTS
(`channel/scripts/tts.py`, CAPITALS for emphasis) stays the fallback.

The tool is `channel/scripts/fish_voice.py`, run from a video's folder. It reads
`voiceover/units.json` (the manuscript, from `hd run narration`) and `voiceover/delivery.json`
(how to read it), and writes `speech/<key>.wav` + `.json`, the recordings nippo plays.

## The owner's style rules (from listening tests)

1. **Generate one sentence after another, in one running conversation.** Each sentence is its
   own generation step. Earlier sentences' text and audio stay in context, as in Fish's own
   long-form loop. Join the pieces exactly as generated, with no added pauses: the joins "sound
   natural, no issue". This is not per-phrase splicing.
2. **Every sentence gets its own `instruct`** (a style instruction). The system prompt is
   rebuilt for each sentence. On its own, `instruct` does nothing: a "whisper" instruction
   wasn't whispered. With tags, it adds subtle differences the owner wants.
3. **At most one tag per sentence.** A sentence can carry one emotion or one emphasis, not both.
   Two in one sentence cancel each other out.
4. **Emotion tags go only at the very start of a sentence.** A tag placed mid-sentence ("…and
   [laughing tone] your laptop fan…") switches abruptly, "not in a good way".
5. **`[emphasis]` goes directly before the one word it stresses,** and only in a sentence
   without an emotion tag.
6. **Strong tags work, mild ones don't.** `[excited tone]`, `[laughing tone]`, `[shocked]`,
   `[serious tone]`, `[confident tone]`, `[playful tone]` and `[warm tone]` are audible.
   `[satisfied]`, `[proud]` and `[chuckle]` at default sampling were not.
7. **Loose sampling:** temperature 0.9, top_p 0.9, top_k 30. Fish's defaults of 0.7 and 0.7
   flatten the emotion. The seed is 50, the owner's pick.
8. **The spoken words must equal the manuscript.** Tags, punctuation and case may change, words
   may not, so captions and alignment stay right. Respellings come from `tts_text()` in
   `channel/scripts/tts.py`, which applies the video's `voiceover/respell.json` and then the
   channel's list.
9. **One mood per paragraph.** A unit (paragraph) doesn't change emotion often. Most units get
   no emotion tag; at most one, where the unit genuinely turns (a joke landing, a serious
   caveat). Hold one `instruct` for the whole unit, a second only at that turn.

Never per-phrase takes, pitch shifts, emotion reference clips or a second voice: each was tried
and rejected.

## Writing delivery.json

```json
{
 "sampling": {"temperature": 0.9, "top_p": 0.9, "top_k": 30, "seed": 50},
 "align_skip": [],
 "tempo": {"el-002": 1.15},
 "units": {
  "el-030": [
   {"text": "[serious tone] And all that magic isn't free.", "instruct": "Serious and matter-of-fact, flagging a hidden cost."}
  ]
 }
}
```

- Every unit of `units.json`, and no other. One entry per sentence of the manuscript, in order.
  Words exactly the manuscript's: don't respell, rephrase, add or drop. Punctuation may change
  (a "!" for an excited line).
- `instruct`: one short line of direction (mood, energy, attitude). Repeat it while the mood
  holds (rule 9).
- `[emphasis]` on the word a human narrator would stress; most sentences need none.
- The narrator is playful, a bit cheeky, with tech-YouTuber energy and jokes that land.
  Technical explanations are clear and friendly, not flat. Jokes target technology, never
  people.
- `align_skip` (optional): units whose `speech/` recording `align` keeps unless named, such as
  a hand-retimed cold open.
- `tempo` (optional): speeds a whole unit up with `atempo`, which keeps the pitch (0.8–1.3).
  Applied when the take is padded, so no new synth. A "fast" instruct barely speeds Fish up.
- Each sentence gets its own landing, so short fragments ("The name? Sounds like…") drag. Join a
  fragment to its answer in the manuscript ("The name: sounds like…").

The approved example, Elysia's el-030. It turns three times because the paragraph does: a
serious cost, a joke, a punchy verdict. Don't copy its tag count into calm paragraphs.

```json
"el-030": [
 {"text": "[serious tone] And all that magic isn't free.", "instruct": "Serious and matter-of-fact, flagging a hidden cost."},
 {"text": "When something throws, your stack trace can point into a generated function, instead of your actual file.", "instruct": "Serious and matter-of-fact, flagging a hidden cost."},
 {"text": "[laughing tone] And all that type inference adds up: in a big codebase, your editor's type checking can slow right down, and your laptop fan will have opinions about it.", "instruct": "Amused and laughing, teasing about the noisy laptop fan."},
 {"text": "[confident tone] So is Elysia fast?", "instruct": "Confident and punchy, a quick rhetorical question."},
 {"text": "Yes.", "instruct": "Confident, short and decisive."},
 {"text": "Does it beat Rust?", "instruct": "Confident and punchy, a quick rhetorical question."},
 {"text": "[emphasis] No.", "instruct": "Firm and decisive, a flat no."},
 {"text": "Promise three: kept, with an [emphasis] asterisk.", "instruct": "Wry and knowing, with a little smile."}
]
```

## Commands, in order

From the video's folder (`cd elysia`):

```sh
P=../../papers/projects/hd-intro/scripts/py.sh          # MLX packages; always -P, never -I
W="$P -P ../channel/scripts/watchdog.py --"             # memory watchdog for model runs
F=../channel/scripts/fish_voice.py

python3 -I $F check                  # 1. rules above; fix until OK. No model.
$W $P -P $F synth [el-0NN …]         # 2. ask the owner first. Cached in tmp/fish-cache/
$P -P $F preview [el-0NN …]          # 3. tmp/voice-preview/<id>.wav, and all.wav + all.txt
                                     # 4. the owner listens end to end. Nothing else changes until then.
$W $P -P $F transcribe [el-0NN …]    # 5. Whisper: missing words, tag words spoken aloud
$W $P -P $F align [el-0NN …]         # 6. → speech/; backs up speech/ to speech-qwen-backup/ once
```

- A take is cached by its unit's inputs (model, reference, sampling, each sentence's text and
  instruct). Edit one sentence and only its unit re-records. Same inputs, same audio.
- `transcribe` hearing a near-homophone ("Sirius" for "serious") is fine; a garbled or missing
  phrase isn't. A word Whisper keeps mishearing may need a respelling in `voiceover/respell.json`.
  The agent can't listen: the owner judges every voice change by ear.
- After `align`, if the video bleeps words (`scripts/censor.py`), delete its saved clean copy
  first, then rerun it. Then `hd run --release -- check NAME` and look at stills: scenes are cued
  on word times, and a cue word that moved lands its motion at the wrong time with no error.

## Setup

- **Model:** `~/models/fishaudio-s2-pro-mlx-4bit` (Hugging Face `majentik/fishaudio-s2-pro-MLX-4bit`,
  4.45 GB; 5.9 GB with the converted codec). `FISH_MODEL=/path` overrides it. Don't download
  without asking.
- **Codec conversion is required.** mlx-audio 0.4.8 runs the model (`fish_qwen3_omni`) but never
  reads `codec.pth`. Without `codec.safetensors` it silently loads the language model as the
  codec, and the output is noise. Convert with a restricted unpickler, no PyTorch:

  ```sh
  $P -P ../channel/scripts/convert_codec.py inspect MODEL/codec.pth
  $P -P ../channel/scripts/convert_codec.py convert MODEL/codec.pth MODEL/codec.safetensors
  ```

- Don't edit mlx-audio. `fish_voice.py` drives its internals (`_build_conversation`,
  `_generate_codes_for_batch`, `_decode_codes`); after an mlx-audio upgrade, rerun el-030 and
  compare it with the approved take.
- **License:** Fish Audio Research License, non-commercial only. That's fine because the channel
  is not monetized. Every video description must say **"Built with Fish Audio"**. If the channel
  is ever monetized, the narration needs a commercial license from Fish Audio.

## Memory safety

The Mac has 36 GB and its swap is often nearly full. Peaks: about 5 GB after load, 10–11 GB
generating sentence by sentence.

- **Ask the owner before loading any model** (Fish, Whisper or the aligner), and before running
  one while another session has a model loaded.
- Run every model command under `channel/scripts/watchdog.py`. It kills the job at critical
  pressure or when reclaimable memory falls under `--min-gb` (default 4). Commands stay under
  10 minutes: pass `--timeout`, split long unit lists (about 15 units per run).
- `--ignore-pressure` only with the owner's explicit permission for that run.
- If a run hangs or is killed, stop and ask. Never rerun it on your own. A restart first is the
  safest option for a long run.
- Never run the official IndexTTS PyTorch code: it crashed this laptop.
