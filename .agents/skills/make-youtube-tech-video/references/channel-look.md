# The channel look

Every Miku Teach Tech video draws from the `channel` package. Use it rather than copying its
pieces into an episode, and treat it as a vocabulary for staging the approved two-track script,
not as a set of layouts to reproduce.

## Visual model

A dark neon world, not a dashboard. Technical nouns become polished, lit objects (card, paper,
metal, glass) with an ink line in the host's style and a rim light in the meaning color; the host
acts in that world; a camera moves through it. Never draw a metaphor as a bare outline icon.
Focus is light: a spotlight, a glow, a flare. Causality is objects moving, changing hands, filling, emptying, burning away or coming
back. Evidence stays an artifact: a code panel, a table, a source.

Color keeps one meaning across episodes:

- **amber:** in memory, under examination, can vanish;
- **mint:** durable, understood, survives;
- **sky:** the outside world: services, networks, messages;
- **red:** failure, loss, a crash;
- **white:** truth, conclusion, neutral emphasis.

Layout, scale, composition and metaphor stay open to the scene's needs.

## Where it lives

| Module | Holds |
| --- | --- |
| `dep.channel.look` | palette, fonts (`fonts()`), `stage`, `screen_frame` (the HUD bezel), panels, pills, tiles, `code_panel` and its geometry, `caption_bar` |
| `dep.channel.kit` | `Beat` (word-cued timing), `rise`, `Art`/`load_art!`, `host`, `chibi`, headings, cards, checklists, chips, flows |
| `dep.channel.cine` | semantic motion: camera, timing shapes, travel, staging, morphs, vanishing |
| `dep.channel.props` | the metaphor objects, polished |
| `dep.channel.material` | `Sketch` + `LIT`: the shader that gives props material, light, bevels, ink lines and rim light |
| `dep.channel.fx` | GPU looks: `shatter`, `shatter_out`, `DISSOLVE` |
| `dep.channel.film` | chaptered-film timing, caption `paginate`, `chapter_card` |
| `dep.channel.intro` | the channel ident after the cold open |
| `dep.channel.sheet` | `metaphor_sheet` (every prop and motion primitive, moving) and `prop_bench` (props beside the host, for judging polish) |

The fonts are Figtree (sans and italic) and JetBrains Mono. Text names a family loaded in
`fonts()`. An unknown family falls back to a system font without an error, so look at a still.

## Choose by reasoning move

Pick the piece by the sentence's logical job; the `visual-storytelling` skill has the full
metaphor dictionary.

| Reasoning move | Reach for |
| --- | --- |
| Establish where we are | `cine.camera` pull back; `props.station`, `counter`, `cabinet` |
| Point at one thing | `cine.spotlight`, `callout`, camera push in, `pulse` on a glow |
| Show something being made from code | `cine.code_spot`/`code_area` + `travel` or `morph` |
| Show a flow of work or messages | `cine.token_flow`, `draw_on`, `props.envelope`, `lane` |
| Show state held, then lost | `props.parcel`/`receipt`/`cards`/`ticket` in the host's hands; `cine.drop`, `burn_front` + `stardust`, `props.ghost_box` |
| Show what was written down | `props.notebook` (lines `written` one by one), `folder`, `cabinet` |
| Show waiting or suspension | `props.ticket`, `alarm`, `zzz`, the sleepy chibi |
| Compare two worlds | `cine.side` clips + `divider` |
| Pull a mechanism apart | `cine.apart` |
| Land the one line to keep | `cine.impact` (rarely) |
| A character reacts | `cine.actor` with `pick` over poses; `props.bubble`, `question` |

Plain typography, direct cuts and episode-specific drawings are fine when they communicate more
clearly. When a piece recurs with stable meaning in a second video, move it into `channel`, give
it a doc comment saying what idea it stands for, and add it to `sheet.hd`.

## Implementation pattern

Drive everything from time: `now()`, `progress()`, `Track`, and cue times from spoken words
(`Beat.t("word")`). Keep the caption bar's band (from y 946) free of essential information.
Use the `nippo` skill for the library itself and the `hd-lang` skill for the language.
