# Universal GitHub Highlighting — trailer, spoken manuscript

Status: approved by the owner, 2026-12-21. This file is the only source of
spoken words. Headings, status text and unit IDs are not spoken. The scenes
are in `docs/visual-design.md`.

Format: a vertical trailer (1080×1920) for YouTube Shorts and X, under 60 s,
music under a voice-over. The audience is developers: technical terms stay
exact, but no internals they would have to decode.

Delivery: one steady voice (Qwen3-TTS, `../channel/scripts/tts.py`),
casual developer talk. CAPITALS mark emphasis. Between gh-003 and gh-004 the
hero shot plays with music only.

## ch00 — Trailer

### gh-001

Anthropic just released a new language. You build something cool in it, send your friends the GitHub link… and it's all gray. Total BUMMER.

### gh-002

Universal GitHub Highlighting colors it anyway. You don't even pick the language.

### gh-003

A tiny neural network, gpu-lexer, reads the raw text and predicts a color for every token.

### gh-004

The model ships in the extension and runs on WebGPU. Your code NEVER leaves.

### gh-005

It lives in an offscreen document, so every GitHub tab shares one runtime.

### gh-006

Scroll, and the colors come straight from cache. The model doesn't run again.

### gh-007

And it never rewrites GitHub's page. CSS Custom Highlights paint the tokens, so copying, diffs and line links just work.

### gh-008

A neural net, WebGPU, an offscreen document and CSS highlights. One small extension.

### gh-009

Universal GitHub Highlighting. Free and open source.
