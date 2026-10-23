# Adding papers and understanding the code

This guide covers how to add an exam paper to the site, the file format, and how the Flask app turns a markdown file into questions students can practise and sit as mocks.

---

## 1. The big picture

```text
data/papers/<paper>.md        you write this, upload it, or generate it from a spreadsheet
        │  app/papers.py  (runs automatically before each page load, at most once a second)
        │    └─ ingest/parse_latex_md.py   reads front matter + question blocks
        ▼
data/papers.db (SQLite)       tables: paper, topic, problem      (questions and their review state)
data/app.db (SQLite)          tables: user, attempt, mock, notes, bookmarks, threads   (students)
        │  app/views.py  (Flask routes, Jinja templates)
        ▼
Browser                       Browse, Solve, Mock, Results, Review
                              (KaTeX typesets maths; small scripts for the timer and Review preview)
```

Three rules matter most:

- **The markdown file is the source of truth.** Add, edit or delete a file and the site follows on the next page load. There's no import command to remember.
- **Students only see questions with `status: published`.** Everything else waits on the Review screen.
- **Your Review-screen edits win.** Once you change a question on the Review screen, later edits to the file don't overwrite it, unless you click "Reset to file version".

---

## 2. Adding a paper, step by step

**Step 1. Start from the template.** Copy `data/paper-template.md` and give it any file name, for example `data/papers/tifr-gs-2027-math.md`. Only the `id` inside the file has to be unique.

**Step 2. Fill in the front matter** (section 4) and **write the questions** (section 5).

**Step 3. Put it on the site.** Either:

- save the file into `data/papers/`, or
- on the Review screen, open **Paper files**, choose the file and click **Upload paper**. Uploading a file whose `id` already exists replaces that paper's file, which is how you update a paper from anywhere.

Then reload any page. The site reads the file within a second.

**Step 4. Check the import.** On the Review screen (`/review`, token `dev` unless you set `ADMIN_TOKEN`), open **Paper files**. Each file shows either *Imported* with counts (new, updated, kept your edits, hidden) or *Not imported* with the exact error and the question it's in. Fix the file and reload; nothing else is needed.

**Step 5. Review and publish.** Work through the **Needs review** list. For each question, compare the source with the student view on the right, fix anything, and click **Publish** (or **Save and publish** after an edit).

If you trust the source and have checked the answers, set `default_status: published` in the front matter and the whole paper goes live on import.

---

## 3. Folder map

| Path                                        | What it is                                                    | Do you edit it?                          |
| ------------------------------------------- | ------------------------------------------------------------- | ---------------------------------------- |
| `data/papers/*.md`                        | One file per paper; the content                               | Yes                                      |
| `data/papers-pending/`                    | Papers you're holding back (the site ignores this folder)     | Move files in and out as you like        |
| `data/paper-template.md`                  | Annotated example of the format                               | Copy it                                  |
| `data/paper-template.csv`, `.meta.yaml` | The same, as a spreadsheet                                    | Copy them for bulk entry                 |
| `data/subjects.yaml`                      | Subjects, and each subject's topic tree and display names     | For a new subject, nicer names or a new topic |
| `data/blueprints/*.yaml`                  | Recipes for generated mocks                                   | For a new kind of generated mock         |
| `data/papers.db`                          | Papers, topics, questions and their review state (approvals)  | Never by hand                            |
| `data/app.db`                             | Students: accounts, attempts, notebooks, bookmarks, threads   | Never by hand                            |
| `data/papers_web.db`                      | Made by `flask export-web`: the published questions only      | Upload to the site as `papers.db`        |
| `app/`                                    | The Flask app                                                 | When changing features                   |
| `ingest/`                                 | The paper parser and converters                               | When changing the format                 |
| `tests/`                                  | Automated tests                                               | After changing code                      |

---

## 4. Front matter reference

The front matter is the YAML block between the two `---` lines at the top of the file.

