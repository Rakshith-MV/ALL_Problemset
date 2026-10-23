---
# Every field below is read by ingest/parse_latex_md.py and api/seed.py.
# Copy this file to data/papers/<your-id>.md, fill it in, then run:
#     python -m api.seed
# Re-running seed is safe: it adds new questions and refreshes unedited ones,
# but never overwrites a question you've already fixed on the Review screen.

id: example-paper-2026          # must be unique across data/papers/*.md
exam: Example Exam              # shown in filters and on the Mock screen
year: 2026
subject: Mathematics             # its subject: an id, name or alias from data/subjects.yaml (Physics, Chemistry, ...)
title: Example Exam 2026
duration_min: 120                # used as the mock timer when this paper is replayed

# "needs_review" means every question starts hidden from students until you
# check and publish it on /review. Use "published" once you trust the source
# (e.g. a paper you wrote yourself, or one with a confirmed official key).
default_status: needs_review
default_note: Replace this with why the paper needs checking, e.g. "Answers are unofficial."

source_note: Where this paper came from, for your own reference (shown on the Review screen).

# One entry per section letter used in the "##" headings below.
sections:
  A: {name: Part A (multiple choice), type: MCQ}
  B: {name: Part B (True/False), type: TF}

# Scoring. "verified: false" shows a warning on Results until you set it true.
scoring_rules:
  verified: false
  note: Placeholder marks - replace with the real instructions before trusting mock scores.
  by_section:
    A: {correct: 3, wrong: -1, blank: 0}
    B: {correct: 2, wrong: -1, blank: 0}

# Optional: shown to students above every question from this paper, in Solve.
notation: |
  $\mathbb{N} = \{0, 1, \dots\}$; standard notation otherwise.
---

## Part A

### 1
answer: a
topics: linear-algebra/eigenvalues
difficulty: 2
hint: Think about what happens to the trace.

What is the trace of $\begin{pmatrix} 1 & 2 \\ 0 & 3 \end{pmatrix}$?

- (a) $4$
- (b) $2$
- (c) $3$
- (d) $6$

> The trace is the sum of the diagonal entries: $1 + 3 = 4$.

### 2
answer: b, c
type: MSQ
topics: algebra/groups
difficulty: 3
status: draft
note: One of our own, not from a past paper.

Which of the following are abelian groups?

- (a) $S_3$
- (b) $\mathbb{Z}/6\mathbb{Z}$
- (c) $(\mathbb{R}, +)$
- (d) $GL_2(\mathbb{R})$

## Part B

### 1
answer: T
topics: real-analysis/continuity

Every continuous function on a closed bounded interval is bounded.

### 2
answer: F
topics: topology/compactness
hint: Think about an open cover with no finite subcover.

Every subset of $\mathbb{R}$ is compact.
