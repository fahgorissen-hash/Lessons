# Lessons

Interactive HTML activities for maths lessons, one folder per class.
Each page is self-contained (no internet resources needed) and opens from the
"Open the activity" button in the lesson's PowerPoint.

Online: https://fahgorissen-hash.github.io/Lessons/

This repository is public: never add last names, grades or other private student data.

## How it is built
- `kit/lesson.css`, `kit/lesson.js`: the lesson player (steps, notes, overview, pen, timer, full screen).
- `src/<class>/<lesson>.html`: lesson content (slides as `<section class="slide">`, reveal steps with `class="step"`, teacher notes in `<div class="notes">`).
- `python3 tools/build.py src/<class>/<lesson>.html` writes the self-contained page (activities are embedded, so it also works offline).
- `lessons.json` lists every page for the landing page.
- Student names and seating plans are NOT in this public repo. Slide 1 and the 🎲 Name button load them from Frank's private sheet and Drive folder through `tools/NamePicker.gs` (staff password, asked once per computer). A lesson shows its class's plan when its meta block has a `plan:` line. Never commit names or plans.

## Credits

Some pictures in img/icons (dog, cat, bucket, brush, poster, bus, pen, shirt, jeans, swim, run, euro, cap, wall) are Twemoji graphics by Twitter, Inc. and contributors, licensed CC-BY 4.0 (https://creativecommons.org/licenses/by/4.0/). The dice, wheel and coin pictures were drawn for this site.
