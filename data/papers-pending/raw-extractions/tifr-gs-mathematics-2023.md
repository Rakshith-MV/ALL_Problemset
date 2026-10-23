---
id: tifr-gs-mathematics-2023
exam: TIFR GS Mathematics
year: 2023
subject: Mathematics
title: TIFR GS Mathematics 2023
duration_min: 120
default_status: needs_review
default_note: Extracted from the supplied question-paper PDF. Verify mathematical notation, question boundaries, and any answer markings before publishing.
source_note: Source PDF supplied by the user: GS2023_QP_MTH.pdf. Text was extracted from the PDF; layout/OCR artifacts may remain. No unmarked answer keys have been inferred.
sections:
  A: {name: "Part A", type: MCQ}
  B: {name: "Part B", type: TF}
scoring_rules:
  verified: false
  note: Scoring copied from the paper instructions where available. For free-response questions, 1 point per question is a normalized practice score, not an official mark allocation.
  by_section:
    A: {correct: 1, wrong: -1, blank: 0}
    B: {correct: 1, wrong: -1, blank: 0}
notation: |
  Standard notation and conventions are stated in the source question paper; see the original PDF for the complete conventions.
---

## Part A

### 1
answer: a
status: needs_review
note: Extracted question; verify source formatting and answer key before publishing.

Define f : R → R by f (x) = (3x2 + 1)/(x2 + 3). Let f ◦1 = f , and let f ◦n = f ◦(n−1) ◦ f for
all integers n ≥ 2. Which of the following statements is correct?
(a) lim f ◦n (1/2) = 1, and lim f ◦n (2) = 1.
n→∞ n→∞
◦n
(b) lim f (1/2) = 1, but lim f ◦n (2) does not exist.
n→∞ n→∞
(c) lim f ◦n (1/2) does not exist, but lim f ◦n (2) = 1.
n→∞ n→∞
(d) Neither lim f ◦n (1/2) nor lim f ◦n (2) exists.
n→∞ n→∞

### 2
answer: b
status: needs_review
note: Extracted question; verify source formatting and answer key before publishing.

Consider the following properties of a sequence {an }n of real numbers.
(I) lim an = 0.
n→∞
P∞
(II) There exists a sequence {in }n of positive integers such that n=1 ain converges.

Which of the following statements is correct?
(a) (I) implies (II), and (II) implies (I).
(b) (I) implies (II), but (II) does not imply (I).
(c) (I) does not imply (II), but (II) implies (I).
(d) (I) does not imply (II), and (II) does not imply (I).

### 3
answer: b
status: needs_review
note: Extracted question; verify source formatting and answer key before publishing.

Consider sequences {xn }n of real numbers such that
lim (x2n−1 + x2n ) = 2 and lim (x2n + x2n+1 ) = 3.
n→∞ n→∞

Which of the following statements is correct?
x2n+1
(a) For every such sequence {xn }n , lim = 1.
n→∞ x2n
x2n+1
(b) For every such sequence {xn }n , lim = −1.
n→∞ x2n
x2n+1
(c) For every such sequence {xn }n , lim = 3/2.
n→∞ x2n
x2n+1
(d) There exists such a sequence {xn }n , for which lim does not exist.
n→∞ x2n

### 4
answer: a
status: needs_review
note: Extracted question; verify source formatting and answer key before publishing.

Consider the function f : (0, ∞) → (0, ∞) given by f (x) = xex . Let
L : (0, ∞) → (0, ∞) be its inverse function. Which of the following statements is correct?
L(x)
(a) lim = 1.
x→∞ log x

L(x)
(b) lim = 1.
x→∞ (log x)2

L(x)
(c) lim √ = 1.
x→∞ log x
(d) None of the remaining three options is correct.

### 5
answer: b
status: needs_review
note: Extracted question; verify source formatting and answer key before publishing.

Let {bn }n be a monotonically increasing sequence of positive real numbers such that lim bn =
n→∞
∞. Which of the following statements is true about
n
1 X bk
lim ?
n→∞ bn k2
k=1

