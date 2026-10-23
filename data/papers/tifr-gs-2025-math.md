---
id: tifr-gs-2025-math
exam: TIFR GS Mathematics
year: 2025
subject: Mathematics
title: TIFR GS 2025 Mathematics
duration_min: 180
answer_source: official
source_note: "Transcribed from GS2025_GS2026_questions_with_answers.pdf; checked against GS2025_QP_Mathematics.pdf (official final answer key)."
sections:
  A: {name: Part A (multiple choice), type: MCQ}
  B: {name: Part B (True/False), type: TF}
scoring_rules:
  verified: false
  note: Placeholder marks. Replace with the official TIFR GS 2025 instructions before trusting mock scores.
  by_section:
    A: {correct: 3, wrong: -1, blank: 0}
    B: {correct: 2, wrong: -1, blank: 0}
notation: |
  $\mathbb{N} = \{0, 1, \dots\}$; $\#A$ is the cardinality of $A$ ($\infty$ if infinite); $A \setminus B = \{a \in A \mid a \notin B\}$; rings are associative with $1$; $M_n(R)$ is the ring of $n \times n$ matrices over $R$; $R[x_1, \dots, x_n]$ is the polynomial ring.
---

## Part A

### 1
answer: a
topics: number-theory/elementary, real-analysis/sequences-series
difficulty: 1
hint: $d(m)$ is odd exactly when $m$ is a perfect square. How many perfect squares are at most $n$?

For a positive integer $m$, let $d(m)$ denote the number of divisors of $m$, including $1$ and $m$. Define $a_n = \#\{1 \le m \le n \mid d(m) \text{ is odd}\}$. Find $\lim_{n \to \infty} a_n / n$.

- (a) $0$
- (b) $1$
- (c) $1/2$
- (d) None of the remaining three options

### 2
answer: d
topics: algebra/groups, linear-algebra/vector-spaces
difficulty: 1

Let $S_3$ be the symmetric group on $3$ letters and $V = \{f : S_3 \to \mathbb{R} \mid f(g) = f(g^3)\ \forall g \in S_3\}$, a real vector space. What is the dimension of $V$?

- (a) $1$
- (b) $2$
- (c) $3$
- (d) Greater than $3$

### 3
answer: a
topics: topology/connectedness
difficulty: 2

Let $S = \{(x, y) \in \mathbb{R}^2 \mid (x^3 + 1)^3 = (y^5 + 1)^5\}$. How many connected components does $S$ have?

- (a) $1$
- (b) $3$
- (c) Greater than $3$, but finite
- (d) Infinite

### 4
answer: c
topics: real-analysis/continuity, algebra/polynomials
difficulty: 2

Let $S = \{p \in \mathbb{R}[x] \mid p \text{ is not constant},\ |p(0)| < 1\}$ and, for $p \in S$, let $U_p = \{x \in \mathbb{R} \mid |p(x)| < 1\}$. Which of the following statements is correct?

- (a) There exists $p \in S$ such that $U_p$ is a union of infinitely many disjoint open intervals.
- (b) For each $p \in S$, $U_p$ is a union of infinitely many disjoint open intervals.
- (c) For each $p \in S$, $U_p$ is a union of finitely many open intervals.
- (d) There exists $p \in S$ such that $U_p$ is an unbounded set.

### 5
answer: b
topics: topology/metric-spaces
difficulty: 2

What is the number of functions $f : \mathbb{R} \setminus \{0, 1\} \to \mathbb{R} \setminus \{0, 1\}$ such that $|f(x) - f(y)| = |x - y|$ for all $x, y \in \mathbb{R} \setminus \{0, 1\}$?

- (a) $1$
- (b) $2$
- (c) Greater than $2$, but finite
- (d) Infinite

### 6
answer: a
topics: real-analysis/sequences-series
difficulty: 2
hint: Take logarithms. $\log\left(1 - \frac{1}{\sqrt{n}}\right)^n \approx -n/\sqrt{n} = -\sqrt{n}$, which dominates $n^{1/4}$.
hint: Compare the growth rate of $\sqrt{n}$ against $n^{1/4}$ as $n \to \infty$.