| Field              | Required | Example                            | What it does                                                                                                                                                                     |
| ------------------ | -------- | ---------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `id`             | yes      | `tifr-gs-2027-math`              | Unique key. Question ids are built from it.**Don't change it after import** (section 10). Lowercase letters, digits, `-`, `_` and `.` only if you want to upload it. |
| `exam`           | yes      | `TIFR GS Mathematics`            | Shown in the Browse "Exam" filter                                                                                                                                                |
| `year`           | yes      | `2027`                           | A number                                                                                                                                                                         |
| `title`          | no       | `TIFR GS 2027 Mathematics`       | Shown on mock and result screens                                                                                                                                                 |
| `subject`        | no       | `Mathematics`                    | Stored only                                                                                                                                                                      |
| `duration_min`   | no       | `180`                            | Timer for a replay of this paper                                                                                                                                                 |
| `default_status` | no       | `needs_review`                   | Status for questions that don't set their own.**If omitted, questions are published immediately.**                                                                         |
| `default_note`   | no       | `Answers unofficial`             | Note added to every question, shown on Review                                                                                                                                    |
| `source_note`    | no       | `Transcribed from the 2027 PDF`  | Shown on Review for your reference                                                                                                                                               |
| `answer_source`  | no       | `official` / `unofficial`      | Shown on the Mock screen                                                                                                                                                         |
| `sections`       | yes      | see below                          | Section letters, names and default question types                                                                                                                                |
| `scoring_rules`  | no       | see below                          | Marks in a replay                                                                                                                                                                |
| `notation`       | no       | `$\mathbb{N} = \{0, 1, \dots\}$` | Shown above every question of this paper on Solve                                                                                                                                |

```yaml
sections:
  A: {name: Part A (multiple choice), type: MCQ}
  B: {name: Part B (True/False), type: TF}

scoring_rules:
  verified: false            # true once checked against the official instructions
  note: Placeholder marks
  by_section:
    A: {correct: 3, wrong: -1, blank: 0}
    B: {correct: 2, wrong: -1, blank: 0}
```

**Aptitude sections.** Some exams (GATE) open with a General Aptitude section that isn't part of the subject. Mark it by naming it so (`A: {name: General Aptitude (GA), type: MCQ}`; any name containing "Aptitude" counts) or explicitly with `aptitude: true`, and set `aptitude: false` on a section whose name merely contains the word. Its questions then:

- appear on their own **General aptitude** tab on Browse (the tab shows only when the bank has some), never among the subject questions, with their own topic list;
- are left out of every generated mock (blueprints), so a mini mock is all subject;
- are included when the whole paper is replayed on the Mock screen, because the paper has that section. A paper with no aptitude section (TIFR) is unaffected.

**YAML gotcha:** a value containing `: ` (colon then space) must be quoted, for example `source_note: "Source: the 2027 PDF"`. Unquoted, the file won't import, and Review shows a "mapping values are not allowed here" error.

---

## 5. Question block reference

```markdown
## Part A

### 7
answer: c
topics: real-analysis/continuity
difficulty: 2
hint: Think about the sequence of partial sums.
note: Retyped from the scanned copy.

Statement text. Any number of lines.
$inline maths$ and $$display maths$$ both work.

- (a) first option
- (b) second option
- (c) third option
- (d) fourth option

> Optional worked solution, shown after the verdict.
```

The parser enforces these rules:

- A `## ` heading opens a section. It must either be the full `name` of a declared section (`## General Aptitude (GA)` for `A: {name: General Aptitude (GA), ...}`) or contain one of the declared letters (`## Part A`, `## A`, `## Part A (multiple choice)` all mean `A`).
- `### <number>` starts a question. The metadata lines follow directly, with no blank line among them, and the first blank line ends them.
- Options are `- (a) …`, `- (b) …`, in order, one per line, after the statement. Plain `(a) …` lines are **not** options.
- Nothing but `>` solution lines may follow the options. Stray lines there (typical of PDF text: a sentence that belongs to the next question, a lone `r` from a square root) are an error for a published question, but for a question that isn't published they are left out of it and recorded as a note on Review, so the paper still imports.
- Page footers (`MA   Page 12 of 66`) and `Q.11 – Q.35 Carry ONE mark each.` lines are dropped wherever they appear.
- An option may be empty (`- (b)`), for answers that are figures. Review won't let you publish the question until you give it some text.
- Don't start a statement line with `## `, `### `, `- (` or `>`, because those have the meanings above.