(a) The limit exists for all such sequences, and its value is always +∞.
(b) The limit exists for all such sequences, and its value is always 0.
(c) The limit exists for all such sequences, and its value is always 1.
(d) None of the remaining three options is correct.
2 n

### 6
answer: b
status: needs_review
note: Extracted question; verify source formatting and answer key before publishing.

For every positive integer n, define fn : [0, 1] → R by fn (x) = sin(n 1+n
x)+cos(e x)
2 x2 . Then
Z 1−sin(1/n)
lim fn (x) dx
n→∞ 0

equals
(a) 1.
(b) 0.
(c) ∞.
(d) 1/2.

### 7
answer: b
status: needs_review
note: Extracted question; verify source formatting and answer key before publishing.

Consider the functions f1 , f2 : (0, ∞) → R defined by
√ √
f1 (x) = x, and f2 (x) = x sin x.

Which of the following statements is correct?
(a) f1 and f2 are uniformly continuous.
(b) f1 is uniformly continuous, but f2 is not.
(c) f2 is uniformly continuous, but f1 is not.
(d) Neither f1 nor f2 is uniformly continuous.

### 8
answer: d
status: needs_review
note: Extracted question; verify source formatting and answer key before publishing.

Let x1 ∈ R2 \ {0} be fixed, and inductively define xn+1 = Axn for n ≥ 1, where A is the
2 × 2 real matrix given by √ !
3 1
A := 2 √2 .
− 21 2

Which of the following statements is correct?
(a) {xn }n is a convergent sequence.
(b) {xn }n is not a convergent sequence, but it has a convergent subsequence.
(c) lim kxn k = 0.
n→∞
(d) None of the remaining three options is correct.
 

### 9
answer: c
status: needs_review
note: Extracted question; verify source formatting and answer key before publishing.

Let T : M3 (R) → R3 be the linear map defined by T (A) = A  0 . Then the dimension
−1
of the kernel of T equals

(a) 2.
(b) 8.
(c) 1.
(d) None of the remaining three options.

### 10
answer: c
status: needs_review
note: Extracted question; verify source formatting and answer key before publishing.

Let V = {f (x) ∈ R[x] | f (0) = 0}, viewed as a real vector space. Consider the following
assertions:

(I) V contains three linearly independent polynomials of degree 2.
(II) V contains two linearly independent polynomials of degree 3.
Which of the following statements is correct?
(a) Both (I) and (II) are true.
(b) (I) is true, but (II) is false.
(c) (I) is false, but (II) is true.
(d) Neither (I) nor (II) is true.

### 11
answer: a
status: needs_review
note: Extracted question; verify source formatting and answer key before publishing.

Let C([−1, 1], R) denote the real vector space of continuous functions from [−1, 1] to R, and
consider the subspace

V = {f ∈ C([−1, 1], R) | f (−x) = f (x) for all x ∈ [−1, 1]}.

Define an inner product on C([−1, 1], R) by
Z 1
hf, gi = f (t)g(t) dt.
−1

What is the orthogonal complement of V in C([−1, 1], R)?
(a) {f ∈ C([−1, 1], R) | f (−x) = −f (x) for all x ∈ [−1, 1]}.
(b) {f ∈ C([−1, 1], R) | f (0) = 0}.
(c) V does not have an orthogonal complement in C([−1, 1], R).
(d) None of the remaining three options.

### 12
answer: a
status: needs_review
note: Extracted question; verify source formatting and answer key before publishing.

Consider pairs (X, d), where X is a set with 100 elements, and d : X × X → R is a function
such that d(x, y) = d(y, x) > 0 if x, y ∈ X are distinct, and d(x, x) = 0 for all x ∈ X. For
n < 100, let An be the statement:

For every such pair (X, d), there exists a subset X1 of X, with n elements,
such that (X1 , d|X1 ×X1 ) is a metric space.

Which of the following statements is correct?
(a) A2 is true, but A3 is not true.
(b) A3 is true, but A4 is not true.
(c) An is true for all n ≤ 10, but not for all n ≤ 25.
(d) An is true for all n ≤ 25.

### 13
answer: a
status: needs_review
note: Extracted question; verify source formatting and answer key before publishing.

