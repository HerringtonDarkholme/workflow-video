# Working in this project

This is a [nippo](https://herringtondarkholme.github.io/nippo/) video project, written in hd.

- hd is a new language: read the skills in `.agents/skills/` before writing code.
  `hd-lang/SKILL.md` covers hd, and `nippo/SKILL.md` covers nippo videos.
- Each video is a module in `src/` with a `project()`, listed in `src/main.hd`.
- After every change: `hd check`, then `hd test`, then `hd run --release -- check NAME`.
- Look before rendering: `hd run --release -- still NAME --at MS --out frame.png`, and open the
  PNG. Check the moments that matter: before a motion, during it, after it settles, and both
  sides of each cut. `sheet NAME --every MS` shows the whole video at once.
- Render only when the frames are right: `hd run --release -- render NAME --out NAME.mp4`.
- Text names a font family loaded in that video's `fonts()`. An unknown family falls back to a
  system font with no error, so look at a still.
- Project files (fonts, images, audio, footage, SVG) are read in `build!`, by paths relative to
  this folder. Don't commit renders: `.gitignore` leaves out `*.mp4` and `*.png`.