| Key            | Required    | Notes                                                                    |
| -------------- | ----------- | ------------------------------------------------------------------------ |
| `answer`     | yes         | `a` (MCQ), `a, c` (MSQ), `T`/`F` (TF), a number or a range `0.55 to 0.59` (NAT), the answer as text (SA) |
| `type`       | no          | `MCQ`, `MSQ`, `NAT`, `TF`, `SA`. Defaults to the section's type  |
| `topics`     | recommended | Comma-separated topic ids                                                |
| `difficulty` | no          | 1 easy, 2 medium, 3 hard                                                 |
| `status`     | no          | `draft`, `needs_review`, `published`                               |
| `tolerance`  | NAT only    | Allowed error either side, e.g.`0.01`                                  |
| `accept`     | SA only     | Another form to count as correct. Repeatable, one form per line         |
| `hint`       | no          | Repeatable; lines join. Shown on Solve before answering, never in a mock |
| `note`       | no          | Repeatable. Shown to you on Review only                                  |

A NAT range is stored as its middle value with half the width as the tolerance, so any answer from `0.55` to `0.59` is correct, and the site shows "0.55 to 0.59" as the answer. `30 to 30` means exactly 30. Don't give both a range and a `tolerance:`.

TF questions have no options in the file; the site shows True and False itself.

**Short answer (SA).** The student types their answer into a text box. Write the answer as you want students to see it (`answer: $\pm\pi/2$`; `$maths$` is typeset), then add an `accept:` line for each other wording that should also count:

```markdown
### 14
answer: $n=2k$ for every integer $k\ge1$
accept: even
accept: n is even
type: SA
```

A typed answer is marked correct if it matches the answer or any `accept:` line. Matching (`app/shortanswer.py`) ignores spaces, capital letters, `$`, LaTeX commands and a leading `x=`; reads numbers and expressions by value, so `1/2`, `0.5`, `\frac{2}{4}` agree, as do `4^2023` and `4^{2023}`, `ln 4 - ln 3` and `2 ln 2 - ln 3`, and `9!` and `362880`; and treats comma lists as sets, so `376, 625` and `625 and 376` agree, and `\pm x` stands for `x, -x`. Expressions can use `+ - * / ^ !`, brackets, `pi`, `e`, `gamma`, `sqrt`, `ln`, `exp`, `sin`, `cos`, `tan` and letters as variables (`n`, `r`, `alpha`): an expression with variables counts as equal when it gives the same value at three test values, so `3^(n-1)/2^(n-2)` and `2(3/2)^(n-1)` agree. A bare `1,-3,4` matches a key written `(1,-3,4)`. A bracketed interval such as `[-2,1]` is kept whole. Matrix and function names such as `tr(A)` are just letters, so `tr(A)` and `Trace(A)` do not agree: list both. Text that isn't an expression (a sentence) has to match as written once tidied, so list the likely wordings under `accept:`. Mind that a decimal is accepted when it agrees to about nine significant figures, which is deliberate.

Maths: write LaTeX with single backslashes (`\frac`, `\mathbb{R}`). Plain text is shown as typed, and `**bold**` works.

---

## 6. Subjects and topics

`data/subjects.yaml` lists the subjects (Mathematics, Physics, Chemistry, Biology, Computer Science, Learning, Information and Data Sciences, Science Education, following the TIFR GS papers), each with a two-level topic tree:

```yaml
- id: physics
  name: Physics
  description: One line for the Subjects page.
  aliases: [Physics (PhD)]
  topics:
    - id: classical-mechanics
      name: Classical Mechanics
      children:
        - {id: oscillations, name: Small oscillations and waves}
```

**Which subject a paper belongs to** comes from its `subject:` line, matched against each subject's `id`, `name` and `aliases`, ignoring capitals. So `subject: Mathematics (PhD at CAM)` is filed under Mathematics. A subject that matches nothing is created, named as written, and Review lists it as a warning: add it to `subjects.yaml` (or fix the spelling) when you see one. A paper with no `subject:` line goes under the first subject in the file.

Students pick a subject (the pill in the header, or the Subjects page), and Browse, Mock exams, Profile, Bookmarks and the Notebook then only show papers in that subject. Opening a link to a question from another subject switches to that subject. Review always shows every subject.

**Topics**: questions refer to `classical-mechanics/oscillations`, or `classical-mechanics` for the whole branch. Top-level topic ids must be unique across all subjects. A topic id that isn't in the file is created automatically under the paper's subject, named from its id (`linear-algebra/jordan-form` becomes "Jordan form" under a new or existing "Linear algebra"). Review lists these as warnings. Add them to `subjects.yaml` when you want a better name.

**Generated mocks**: a blueprint in `data/blueprints/` with `subject: physics` is offered only in Physics. One with no `subject:` line is offered in every subject and draws from whichever subject it's started in.

