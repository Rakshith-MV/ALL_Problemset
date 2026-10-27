# GS Practice

Practice site for graduate-entrance exam problems across subjects. Students pick a subject (Mathematics, Physics, Chemistry, Biology, Computer Science, Learning, Information and Data Sciences or Science Education, as in the TIFR GS test) and get a filterable problem bank, practice mode with instant verdicts and hints (a wrong answer doesn't reveal the key or the solution; **Try again** instead), timed mock exams with per-topic results, and a Review screen for checking and publishing questions.

This is the multi-subject version of the maths-only Problemset app. So far only Mathematics has papers. Adding a paper with `subject: Physics` (or any other subject) fills that subject in.

It's one Flask app. Pages are rendered on the server with Jinja; a little plain JavaScript handles the exam timer, autosave, the Review preview, and typesetting maths with KaTeX (bundled, so it works offline).

## Run it

```sh
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt   # macOS/Linux: .venv/bin/python
.venv/Scripts/python flask_app.py                         # open http://127.0.0.1:8000
```

`PORT` changes the port and `DEBUG=1` turns on the reloader.

Both databases are created on the first page load: `data/app.db` (accounts, attempts, mock results, notebooks, bookmarks, answer threads) and `data/papers.db` (papers, topics, questions), the second filled from `data/papers/`.

The Review screen asks for an admin token: the `ADMIN_TOKEN` environment variable, `dev` if unset. Set a real token before anyone else can reach the server.

## Adding or changing a paper

Put a `.md` file in `data/papers/` (copy `data/paper-template.md` to start), or upload it on the Review screen. That's all: the site notices new, changed and deleted files on the next page load and updates itself.

- Questions start hidden unless the file says `default_status: published`. Publish them on the Review screen.
- A file with a mistake is listed on the Review screen ("Paper files") with the error; the other papers keep working.
- Edits made on the Review screen are never overwritten by the file. Use "Reset to file version" on a question to take the file's version again.
- Deleting a file, or a question from a file, hides it rather than deleting it, so students' past results stay intact.
- The paper's `subject:` line picks its subject (see "Subjects" below). Topics not in `data/subjects.yaml` are created automatically under that subject and named from their id.

Prefer a spreadsheet? Fill in `data/paper-template.csv` and `data/paper-template.meta.yaml`, then
`.venv/Scripts/python ingest/csv_to_paper.py my.csv my.meta.yaml -o data/papers/my-paper.md`.

The full format and how the code works are in [docs/ADDING_PAPERS.md](docs/ADDING_PAPERS.md).

## Subjects

`data/subjects.yaml` lists the subjects and each one's topic tree. The topics follow the TIFR GS syllabus headings. Pick a subject with the pill in the header (or on the **Subjects** page, `/subjects`). Browse, Mock exams, Profile, Bookmarks and the Notebook then show only that subject's papers. Visitors who haven't chosen see the first subject with questions, and a banner asks them to choose. The choice is saved with the other settings: on the account when logged in, otherwise in the browser. Opening a question from another subject (a shared link, say) switches to that subject. Review always shows everything, with papers grouped by subject.

A paper is filed under the subject whose id, name or one of its `aliases` matches its `subject:` line. `Mathematics (PhD at CAM)` is an alias of Mathematics. An unknown subject is created and flagged on Review. Generated-mock blueprints can name a `subject:`; those without one are offered in every subject. Code: `app/subjects.py`. Details in [docs/ADDING_PAPERS.md](docs/ADDING_PAPERS.md#6-subjects-and-topics).

## Speed

- **Typeset maths ahead of time.** If [Node](https://nodejs.org) is installed, each sync runs the questions' formulas through the bundled KaTeX and stores the HTML (`papers.math_html`). Pages then arrive with the maths already typeset, and the browser only downloads KaTeX for text that isn't stored that way: notebook pages, community answers and the Review preview. Without Node the browser typesets everything, as before. `flask --app app export-web` copies the typeset maths into the exported file, so the website doesn't need Node. Set `PRERENDER_MATH=False` in the config to switch this off. Code: `app/mathrender.py`.
- **Cached question data.** The published questions, topics and filter choices are kept in memory and rebuilt only when a paper, topic or question changes. Triggers bump a version number in `papers.meta` on every change, so edits from Review, syncs and uploads all show up on the next request. Code: `app/cache.py`.
- **Static files.** Links to CSS, JS and fonts carry `?v=<modified time>`, so browsers keep the files for a year and get a new URL when a file changes. If the host serves `/static/` itself (for example a PythonAnywhere static-files mapping), set a long expiry there too.

## Question timer

Logged-in students can switch on **Question timer** in Settings. A clock then runs on each problem from the moment it opens (pausing while the tab is hidden) and stops when the answer is checked; the time is shown with the verdict and saved with the attempt. Profile shows the average time per question, and per topic; a problem answered more than once counts once, with its longest time (so a quick retry doesn't flatter the average). An optional time limit (minutes, 0 for none) makes the clock blink once it's passed. Answers given with the timer off don't count towards the averages. Code: `static/js/question_timer.js`, `app/settings.py`.

## Papers with a General Aptitude section (GATE)

A section named "...Aptitude..." (or marked `aptitude: true` in the paper's front matter) is kept apart from the subject: Browse has a separate **General aptitude** tab for it, generated mocks never draw from it, and replaying the whole paper includes it. NAT answers can be a range (`answer: 0.55 to 0.59`), and text-extracted papers with page footers and stray OCR lines import with the strays turned into review notes. Details in [docs/ADDING_PAPERS.md](docs/ADDING_PAPERS.md).

## Short-answer questions (NBHM)

A question of type `SA` has a text box instead of options: the student types a number, an expression, a list (`376, 625`) or an interval (`[-2,1]`). It counts as right if it matches the key or any `accept:` line you add, comparing numbers and expressions by value (`1/2` = `0.5`, `4^2023` = `4^{2023}`, `9!` = `362880`, `3^(n-1)/2^(n-2)` = `2(3/2)^(n-1)`) and comma lists as sets. Matching rules and the file format are in [docs/ADDING_PAPERS.md](docs/ADDING_PAPERS.md); the code is `app/shortanswer.py`. The NBHM papers `data/papers/nbhm-comb-2023.md`, `-2024.md` and `-2025.md` use them (50 questions each: short answer, a few multiple select, and true/false, scored from the paper cover: +4 short answer, ±2 true/false). An older `papers.db` is upgraded to allow the new type the first time the app opens it.

## Notebook

Logged-in students get a private notebook beside each problem (the **Notebook** button on Solve): several pages per problem, each with typed text (`$maths$` is previewed), a sketch canvas, and pasted or dropped images. Everything autosaves. The **Notebook** screen lists recently attempted problems (practice and mocks) and every problem with notes, filtered by exam, year, paper or topic; tick any of them and **Download PDF** opens them in the print view with the print dialog ready. The print view has the same filters, plus which problems (with notes, attempted, or both) and what to include (questions and notes, questions only, notes only). Printed questions show their options with your last answer highlighted.

**Running notes** are notebook pages that belong to no problem: a titled sheet of key points and results that follows the student from problem to problem. On Solve the notebook switches between **This problem** and **Running notes**; the Notebook screen has the same editor at the top, and its **Print** link prints them all. Each note has the same text (`$maths$`) and sketch sides, records the problem it was started on, and opens on Sketch if it is only a drawing. A search box appears once there are six or more. With a running note open, the notebook's **Print**, **LaTeX** and **Overleaf** links act on that note alone: **LaTeX** downloads it as a `.tex` file, and **Overleaf** opens it as a new Overleaf project (the page posts the file to overleaf.com when the student clicks it, never before). To print or export all of them, choose **Running notes** in the print view (Notebook screen → Print with filters…), which has the same two buttons. A note in plain text has its text escaped around the maths; a note written in LaTeX (commands outside the maths) passes through, with its headings one level down, `\usepackage` lines moved to the preamble and undefined environments given a plain definition. Sketches become TikZ; pasted images are left out (`app/latex_export.py`).

**Settings** (top right) has the theme (match the device, light or dark) and notebook defaults (problem pages and running notes each open on text or the sketch pad; the notebook is open, closed or as last left). Logged-in users' settings are saved on their account; otherwise in the browser.

Text and sketches (stored as pen strokes) live in `data/app.db`. Images are downscaled to at most 1600 px in the browser and saved under `data/notes/<user id>/`, with a 1.5 MB cap per image and 200 MB per student (see the limits at the top of `app/notes.py`). Back up `data/notes/` together with `data/app.db`.

## Bookmarks

Logged-in students can bookmark a problem with the **★ Bookmark** button on Solve and, if they like, add a short note (up to 500 characters; it autosaves). The **Bookmarks** screen lists every bookmarked problem with its note for editing or removal, and Browse has a "Bookmarked only" filter, so Previous/Next on Solve can step through just the bookmarks. Bookmarks are private to the account. For longer working use the notebook. Code: `app/bookmarks.py`, `static/js/bookmarks.js`.

## Community answers

Under each problem on Solve there's a **Community answers** thread. It stays locked until the student is logged in **and** has solved that problem (a correct practice answer, or a correct answer in a finished mock), so nobody sees answers to a problem they haven't worked through. Logged-out visitors and students who haven't solved it yet see a locked notice with the number of answers. Once it's open they can post an answer (`$maths$` works as in the paper files), vote other people's answers up or down (voting the same way again takes the vote back; you can't vote on your own), and comment on an answer. Answers are listed best-scored first. Authors can edit or delete their own posts; a deleted answer that has comments stays as a placeholder so the comments still make sense. Someone logged in to Review can read every thread and delete any post. Code: `app/community.py`, `static/js/community.js` (votes update without reloading the page).

## Reporting a problem with a question

Under each question on Solve, **Report a problem with this question** lets a logged-in student flag one of three things: a mistake in the question (typo, missing condition, wrong figure or options), a wrong answer key, or wrong or missing topic tags (with the tags they'd suggest). Sending the same kind again updates their open report, and a student can send at most 20 reports a day. A report doesn't hide the question.

Reports wait on Review: the header links to **User reports** (with the number open), which lists them grouped by question, filterable by status and kind. A question's editor also shows its open reports above the form. Fix the question there, then mark each report **Resolved** or **Dismiss** it; closed reports can be reopened. Code: `app/reports.py`, `templates/review_reports.html`.

## Profile analysis

**Profile** shows an overall card for the current subject and one card per area (its top-level topics, with General aptitude kept separate). Each card has three rings:

- **Solved**: distinct problems answered correctly, out of the published problems in the subject.
- **Accuracy**: correct answers out of all graded answers (practice and mocks).
- **Time**: average time per timed problem, each problem taking the longest of its answers. The ring is full when that's at or under the paper's own time per question (its duration divided by its number of questions); slower fills it less.

Under the rings each card compares the **first** answers with the **latest** (up to 10 of each, at least 3) for accuracy and for time per question, marked improving, declining or steady, and two small charts follow accuracy and time across groups of answers from first to latest (hover a point for its value). The per-topic table and recommendations are below the cards. Code: `subject_progress` in `app/analytics.py`, `templates/_progress.html`.

## Layout

```text
app/          Flask app
  __init__.py   app factory, config, template filters (incl. the LaTeX splitter)
  views.py      all pages: Browse, Solve, Mock, Results, Review
  subjects.py   the subjects: filing papers, the current subject, the Subjects page
  notes.py      the notebook (per problem and running notes): JSON API, Notebook screen, print view
  bookmarks.py  bookmarks with an optional note: JSON API, Bookmarks screen
  community.py  the answer thread under each problem: answers, votes, comments
  analytics.py  per-topic stats and the per-subject progress on Profile
  settings.py   the Settings page (theme, notebook defaults)
  papers.py     keeps the database in step with data/papers/*.md
  queries.py    problem lists, mock building, review validation
  scoring.py    grading and mock scoring
  db.py         SQLite schema and helpers
  templates/    Jinja pages
  static/       styles.css, js/ (common, mock, review, notebook, community), katex/
ingest/       parse_latex_md.py (the paper format), csv_to_paper.py,
              parse_paper.py + symbol_map.py (repairing damaged PDF extractions)
data/         papers/*.md (live), papers-pending/ (held back), templates, subjects.yaml, blueprints/,
              notes/ (students' notebook images, not committed)
tests/        .venv/Scripts/python -m pytest -q tests
flask_app.py  starts the site
```

`.venv/Scripts/flask --app app sync` imports the papers immediately and prints a report; add `--reset` to rebuild the database from scratch (this also deletes student attempts and mock results).

## Open items

- **Scoring rules are placeholders**: A +3/−1, B +2/−1, 180 min. Results pages show a warning until `scoring_rules.verified` is `true` in a paper's front matter.
- **PhD at CAM papers**: answers are the source PDF author's own solutions, so they're held for review.
- **2017 and 2024 papers**: extracted from PDFs; held for review. 2018–2023 have no answer keys and wait in `data/papers-pending/`.
- **Hosting past papers**: keep the instance private until TIFR grants permission.