Let {xn }n be a sequence in a metric space (X, d). Let f : X → R be defined by

f (x) = inf{d(x, xn ) | n ∈ N}.

Which of the following statements is correct?
(a) f is uniformly continuous on X.
(b) f is continuous on X, but not necessarily uniformly continuous.
(c) f is continuous on X if and only if X is compact.
(d) None of the remaining three options is correct.

### 14
answer: a
status: needs_review
note: Extracted question; verify source formatting and answer key before publishing.

The number of finite groups, up to isomorphism, with exactly two conjugacy classes, equals
(a) 1.

(b) 2.
(c) Greater than 2, but finite.
(d) Infinite.

### 15
answer: a
status: needs_review
note: Extracted question; verify source formatting and answer key before publishing.

Consider the following assertions about a commutative ring R with identity and elements
a, b ∈ R:
(I) There exist p, q ∈ R such that ap + bq = 1.
(II) There exist p, q ∈ R such that a2 p + b2 q = 1.
Then:
(a) (I) implies (II), and (II) implies (I).
(b) (I) implies (II), but (II) does not imply (I).
(c) (I) does not imply (II), but (II) implies (I).
(d) (I) does not imply (II), and (II) does not imply (I).

### 16
answer: a
status: needs_review
note: Extracted question; verify source formatting and answer key before publishing.

The number of elements of finite order in the group
  
 1 a b 
0 1 c  | a, b, c ∈ R
0 0 1
 

is
(a) 1.
(b) Finite, but not 1.
(c) Countably infinite.
(d) Uncountably infinite.

### 17
answer: a
status: needs_review
note: Extracted question; verify source formatting and answer key before publishing.

The value of
 