---

## 7. The spreadsheet route

Fill in a copy of `data/paper-template.csv` (one row per question) and `data/paper-template.meta.yaml` (the front matter), then run:

```text
.venv\Scripts\python ingest\csv_to_paper.py my.csv my.meta.yaml -o data\papers\my-paper.md
```

The site picks up the new file by itself. Columns: `section`, `number`, `type`, `answer`, `topics`, `difficulty`, `tolerance`, `status`, `note`, `hint`, `statement`, `option_a`…`option_h`, `solution`. Separate several notes or hints in one cell with `|`. Save from Excel as "CSV UTF-8" so symbols survive. The converter stops with the row number if a row is broken.

---

## 8. Statuses and the Review screen

| Status           | Students see it | In mocks | Meaning                             |
| ---------------- | --------------- | -------- | ----------------------------------- |
| `draft`        | No              | No       | Not ready, or removed from its file |
| `needs_review` | No              | No       | Waiting for you to check it         |
| `published`    | Yes             | Yes      | Live                                |

On the Review screen:

- **Paper files** lists every file, the import result or error, and has the upload form and a "Re-read files now" button.
- The sidebar filters by status and paper.
- The editor shows the raw source, the editable record and a live student view. **Save** keeps the status, **Publish** / **Unpublish** change it, and **Discard changes** reloads.
- A question you've edited shows "Reset to file version" to drop your edits.

---

## 9. What the automatic sync does

Before handling a request, `app/papers.py` checks (at most once per second) whether any file in `data/papers/` or `data/subjects.yaml` has been added, changed or removed. If so it re-imports, in this order:

1. Loads `subjects.yaml` into the subject and topic tables.
2. Parses each `.md` file. A file that fails is recorded with its error and **skipped**. Its questions keep their last good version.
3. For each good file: finds its subject (creating it if unknown), creates unknown topics, writes the paper, then for each question inserts it if new, refreshes it if unedited, or leaves it alone if you edited it on Review.
4. Questions that were in the database for that paper but are no longer in the file are set to `draft` with a note ("No longer in …").
5. Papers whose file has disappeared are marked inactive and their questions set to `draft`. This step is skipped while any file is broken, so a half-edited file can't hide a paper.

Nothing is ever deleted, so student attempts and mock results stay valid. `flask --app app sync --reset` is the only thing that deletes data: it rebuilds the database from scratch and loses attempts and mock results.

---

## 10. Things to avoid

- **Changing a paper's `id`** after import creates a second paper; the old one disappears from the site (its file id is gone) but its rows stay. Pick the id once.
- **Renumbering questions** changes their ids (`<paper-id>-<section><number>`), so past attempts no longer match them.
- **Editing `app.db` by hand.** Use the files or the Review screen.
- **Publishing unverified answers.** Students see the answer after every check.

---

## 11. Common errors (shown on Review → Paper files)