Let $x_n = \left(1 - \frac{1}{\sqrt{n}}\right)^n \exp\left(n^{1/4}\right)$. Which of the following statements is correct?

- (a) $\lim x_n = 0$ and $\sum_{n \ge 1} x_n$ converges.
- (b) $\lim x_n = 0$ but $\sum_{n \ge 1} x_n$ diverges.
- (c) $\lim x_n$ exists but is non-zero.
- (d) $\lim x_n$ does not exist.

### 7
answer: d
topics: real-analysis/continuity
difficulty: 2

Let $f : [0, 1] \to \mathbb{R}$ be given by $f(x) = \frac{1}{2^n}$ if $x = \frac{p}{2^n}$ with $p$ an odd integer, and $f(x) = 0$ otherwise. Which of the following statements is correct?

- (a) $f$ is continuous at $x \in [0, 1]$ if and only if $x$ is rational.
- (b) $f$ is continuous at $x \in [0, 1]$ if and only if $x$ is irrational.
- (c) $f$ is not continuous at $x$, for any $x \in [0, 1]$.
- (d) None of the remaining three statements is true.

### 8
answer: a
topics: topology/point-set
difficulty: 2

Let $\{q_n\}_{n \ge 1}$ be an enumeration of the rationals, so $q_m \ne q_n$ if $m \ne n$, and set
$$X = \bigcup_{n=1}^{\infty} \left(q_n - \frac{1}{n^2},\ q_n + \frac{1}{n^2}\right).$$
Which of the following statements is correct?

- (a) $X$ is dense in $\mathbb{R}$, but not equal to $\mathbb{R}$.
- (b) $X = \mathbb{R}$.
- (c) $X$ contains an open interval of length $10$.
- (d) None of the remaining three statements is correct.

### 9
answer: c
topics: linear-algebra/linear-maps
difficulty: 1

Consider the linear map $T : \mathbb{R}[x] \to \mathbb{R}[x]$ defined by $T(p(x)) = \frac{d}{dx}\big(x\, p(x)\big)$. Which of the following statements is correct?

- (a) $T$ is injective but not surjective.
- (b) $T$ is surjective but not injective.
- (c) $T$ is bijective.
- (d) $T$ is neither injective nor surjective.

### 10
answer: a
topics: linear-algebra/eigenvalues
difficulty: 1

Let
$$A = \begin{pmatrix} 1 & 2 & 1 \\ 2 & 1 & 2 \\ 1 & 2 & 1 \end{pmatrix}.$$
Consider the statements: (i) $A$ has a positive eigenvalue; (ii) $A$ has a negative eigenvalue. Which of the following statements is correct?

- (a) (i) and (ii) are true.
- (b) (i) and (ii) are false.
- (c) (i) is true and (ii) is false.
- (d) (ii) is true and (i) is false.

### 11
answer: c
topics: linear-algebra/matrices
difficulty: 2

Let $A$ be a nonzero $n \times n$ matrix with real entries, where $n > 1$. Consider the statements:
(i) If $A^2 = 0$ then $\operatorname{rank}(A) \le \lfloor n/2 \rfloor$.
(ii) If $\operatorname{rank}(A) \le \lfloor n/2 \rfloor$ then $A^2 = 0$.
Which of the following statements is correct?

- (a) (i) and (ii) are true.
- (b) (i) and (ii) are false.
- (c) (i) is true and (ii) is false.
- (d) (ii) is true and (i) is false.

### 12
answer: b
topics: topology/connectedness
difficulty: 2

Consider the subset of $\mathbb{R}^2$
$$S = \left\{\left(x, \sin\tfrac{1}{x}\right) \;\middle|\; x > 0\right\} \cup \left\{\left(0, \pm\tfrac{1}{n}\right) \;\middle|\; n \ge 1\right\}.$$
Which of the following statements is correct?

- (a) $S$ is path connected.
- (b) $S$ is connected, but not path connected.
- (c) $S$ is not connected, but has finitely many connected components.
- (d) $S$ has infinitely many connected components.