[
max  {x1 x2 . . . xk | x1 , . . . , xk ∈ N, and x1 + · · · + xk = 100}

k∈N
k≥1

equals
(a) 4 × 332 .
(b) 250 .
(c) 226 × 316 .
(d) None of the remaining three options.

### 18
answer: b
status: needs_review
note: Extracted question; verify source formatting and answer key before publishing.

Choose the option that completes the sentence correctly: There exists a 10 × 10 real sym-
metric matrix A, all of whose entries are nonnegative and all of whose diagonal entries are
positive, such that A10 has
(a) exactly 67 positive entries.
(b) exactly 68 positive entries.
(c) exactly 69 positive entries.
(d) exactly 70 positive entries.

### 19
answer: a
status: needs_review
note: Extracted question; verify source formatting and answer key before publishing.

The number of (nondegenerate Euclidean) triangles with sides of integer length and perimeter
8, up to congruence, is

(a) 1.
(b) 2.
(c) 3.
(d) 4.

### 20
answer: b
status: needs_review
note: Extracted question; verify source formatting and answer key before publishing.

Let
A = {(α, β) ∈ Z2 | the roots r1 , r2 , r3 of the polynomial
p(x) = x3 − 2x2 + αx − β satisfy r13 + r23 + r33 = 0}.

Which of the following statements is correct?

(a) A is infinite.
(b) A is empty.
(c) A is singleton.
(d) A is finite, but neither empty nor singleton.

## Part B

### 1
answer: T
status: needs_review
note: Extracted question; verify source formatting and answer key before publishing.

Let α be a positive real number, and let f : (0, 1) → R be a function such that |f (x)−f (y)| ≤
True
|x − y|α for all x, y ∈ (0, 1). Then f can be extended to a continuous function [0, 1] → R.

### 2
answer: F
status: needs_review
note: Extracted question; verify source formatting and answer key before publishing.

Suppose f, g : R → R are continuous functions such that f 2 + g 2 is uniformly continuous.
False
Then at least one of the two functions f and g is uniformly continuous.

### 3
answer: T
status: needs_review
note: Extracted question; verify source formatting and answer key before publishing.

Let {fn }n be a sequence of (not necessarily continuous) functions from [0, 1] to R. Let
f : [0, 1] → R be such that for any x ∈ [0, 1] and any sequence {xn }n consisting of elements True
from [0, 1], if lim xn = x, then lim fn (xn ) = f (x). Then f is continuous.
n→∞ n→∞

### 4
answer: F
status: needs_review
note: Extracted question; verify source formatting and answer key before publishing.

Let A, B ∈ M2 (Z/2Z) be such that tr(A) = tr(B) and tr(A2 ) = tr(B 2 ). Then A and B have
False
the same eigenvalues.

### 5
answer: F
status: needs_review
note: Extracted question; verify source formatting and answer key before publishing.

Let v1 , v2 , w1 , w2 be nonzero vectors in R2 . Then there exists a 2 × 2 real matrix A such
False
that Av1 = v2 and Aw1 = w2 .

### 6
answer: F
status: needs_review
note: Extracted question; verify source formatting and answer key before publishing.

Let A = (aij ) ∈ Mn (R) be such that aij ≥ 0 for all 1 ≤ i, j ≤ n. Assume that lim Am
m→∞ False
exists, and denote it by B = (bij ). Then, for all 1 ≤ i, j ≤ n, we have bij ∈ {0, 1}.

### 7
answer: T
status: needs_review
note: Extracted question; verify source formatting and answer key before publishing.

Given any monic polynomial f (x) ∈ R[x] of degree n, there exists a matrix A ∈ Mn (R) such
True
that its characteristic polynomial equals f .

### 8
answer: T
status: needs_review
note: Extracted question; verify source formatting and answer key before publishing.

If A ∈ M4 (Q) is such that its characteristic polynomial equals x4 +1, then A is diagonalizable
True
in M4 (C).

### 9
answer: T
status: needs_review
note: Extracted question; verify source formatting and answer key before publishing.

If A ∈ Mn (R) is such that AB = BA for all invertible matrices B ∈ Mn (R), then A = λ · Id True
for some λ ∈ R.

### 10
answer: T
status: needs_review
note: Extracted question; verify source formatting and answer key before publishing.

There exists a homeomorphism f : R → R such that f (2x) = 3f (x) for all x ∈ R. True

### 11
answer: F
status: needs_review
note: Extracted question; verify source formatting and answer key before publishing.

There exists a continuous bijection from [0, 1] × [0, 1] to {(x, y) ∈ R2 | x2 + y 2 ≤ 1}, which
False
is not a homeomorphism.

### 12
answer: T
status: needs_review
note: Extracted question; verify source formatting and answer key before publishing.

Let f ∈ C[z1 , . . . , zn ] be a nonzero polynomial (n ≥ 1), and let True

X = {z ∈ Cn | f (z) = 0}.

Then Cn \ X is path connected.

### 13
answer: T
status: needs_review
note: Extracted question; verify source formatting and answer key before publishing.

A connected metric space with at least two points is uncountable. True

### 14
answer: F
status: needs_review
note: Extracted question; verify source formatting and answer key before publishing.

If A and B are disjoint subsets of a metric space (X, d), then
False
inf{d(x, y) | x ∈ A, y ∈ B} 6= 0.

### 15
answer: T
status: needs_review
note: Extracted question; verify source formatting and answer key before publishing.

A countably infinite complete metric space has infinitely many isolated points (an element True
x of a metric space X is said to be an isolated point if {x} is an open subset of X).

### 16
answer: T
status: needs_review
note: Extracted question; verify source formatting and answer key before publishing.

Suppose G and H are two countably infinite abelian groups such that every nontrivial element
True
of G × H has order 7. Then G is isomorphic to H.

### 17
answer: T
status: needs_review
note: Extracted question; verify source formatting and answer key before publishing.

There exists a nonabelian group G of order 26 such that every proper subgroup of G is True
abelian.

### 18
answer: F
status: needs_review
note: Extracted question; verify source formatting and answer key before publishing.

Let G be a group generated by two elements x and y, each of order 2. Then G is finite. False

### 19
answer: F
status: needs_review
note: Extracted question; verify source formatting and answer key before publishing.

R[x]/(x4 + x2 + 2023) is an integral domain. False

### 20
answer: T
status: needs_review
note: Extracted question; verify source formatting and answer key before publishing.

Every finite group is isomorphic to a subgroup of a finite group generated by two elements. True
