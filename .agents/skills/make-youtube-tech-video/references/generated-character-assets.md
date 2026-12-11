# Character image creation and usage

## Repository-wide character style authority

Before generating or editing any anime presenter, character cutout, hero illustration, or chibi reaction for this repository, inspect [style-reference.png](../../../../channel/assets/character/style-reference.png) with an image-capable viewer and pass it to the image generator as the first reference image.

The shared reference is the permanent authority for rendering style: thin delicate gray-blue linework, pale low-contrast watercolor-like cel fills, lightly feathered edges, restrained highlights, and a soft early-digital Japanese anime illustration finish. Reject glossy rendering, hard contrast, neon cyberpunk lighting, game-key-art polish, mobile-game promotional rendering, photorealistic texture, and thick outlines. This rule applies to hero art, ordinary cutouts, and chibi assets; chibi may change proportions but must retain the reference's line, color, and shading character.

Keep style and identity separate:

1. The shared image controls style only.
2. The approved project identity sheet controls face, hair, accessories, outfit, age presentation, and proportions.
3. The scene prompt controls pose, expression, prop, framing, and negative space only.

Pass references in that order. No episode prompt may override the shared style authority unless the user explicitly replaces the repository-wide standard.

## 1. Build a character system before generating scenes

Create and approve one character identity sheet before producing episode art. Include:

- front, three-quarter, and side views;
- neutral, confident, confused, annoyed, overloaded, and relieved expressions;
- full-body proportions and upper-body crop;
- fixed hair, glasses, headset, outfit, palette, and age presentation;
- a small color swatch and written list of non-negotiable traits.

Use this sheet as the reference for every later generation. Do not ask an image model to infer identity from a prose prompt alone on each shot.

Maintain an asset manifest with:

- stable asset ID;
- purpose and target scene;
- source/reference image paths;
- complete prompt and negative prompt;
- generator and date;
- crop, alpha, and retouch notes;
- approval status.

## 2. Create three distinct asset classes

### A. Presenter master

Use the master only as an identity reference and emergency neutral cutout. Keep it clean, evenly lit, and easy to crop. Do not force the same sitting pose into every scene.

Recommended output:

- transparent PNG when possible;
- at least 1600 px on the long side;
- generous space around hair, braids, hands, and props;
- no text, logo, formula, interface, or baked shadow.

### B. Hero or chapter image

Use a large presenter image to establish an act, embody a physical analogy, or mark a major emotional/conceptual turn. Design it for 16:9 composition rather than generating a portrait and cropping it afterward.

Specify in the prompt:

- which side the presenter occupies;
- which side remains clean for diagrams and typography;
- one main gesture and one facial intention;
- the exact prop or concept being demonstrated;
- restrained camera angle and lighting consistent with the series palette;
- no readable text or pseudo-UI.

Keep the presenter around 26–40% of frame width unless the moment is intentionally cinematic. Place real explanatory objects in the negative space. A hero image must not reduce the scene to wallpaper plus subtitles.

Rough density rule: use no more than about one new hero illustration per act. Reuse an approved image through crops, slow pushes, lighting masks, and diagram overlays before generating another near-duplicate.

### C. Chibi reaction cutout

Use chibi art as punctuation, not narration. Good uses include:

- confused squint with a question mark for “就这？”;
- spiral eyes for formula overload;
- smug correction after exposing an incorrect intuition;
- relieved recovery after a successful cleanup or proof payoff.

Generate the character only, on a transparent background, with a simple silhouette readable at 180–360 px. Exaggerate one expression and one pose. Avoid tiny props, scenery, fine text, or complicated hands.

Bind every reaction to the current subject or causal point through its expression, pose, or prop. Bring it in at the semantic trigger, then keep it visible through the complete related beat—often several seconds—so the audience can read it and the character can soften a dense explanation. Remove it when the narration moves to a different idea. A sub-two-second flash usually reads like an unrelated sticker unless the moment is deliberately designed as a blink-and-miss gag. Do not place a chibi on every scene or reuse the same reaction so often that it becomes visual punctuation noise.

## 3. Write prompts by invariant and variable fields

Derive invariant identity text from the approved project identity sheet and keep it stable across prompts:

```text
[age presentation and style], [hair shape and color], [face and eyewear],
[headset or signature accessory], [fixed outfit and palette], non-sexualized,
[rendering style], consistent face, proportions, and outfit.
```

Add only scene variables:

- pose and expression;
- prop;
- camera framing;
- presenter side and negative-space side;
- lighting mood;
- transparent cutout or full-frame background.

Use a negative block such as:

```text
No readable text, subtitles, logos, watermark, fake UI, extra fingers, missing fingers,
duplicated limbs, changing glasses, changing hairstyle, changing outfit, sexualized pose,
identity drift, cropped braids, cropped hands, busy background.
```

For chibi assets, add:

```text
Transparent background, isolated full silhouette, clear delicate outline consistent with the shared style reference, large readable expression,
no floor shadow, no speech bubble, no words.
```

Generate typography, question marks, speech bubbles, and official logos separately when exactness matters. A symbolic question mark may be drawn in nippo (`props.question`) so its timing and style stay controllable.

## 4. Remove backgrounds reliably

Ask for transparency, but verify the alpha channel. Image generators may return white, checkerboard, or haloed backgrounds despite the prompt.

If cleanup is needed:

- keep hair wisps, glasses, braid bows, and finger gaps intact;
- defringe light or dark halos against the actual video background;
- preserve semitransparent antialiasing;
- export PNG, not JPEG;
- inspect the cutout on both dark navy and bright test backgrounds.

Do not remove a background by crudely thresholding near-white pixels when the character contains pale skin, gray fabric, or cyan highlights.

## 5. Compose character-led scenes

Reserve a predictable content zone before choosing the image crop. Keep the title, diagram, and captions out of the face, hands, and prop interaction area.

Use three layers:

1. background and atmosphere;
2. presenter or chibi cutout;
3. deterministic diagram, labels, and subtitles.

Dim or mask only the part of the character behind text. Do not globally lower the character until it becomes muddy. Use directional lighting or a subtle gradient to unite generated art with the Remotion palette.

Animate static art with restrained frame-driven motion:

- 1–3% slow push or parallax;
- slight entrance translate and opacity;
- local glow on a prop at the spoken cue;
- a small expression-oriented bounce for chibi art.

Do not simulate speech with repeated scale pulsing or fake mouth movement.

## 6. Reuse character art without repetition

Reuse assets when the semantic role repeats, not merely to fill an empty corner. Vary crop, orientation, and supporting diagram while preserving the original artwork.

Use the large presenter for:

- episode opening and promise;
- act-opening analogy;
- a major “wrong intuition” correction;
- conclusion and callback.

Use chibi for:

- brief reaction to a joke;
- cognitive overload;
- warning about a condition or limitation;
- transition from a false answer to the real mechanism.

Prefer no character when the audience must inspect a dense state machine, theorem route, code trace, or dependency ordering diagram.

## 7. Review every generated character asset

Reject or repair an asset when:

- glasses, headset, braid count, color, outfit, or apparent age drift;
- anatomy, hands, prop grip, or braid topology is broken;
- the pose is sexualized or conflicts with the technical-host role;
- the intended negative space is obstructed;
- the cutout has a white box, fringe, watermark, fake text, or fake logo;
- the expression is unreadable at final on-screen size;
- the art style clashes strongly with approved episode assets;
- the scene cannot fit explanatory content without covering the character.

Review the final composition, not just the standalone PNG. Render the scene at full resolution and thumbnail/mobile scale before approval.