### 13
answer: a
topics: linear-algebra/invariant-subspaces
difficulty: 2

Consider the statements:
(i) Any linear map $\mathbb{R}^3 \to \mathbb{R}^3$ has a one-dimensional invariant subspace.
(ii) Any linear map $\mathbb{R}^3 \to \mathbb{R}^3$ has a two-dimensional invariant subspace.
Which of the following statements is correct?

- (a) (i) and (ii) are both true.
- (b) (i) and (ii) are both false.
- (c) (i) is true and (ii) is false.
- (d) (i) is false and (ii) is true.

### 14
answer: a
topics: linear-algebra/eigenvalues
difficulty: 1

Consider the statements:
(i) For any linear map $T : \mathbb{R}^3 \to \mathbb{R}^3$ with a two-dimensional kernel, the trace of $T$ is an eigenvalue of $T$.
(ii) For any linear map $T : \mathbb{R}^3 \to \mathbb{R}^3$ with a two-dimensional kernel, $X^2$ divides the characteristic polynomial of $T$.
Which of the following statements is correct?

- (a) (i) and (ii) are both true.
- (b) (i) and (ii) are both false.
- (c) (i) is true and (ii) is false.
- (d) (i) is false and (ii) is true.

### 15
answer: d
topics: real-analysis/function-sequences
difficulty: 1

