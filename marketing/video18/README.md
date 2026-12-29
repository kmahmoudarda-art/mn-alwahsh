# Video 18: paper cut-out "how to play" (portrait, Arabic voice)

- `../min-alwahsh-video18-paper-howto-portrait.mp4`: the finished film, 1080x1920.
- `web/`: the interactive version (serve the folder over http and open `index.html`).
- `src/`: how it is made. Put these in one folder with `fonts/` (Cairo, Rakkas, Lalezar, Amiri + the two game fonts) and `gsap.min.js`, then:
  `vo.py` (voice, edge-tts) → `tl.py` (timing) → `cap.js tv|ph` (real game screenshots, blocks every write to the live database) → `bake.js` (paper sprites) → `render.js meta` → `audio.py` (music and effects, synthesised) → `render.js video from to out.mp4 30`.
- `caption.md`: post text and first comment.