| Error                                   | Cause                                             | Fix                                                      |
| --------------------------------------- | ------------------------------------------------- | -------------------------------------------------------- |
| `missing YAML front matter`           | The file doesn't start with`---`                | Line 1 must be`---`, and the block closes with `---` |
| `mapping values are not allowed here` | An unquoted value containing`: `                | Quote the value                                          |
| `front matter needs 'id'`             | Missing`id`, `exam` or `year`               | Add it                                                   |
| `paper id '…' is already used by …` | Two files share an`id`                          | Rename one id                                            |
| `heading '…' names no section`       | A`##` heading without a declared letter         | Match`sections:`                                       |
| `bad metadata line`                   | Usually a missing blank line before the statement | See section 5                                            |
| `no answer`                           | No`answer:` line                                | Add it, or move the paper to`papers-pending/`          |
| `MCQ needs options`                   | Options not written as`- (a) …`                | Fix the option lines                                     |
| `text after options`                  | Stray text after the options of a **published** question | Move it into the statement or a`>` solution line (not published: it's just a note on Review) |
| `answer … does not match N options`  | Answer letter out of range                        | Check the letter                                         |
| `options out of order`                | Labels not`a, b, c, …`                         | Relabel                                                  |

---

## 12. How the code works

### 12.1 Parsing (`ingest/parse_latex_md.py`)

`parse_paper_md(text)` returns `(paper, problems)`, or raises `PaperFormatError` with the question it failed on. It never touches the database. Each problem is a dict with `id`, `type`, `statement_latex`, `options`, `answer` (option indices, or `[value]` for NAT), `tolerance`, `topic_ids`, `difficulty`, `source` (exam, year, section, number), `status`, `review_notes`, `solution_latex`, `hint_latex` and `raw_source`.

### 12.2 Sync (`app/papers.py`)

`PaperSync.maybe_sync()` compares a signature (file names, sizes and modification times) with the last one, and calls `sync_all()` when it changes. `sync_all()` does the steps in section 9 and returns the report shown on Review. A lock prevents two requests syncing at once.

### 12.3 Storage (`app/db.py`)

SQLite, one connection per request on `flask.g`. List and dict columns are stored as JSON and decoded on read. New columns are added automatically on connect (the `MIGRATIONS` list), so an older `app.db` keeps working.

### 12.4 Pages (`app/views.py`, `app/templates/`)

| URL                   | Page                                                                                                                                     |
| --------------------- | ---------------------------------------------------------------------------------------------------------------------------------------- |
| `/`                 | Browse. Filters are GET parameters, so a filtered view can be bookmarked                                                                 |
| `/problem/<id>`     | Solve. GET shows the question and hint; POST grades the answer and shows the verdict and solution. Previous/next follow the same filters |
| `/mock`             | Start a replay or a generated mock; resume or view past ones                                                                             |
| `/mock/<id>`        | The timed exam (`static/js/mock.js`). Autosaves to `/mock/<id>/state`; submits to `/mock/<id>/submit`                              |
| `/mock/<id>/result` | Score, section and topic breakdown, question review                                                                                      |
| `/review`           | Review (needs the admin token). Editor posts to`/review/<id>`; upload posts to `/review/upload`                                      |

Students are identified by a random id in a signed session cookie, so attempts and mocks are private to each browser. The admin token is checked once at `/review/login` and remembered in the session.

Maths: the `tex` template filter (`app/__init__.py`) escapes text and wraps each `$…$` / `$$…$$` in a `<span class="math">`; `static/js/common.js` typesets those spans with KaTeX. Review's live preview uses a JavaScript copy of the same filter, so preview and student view match.

### 12.5 Grading and mocks (`app/scoring.py`, `app/queries.py`)

`grade()` returns correct, wrong, or `None` for blank. MCQ and TF need one choice; MSQ must match exactly; NAT must fall within the tolerance; SA is matched as described in section 5. `score_mock()` applies the paper's `scoring_rules` per section and builds the per-topic table.

A replay takes every published question of a paper in file order. A generated mock draws published, non-aptitude questions matching a blueprint's exams and section types, weighted by topic. The server holds the deadline. A mock still open 30 seconds after it is submitted automatically on the next request, using the last saved answers.

### 12.6 Tests

`tests/test_app.py` checks the answer keys against the PDF, the templates and CSV converter, every verdict, filters, hints (on Solve, never in mocks), mock scoring against a hand-computed score, auto-submit, resume, privacy, the Review editor, and the sync: new, changed, broken, removed and uploaded files. Run `.venv\Scripts\python -m pytest -q tests` after any change.

---

## 13. Checklist for a new paper

- [ ] Unique `id`, plus `exam`, `year`, `sections`, `scoring_rules`
- [ ] Values containing `: ` are quoted
- [ ] Every question has an `answer`, and options are written `- (a) …`
- [ ] `default_status` chosen deliberately
- [ ] File saved in `data/papers/` or uploaded on Review
- [ ] Review → Paper files shows *Imported*, and any warnings read
- [ ] Questions checked in the student view and published
- [ ] `scoring_rules.verified: true` only after checking the official marking scheme

## 14. Questions on the website (`flask export-web`)

The questions and the students live in two files so you can approve questions locally without touching anyone's data.

- `data/papers.db` holds papers, topics and questions with their status. Approving on the Review screen changes only this file.
- `data/app.db` holds accounts, attempts, notebooks, bookmarks and threads. Never copy it between machines.
- `flask export-web` writes `data/papers_web.db` with just the published questions (no review notes or raw extractions). Upload it to the website's `data` folder and rename it `papers.db`.
- A site with no files in `data/papers/` skips the automatic sync, so it keeps serving what is in `papers.db`.
- An older `app.db` is split automatically the first time it opens; a copy is kept as `app.db.before-papers-split`.