For a positive integer $n$, define $f_n : \mathbb{R} \to \mathbb{R}$ by $f_n(x) = \sin(x/n)$. Consider the sequences $\{f_n\}_{n=1}^{\infty}$ and $\{f_n'\}_{n=1}^{\infty}$ of functions from $\mathbb{R}$ to $\mathbb{R}$. Which of the following statements is correct?

- (a) The sequences $\{f_n\}$ and $\{f_n'\}$ both converge uniformly on $\mathbb{R}$.
- (b) Neither of the sequences $\{f_n\}$ and $\{f_n'\}$ converges uniformly on $\mathbb{R}$.
- (c) The sequence $\{f_n\}$ converges uniformly on $\mathbb{R}$, but the sequence $\{f_n'\}$ does not.
- (d) The sequence $\{f_n'\}$ converges uniformly on $\mathbb{R}$, but the sequence $\{f_n\}$ does not.

### 16
answer: a
topics: linear-algebra/matrices
difficulty: 3

Let $n > 1$ be an integer and let $A = [a_{ij}]$ be the $n \times n$ matrix with $a_{i,i+1} = c_i$ for $i = 1, \dots, n-1$, $a_{n,1} = c_n$, where $c_1, \dots, c_n$ are real numbers, and all other entries $0$. Which of the following is correct regardless of $n$?

- (a) $\det(\mathrm{Id} - A^n) = 0$ if $\prod_{i=1}^n c_i = 1$.
- (b) $\det(\mathrm{Id} - A^n) > 0$ if $\prod_{i=1}^n c_i > 0$.
- (c) $\det(\mathrm{Id} - A^n) < 0$ if $\prod_{i=1}^n c_i > 1$.
- (d) $\det(\mathrm{Id} - A^n) > 0$ if $\prod_{i=1}^n c_i > 1$.

### 17
answer: c
topics: linear-algebra/matrices
difficulty: 2

Let $n \ge 1$. Consider non-zero $n \times n$ real matrices $A$ such that $\operatorname{tr}(AX) = 0$ for every real matrix $X$ with $\operatorname{tr}(X) = 0$. Consider the assertions:
(i) For every such matrix $A$, $\operatorname{tr}(A)^n = n^n \det(A)$.
(ii) For every such matrix $A$, the rank of $A$ is $n$.
Which of the following is correct?

- (a) (i) is correct and (ii) is incorrect.
- (b) (ii) is correct and (i) is incorrect.
- (c) (i) and (ii) are correct.
- (d) (i) and (ii) are incorrect.

### 18
answer: a
topics: real-analysis/function-sequences
difficulty: 2

Let $S$ be the set of functions $f : (0, 1) \to \mathbb{R}$ for which there is a sequence $\{f_n\}$ of twice continuously differentiable functions $(0, 1) \to \mathbb{R}$ converging uniformly to $f$. Which of the following statements is correct?

- (a) Any $f \in S$ is continuous, but there exists $f \in S$ that is not differentiable.
- (b) Any $f \in S$ is differentiable, but there exists $f \in S$ such that $f'$ is not continuous.
- (c) Any $f \in S$ is continuously differentiable, but there exists $f \in S$ such that $f''$ does not exist.
- (d) Any $f \in S$ is twice continuously differentiable.

### 19
answer: a
topics: real-analysis/continuity
difficulty: 2

For a function $f : [0, 1] \to \mathbb{R}$, let $\omega_f : [0, 1] \to \mathbb{R}$ be the oscillation of $f$, defined by
$$\omega_f(t) = \sup_{|x - y| \le t} |f(x) - f(y)|.$$
Which of the following statements is correct for every $f : [0, 1] \to \mathbb{R}$?

- (a) $f$ is continuous if and only if $\lim_{t \to 0^+} \omega_f(t) = 0$.
- (b) If $f$ is continuous then $\lim_{t \to 0^+} \omega_f(t) = 0$, but not conversely.
- (c) If $\lim_{t \to 0^+} \omega_f(t) = 0$ then $f$ is continuous, but not conversely.
- (d) None of the remaining three statements is correct.

### 20
answer: b
topics: algebra/polynomials
difficulty: 2

The number of real cubic polynomials of the form $x^3 + ax + b$, each of whose complex roots lies on the unit circle $S^1 = \{z \in \mathbb{C} \mid z\bar{z} = 1\}$, equals

- (a) $0$
- (b) $2$
- (c) $\infty$
- (d) None of the remaining three options

## Part B

### 1
answer: F
topics: algebra/polynomials
difficulty: 1

There exists a linear polynomial $p(x) \in \mathbb{R}[x]$ for which there exist exactly two subsets $S \subset \mathbb{R}$ such that $p(S) = S$ and $\#S = 2$.

### 2
answer: T
topics: algebra/groups
difficulty: 1

There are exactly $10$ abelian groups of order $2025$, up to isomorphism.

### 3
answer: T
topics: topology/point-set
difficulty: 2

If $A \subset \mathbb{R}$ is an uncountable subset, then there exist uncountably many elements $x \in A$ such that $x$ is a limit point of $A \setminus \{x\}$.

### 4
answer: F
topics: topology/point-set
difficulty: 1

There exists an open subset of $\mathbb{R}$ with uncountably many connected components.

### 5
answer: T
topics: topology/metric-spaces
difficulty: 2

Let $(X, d)$ be a nonempty complete metric space, and let $T : X \to X$ be a continuous map such that $T^2$ is a contraction, i.e., there exists $a < 1$ such that $d(T^2(x), T^2(y)) < a\, d(x, y)$ for all distinct $x, y \in X$. Then there exists a unique element $x \in X$ such that $T(x) = x$.

### 6
answer: T
topics: topology/metric-spaces
difficulty: 2

Let $S^2 = \{(x, y, z) \in \mathbb{R}^3 \mid x^2 + y^2 + z^2 = 1\}$ and let $d : S^2 \times S^2 \to \mathbb{R}$ be the restriction of the Euclidean metric on $\mathbb{R}^3$. If $f : S^2 \to S^2$ is a map such that $d(f(x), f(y)) = d(x, y)$ for all $x, y \in S^2$, then $f$ is surjective.

### 7
answer: F
topics: topology/connectedness
difficulty: 1

Let $C([0, 1], \mathbb{R})$ be the set of continuous functions from $[0, 1]$ to $\mathbb{R}$, equipped with the metric $d(f_1, f_2) = \sup_x |f_1(x) - f_2(x)|$, and let $X = \left\{f \;\middle|\; \int_0^1 f(t)\, dt \ne 0\right\}$. Then, with the induced metric, $X$ is connected.

### 8
answer: F
topics: linear-algebra/eigenvalues
difficulty: 2

Let $SO_4 = \{A \in M_4(\mathbb{R}) \mid AA^t = \mathrm{Id},\ \det A > 0\}$. Then every matrix in $SO_4$ has $1$ or $-1$ as an eigenvalue.

### 9
answer: T
topics: linear-algebra/linear-maps
difficulty: 2

Let $T$ be an endomorphism of a finite dimensional real vector space $V$, and let $W$ denote the image of $T$. Let $T'$ denote the restriction of $T$ to $W$. Then $T$ and $T'$ have the same trace.

### 10
answer: F
topics: algebra/groups
difficulty: 1

Every subgroup of $S^1 = \{z \in \mathbb{C} \mid z\bar{z} = 1\}$, viewed as a group under multiplication, is finite.

### 11
answer: F
topics: algebra/rings-fields
difficulty: 1

If $f : F \to F$ is a homomorphism of fields, then $f$ is surjective.

### 12
answer: T
topics: linear-algebra/linear-maps
difficulty: 1

Given any linear transformation $T : \mathbb{R}^2 \to \mathbb{R}^2$, there exist linear transformations $T_1, T_2 : \mathbb{R}^2 \to \mathbb{R}^2$ such that $(1, 0) \in \ker T_1$, $(0, 1) \in \operatorname{im} T_2$, and $T = T_1 + T_2$.

### 13
answer: T
topics: number-theory/elementary
difficulty: 1

For any positive integer $d$, the set $\{10^a - 10^b \mid a, b \text{ are distinct positive integers}\}$ contains a multiple of $d$.

### 14
answer: F
topics: real-analysis/differentiation
difficulty: 2

There exists $\theta \in (0, \pi/2)$ such that $\sin\theta + \sec\theta + \cot\theta = 3$.

### 15
answer: F
topics: algebra/groups
difficulty: 2

Let $m$ be a positive integer, and $S_m$ the symmetric group on $m$ letters. Let $n$ be a positive integer such that for every group $G$ of order $n$, there exists an injective group homomorphism $G \hookrightarrow S_m$. Then $m \ge n$.

### 16
answer: T
topics: algebra/groups
difficulty: 2

Let $\ell_1$ be the line in $\mathbb{R}^2$ joining $(0, 0)$ and $\left(\frac{1}{2}, \frac{\sqrt{3}}{2}\right)$, and $\ell_2$ the line joining $(0, 0)$ and $\left(\frac{\sqrt{3}}{2}, \frac{1}{2}\right)$. Consider the group of bijections $\mathbb{R}^2 \to \mathbb{R}^2$ under composition, and its subgroup $G$ generated by the reflections about $\ell_1$ and $\ell_2$. Then $G$ has exactly $12$ elements.

### 17
answer: F
topics: algebra/rings-fields
difficulty: 3

There are only finitely many subsets $I \subset \mathbb{N}$ with the property that
$$\left\{f(x) = \sum_{i=0}^{n} a_i x^i \in \mathbb{R}[x] \;\middle|\; n \in \mathbb{N},\ a_i \in \mathbb{Q} \text{ for all } i \in I\right\}$$
is a subring of $\mathbb{R}[x]$.

### 18
answer: T
topics: topology/point-set
difficulty: 1

There are uncountably many continuous functions $\mathbb{Q} \to \{0, 1\}$.

### 19
answer: F
topics: real-analysis/differentiation
difficulty: 2

Let $f : \mathbb{R} \to \mathbb{R}$ be a continuously differentiable function. Suppose there exists $C \in \mathbb{R}$ such that $f$ is injective on $(C, \infty)$. Then there exists $D \in \mathbb{R}$ such that $f'$ is injective on $(D, \infty)$.

### 20
answer: T
topics: real-analysis/continuity
difficulty: 1

If $f, g : [0, 1] \to \mathbb{R}$ are continuous and $f \cdot g = 0$, then one of $f$ or $g$ is zero on an open subset of $[0, 1]$.
