# Lessons

Interactive HTML activities for maths lessons, one folder per class.
Each page is self-contained (no internet resources needed) and opens from the
"Open the activity" button in the lesson's PowerPoint.

Online: https://fahgorissen-hash.github.io/Lessons/

This repository is public: never add student names, seating plans or grades.

## How it is built
- `kit/lesson.css`, `kit/lesson.js`: the lesson player (steps, notes, overview, pen, timer, full screen).
- `src/<class>/<lesson>.html`: lesson content (slides as `<section class="slide">`, reveal steps with `class="step"`, teacher notes in `<div class="notes">`).
- `python3 tools/build.py src/<class>/<lesson>.html` writes the self-contained page (activities are embedded, so it also works offline).
- `lessons.json` lists every page for the landing page.
- Teacher copies with a seating plan are built with `--seating` and `--out` OUTSIDE this repository. Never commit them.
