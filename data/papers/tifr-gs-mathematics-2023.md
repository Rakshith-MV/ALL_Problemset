---
id: tifr-gs-mathematics-2023
exam: TIFR GS Mathematics
year: 2023
subject: Mathematics
title: TIFR GS 2023 Mathematics
duration_min: 180
answer_source: official
default_status: published
source_note: "Transcribed from GS2023_QP_MTH.pdf, answers as highlighted in that PDF."
sections:
  A: {name: Part A (multiple choice), type: MCQ}
  B: {name: Part B (True/False), type: TF}
scoring_rules:
  verified: false
  note: Placeholder marks and duration - the PDF has no instructions page. Replace with the official GS2023 marking scheme.
  by_section:
    A: {correct: 3, wrong: -1, blank: 0}
    B: {correct: 2, wrong: -1, blank: 0}
notation: |
  $\mathbb{N}$ denotes the set of natural numbers $\{0, 1, \dots\}$, $\mathbb{Z}$ the integers, $\mathbb{Q}$ the rationals, $\mathbb{R}$ the reals and $\mathbb{C}$ the complex numbers, with the usual algebraic and metric structures. Subsets of $\mathbb{R}^n$ are metric spaces with the Euclidean distance; $\|x\|$ is the Euclidean norm. All rings are associative, with a multiplicative identity. For a ring $R$, $M_n(R)$ is the ring of $n \times n$ matrices over $R$, with identity $\mathrm{Id}$; $M_n(\mathbb{R})$ has the topology of $\mathbb{R}^{n^2}$. $R[x_1, \dots, x_n]$ is the polynomial ring. All logarithms are natural logarithms. $A \setminus B = \{a \in A \mid a \notin B\}$. For a finite group $G$ and $S \subset G$, $S$ generates $G$ if no proper subgroup contains $S$. $f|_{X_1}$ is the restriction of $f$ to $X_1$.
---

## Part A

### 1
answer: a
topics: real-analysis/sequences-series

Define $f : \mathbb{R} \to \mathbb{R}$ by $f(x) = (3x^2 + 1)/(x^2 + 3)$. Let $f^{\circ 1} = f$, and let $f^{\circ n} = f^{\circ(n-1)} \circ f$ for all integers $n \ge 2$. Which of the following statements is correct?

- (a) $\lim_{n \to \infty} f^{\circ n}(1/2) = 1$, and $\lim_{n \to \infty} f^{\circ n}(2) = 1$.
- (b) $\lim_{n \to \infty} f^{\circ n}(1/2) = 1$, but $\lim_{n \to \infty} f^{\circ n}(2)$ does not exist.
- (c) $\lim_{n \to \infty} f^{\circ n}(1/2)$ does not exist, but $\lim_{n \to \infty} f^{\circ n}(2) = 1$.
- (d) Neither $\lim_{n \to \infty} f^{\circ n}(1/2)$ nor $\lim_{n \to \infty} f^{\circ n}(2)$ exists.

### 2
answer: b
topics: real-analysis/sequences-series

Consider the following properties of a sequence $\{a_n\}_n$ of real numbers.
(I) $\lim_{n \to \infty} a_n = 0$.
(II) There exists a sequence $\{i_n\}_n$ of positive integers such that $\sum_{n=1}^\infty a_{i_n}$ converges.
Which of the following statements is correct?

- (a) (I) implies (II), and (II) implies (I).
- (b) (I) implies (II), but (II) does not imply (I).
- (c) (I) does not imply (II), but (II) implies (I).
- (d) (I) does not imply (II), and (II) does not imply (I).

### 3
answer: b
topics: real-analysis/sequences-series

Consider sequences $\{x_n\}_n$ of real numbers such that
$$\lim_{n \to \infty}(x_{2n-1} + x_{2n}) = 2 \quad \text{and} \quad \lim_{n \to \infty}(x_{2n} + x_{2n+1}) = 3.$$
Which of the following statements is correct?

- (a) For every such sequence $\{x_n\}_n$, $\lim_{n \to \infty} \frac{x_{2n+1}}{x_{2n}} = 1$.
- (b) For every such sequence $\{x_n\}_n$, $\lim_{n \to \infty} \frac{x_{2n+1}}{x_{2n}} = -1$.
- (c) For every such sequence $\{x_n\}_n$, $\lim_{n \to \infty} \frac{x_{2n+1}}{x_{2n}} = 3/2$.
- (d) There exists such a sequence $\{x_n\}_n$, for which $\lim_{n \to \infty} \frac{x_{2n+1}}{x_{2n}}$ does not exist.

### 4
answer: a
topics: real-analysis/differentiation

Consider the function $f : (0, \infty) \to (0, \infty)$ given by $f(x) = xe^x$. Let $L : (0, \infty) \to (0, \infty)$ be its inverse function. Which of the following statements is correct?

- (a) $\lim_{x \to \infty} \frac{L(x)}{\log x} = 1$.
- (b) $\lim_{x \to \infty} \frac{L(x)}{(\log x)^2} = 1$.
- (c) $\lim_{x \to \infty} \frac{L(x)}{\sqrt{\log x}} = 1$.
- (d) None of the remaining three options is correct.

### 5
answer: b
topics: real-analysis/sequences-series

Let $\{b_n\}_n$ be a monotonically increasing sequence of positive real numbers such that $\lim_{n \to \infty} b_n = \infty$. Which of the following statements is true about
$$\lim_{n \to \infty} \frac{1}{b_n}\sum_{k=1}^n \frac{b_k}{k^2}?$$

- (a) The limit exists for all such sequences, and its value is always $+\infty$.
- (b) The limit exists for all such sequences, and its value is always $0$.
- (c) The limit exists for all such sequences, and its value is always $1$.
- (d) None of the remaining three options is correct.

### 6
answer: b
topics: real-analysis/integration

For every positive integer $n$, define $f_n : [0, 1] \to \mathbb{R}$ by $f_n(x) = \frac{\sin(n^2x) + \cos(e^nx)}{1 + n^2x^2}$. Then
$$\lim_{n \to \infty} \int_0^{1 - \sin(1/n)} f_n(x)\,dx$$
equals

- (a) $1$.
- (b) $0$.
- (c) $\infty$.
- (d) $1/2$.

### 7
answer: b
topics: real-analysis/continuity

Consider the functions $f_1, f_2 : (0, \infty) \to \mathbb{R}$ defined by
$$f_1(x) = \sqrt{x}, \quad \text{and} \quad f_2(x) = \sqrt{x}\sin x.$$
Which of the following statements is correct?

- (a) $f_1$ and $f_2$ are uniformly continuous.
- (b) $f_1$ is uniformly continuous, but $f_2$ is not.
- (c) $f_2$ is uniformly continuous, but $f_1$ is not.
- (d) Neither $f_1$ nor $f_2$ is uniformly continuous.

### 8
answer: b
topics: real-analysis/sequences-series, linear-algebra/matrices

Let $x_1 \in \mathbb{R}^2 \setminus \{0\}$ be fixed, and inductively define $x_{n+1} = Ax_n$ for $n \ge 1$, where $A$ is the $2 \times 2$ real matrix given by
$$A := \begin{pmatrix} \frac{\sqrt{3}}{2} & \frac{1}{2} \\ -\frac{1}{2} & \frac{\sqrt{3}}{2} \end{pmatrix}.$$
Which of the following statements is correct?

- (a) $\{x_n\}_n$ is a convergent sequence.
- (b) $\{x_n\}_n$ is not a convergent sequence, but it has a convergent subsequence.
- (c) $\lim_{n \to \infty} \|x_n\| = 0$.
- (d) None of the remaining three options is correct.

### 9
answer: d
topics: linear-algebra/linear-maps

Let $T : M_3(\mathbb{R}) \to \mathbb{R}^3$ be the linear map defined by $T(A) = A\begin{pmatrix} 1 \\ 0 \\ -1 \end{pmatrix}$. Then the dimension of the kernel of $T$ equals

- (a) $2$.
- (b) $8$.
- (c) $1$.
- (d) None of the remaining three options.

### 10
answer: c
topics: linear-algebra/vector-spaces

Let $V = \{f(x) \in \mathbb{R}[x] \mid f(0) = 0\}$, viewed as a real vector space. Consider the following assertions:
(I) $V$ contains three linearly independent polynomials of degree $2$.
(II) $V$ contains two linearly independent polynomials of degree $3$.
Which of the following statements is correct?

- (a) Both (I) and (II) are true.
- (b) (I) is true, but (II) is false.
- (c) (I) is false, but (II) is true.
- (d) Neither (I) nor (II) is true.

### 11
answer: a
topics: functional-analysis/banach-hilbert

Let $C([-1, 1], \mathbb{R})$ denote the real vector space of continuous functions from $[-1, 1]$ to $\mathbb{R}$, and consider the subspace
$$V = \{f \in C([-1, 1], \mathbb{R}) \mid f(-x) = f(x) \text{ for all } x \in [-1, 1]\}.$$
Define an inner product on $C([-1, 1], \mathbb{R})$ by
$$\langle f, g \rangle = \int_{-1}^1 f(t)g(t)\,dt.$$
What is the orthogonal complement of $V$ in $C([-1, 1], \mathbb{R})$?

- (a) $\{f \in C([-1, 1], \mathbb{R}) \mid f(-x) = -f(x) \text{ for all } x \in [-1, 1]\}$.
- (b) $\{f \in C([-1, 1], \mathbb{R}) \mid f(0) = 0\}$.
- (c) $V$ does not have an orthogonal complement in $C([-1, 1], \mathbb{R})$.
- (d) None of the remaining three options.

### 12
answer: a
topics: topology/metric-spaces

Consider pairs $(X, d)$, where $X$ is a set with $100$ elements, and $d : X \times X \to \mathbb{R}$ is a function such that $d(x, y) = d(y, x) > 0$ if $x, y \in X$ are distinct, and $d(x, x) = 0$ for all $x \in X$. For $n < 100$, let $A_n$ be the statement:
For every such pair $(X, d)$, there exists a subset $X_1$ of $X$, with $n$ elements, such that $(X_1, d|_{X_1 \times X_1})$ is a metric space.
Which of the following statements is correct?

- (a) $A_2$ is true, but $A_3$ is not true.
- (b) $A_3$ is true, but $A_4$ is not true.
- (c) $A_n$ is true for all $n \le 10$, but not for all $n \le 25$.
- (d) $A_n$ is true for all $n \le 25$.

### 13
answer: a
topics: topology/metric-spaces

Let $\{x_n\}_n$ be a sequence in a metric space $(X, d)$. Let $f : X \to \mathbb{R}$ be defined by
$$f(x) = \inf\{d(x, x_n) \mid n \in \mathbb{N}\}.$$
Which of the following statements is correct?

- (a) $f$ is uniformly continuous on $X$.
- (b) $f$ is continuous on $X$, but not necessarily uniformly continuous.
- (c) $f$ is continuous on $X$ if and only if $X$ is compact.
- (d) None of the remaining three options is correct.

### 14
answer: a
topics: algebra/groups

The number of finite groups, up to isomorphism, with exactly two conjugacy classes, equals

- (a) $1$.
- (b) $2$.
- (c) Greater than $2$, but finite.
- (d) Infinite.

### 15
answer: a
topics: algebra/rings-fields

Consider the following assertions about a commutative ring $R$ with identity and elements $a, b \in R$:
(I) There exist $p, q \in R$ such that $ap + bq = 1$.
(II) There exist $p, q \in R$ such that $a^2p + b^2q = 1$.
Then:

- (a) (I) implies (II), and (II) implies (I).
- (b) (I) implies (II), but (II) does not imply (I).
- (c) (I) does not imply (II), but (II) implies (I).
- (d) (I) does not imply (II), and (II) does not imply (I).

### 16
answer: a
topics: algebra/groups

The number of elements of finite order in the group
$$\left\{\begin{pmatrix} 1 & a & b \\ 0 & 1 & c \\ 0 & 0 & 1 \end{pmatrix} \;\middle|\; a, b, c \in \mathbb{R}\right\}$$
is

- (a) $1$.
- (b) Finite, but not $1$.
- (c) Countably infinite.
- (d) Uncountably infinite.

### 17
answer: a
topics: number-theory/elementary

The value of
$$\max\left(\bigcup_{\substack{k \in \mathbb{N} \\ k \ge 1}} \{x_1x_2\cdots x_k \mid x_1, \dots, x_k \in \mathbb{N}, \text{ and } x_1 + \cdots + x_k = 100\}\right)$$
equals

- (a) $4 \times 3^{32}$.
- (b) $2^{50}$.
- (c) $2^{26} \times 3^{16}$.
- (d) None of the remaining three options.

### 18
answer: b
topics: linear-algebra/matrices

Choose the option that completes the sentence correctly: There exists a $10 \times 10$ real symmetric matrix $A$, all of whose entries are nonnegative and all of whose diagonal entries are positive, such that $A^{10}$ has

- (a) exactly $67$ positive entries.
- (b) exactly $68$ positive entries.
- (c) exactly $69$ positive entries.
- (d) exactly $70$ positive entries.

### 19
answer: a
topics: probability/counting

The number of (nondegenerate Euclidean) triangles with sides of integer length and perimeter $8$, up to congruence, is

- (a) $1$.
- (b) $2$.
- (c) $3$.
- (d) $4$.

### 20
answer: b
topics: algebra/polynomials

Let
$$A = \{(\alpha, \beta) \in \mathbb{Z}^2 \mid \text{the roots } r_1, r_2, r_3 \text{ of } p(x) = x^3 - 2x^2 + \alpha x - \beta \text{ satisfy } r_1^3 + r_2^3 + r_3^3 = 0\}.$$
Which of the following statements is correct?

- (a) $A$ is infinite.
- (b) $A$ is empty.
- (c) $A$ is singleton.
- (d) $A$ is finite, but neither empty nor singleton.

## Part B

### 1
answer: T
topics: real-analysis/continuity

Let $\alpha$ be a positive real number, and let $f : (0, 1) \to \mathbb{R}$ be a function such that $|f(x) - f(y)| \le |x - y|^\alpha$ for all $x, y \in (0, 1)$. Then $f$ can be extended to a continuous function $[0, 1] \to \mathbb{R}$.

### 2
answer: F
topics: real-analysis/continuity

Suppose $f, g : \mathbb{R} \to \mathbb{R}$ are continuous functions such that $f^2 + g^2$ is uniformly continuous. Then at least one of the two functions $f$ and $g$ is uniformly continuous.

### 3
answer: T
topics: real-analysis/function-sequences

Let $\{f_n\}_n$ be a sequence of (not necessarily continuous) functions from $[0, 1]$ to $\mathbb{R}$. Let $f : [0, 1] \to \mathbb{R}$ be such that for any $x \in [0, 1]$ and any sequence $\{x_n\}_n$ consisting of elements from $[0, 1]$, if $\lim_{n \to \infty} x_n = x$, then $\lim_{n \to \infty} f_n(x_n) = f(x)$. Then $f$ is continuous.

### 4
answer: F
topics: linear-algebra/eigenvalues

Let $A, B \in M_2(\mathbb{Z}/2\mathbb{Z})$ be such that $\operatorname{tr}(A) = \operatorname{tr}(B)$ and $\operatorname{tr}(A^2) = \operatorname{tr}(B^2)$. Then $A$ and $B$ have the same eigenvalues.

### 5
answer: F
topics: linear-algebra/linear-maps

Let $v_1, v_2, w_1, w_2$ be nonzero vectors in $\mathbb{R}^2$. Then there exists a $2 \times 2$ real matrix $A$ such that $Av_1 = v_2$ and $Aw_1 = w_2$.

### 6
answer: F
topics: linear-algebra/matrices

Let $A = (a_{ij}) \in M_n(\mathbb{R})$ be such that $a_{ij} \ge 0$ for all $1 \le i, j \le n$. Assume that $\lim_{m \to \infty} A^m$ exists, and denote it by $B = (b_{ij})$. Then, for all $1 \le i, j \le n$, we have $b_{ij} \in \{0, 1\}$.

### 7
answer: T
topics: linear-algebra/matrices

Given any monic polynomial $f(x) \in \mathbb{R}[x]$ of degree $n$, there exists a matrix $A \in M_n(\mathbb{R})$ such that its characteristic polynomial equals $f$.

### 8
answer: T
topics: linear-algebra/canonical-forms

If $A \in M_4(\mathbb{Q})$ is such that its characteristic polynomial equals $x^4 + 1$, then $A$ is diagonalizable in $M_4(\mathbb{C})$.

### 9
answer: T
topics: linear-algebra/matrices

If $A \in M_n(\mathbb{R})$ is such that $AB = BA$ for all invertible matrices $B \in M_n(\mathbb{R})$, then $A = \lambda \cdot \mathrm{Id}$ for some $\lambda \in \mathbb{R}$.

### 10
answer: T
topics: real-analysis/continuity

There exists a homeomorphism $f : \mathbb{R} \to \mathbb{R}$ such that $f(2x) = 3f(x)$ for all $x \in \mathbb{R}$.

### 11
answer: F
topics: topology/compactness

There exists a continuous bijection from $[0, 1] \times [0, 1]$ to $\{(x, y) \in \mathbb{R}^2 \mid x^2 + y^2 \le 1\}$, which is not a homeomorphism.

### 12
answer: T
topics: topology/connectedness

Let $f \in \mathbb{C}[z_1, \dots, z_n]$ be a nonzero polynomial ($n \ge 1$), and let
$$X = \{z \in \mathbb{C}^n \mid f(z) = 0\}.$$
Then $\mathbb{C}^n \setminus X$ is path connected.

### 13
answer: T
topics: topology/connectedness

A connected metric space with at least two points is uncountable.

### 14
answer: F
topics: topology/metric-spaces

If $A$ and $B$ are disjoint subsets of a metric space $(X, d)$, then
$$\inf\{d(x, y) \mid x \in A, y \in B\} \ne 0.$$

### 15
answer: T
topics: topology/metric-spaces

A countably infinite complete metric space has infinitely many isolated points (an element $x$ of a metric space $X$ is said to be an isolated point if $\{x\}$ is an open subset of $X$).

### 16
answer: T
topics: algebra/groups

Suppose $G$ and $H$ are two countably infinite abelian groups such that every nontrivial element of $G \times H$ has order $7$. Then $G$ is isomorphic to $H$.

### 17
answer: T
topics: algebra/groups

There exists a nonabelian group $G$ of order $26$ such that every proper subgroup of $G$ is abelian.

### 18
answer: F
topics: algebra/groups

Let $G$ be a group generated by two elements $x$ and $y$, each of order $2$. Then $G$ is finite.

### 19
answer: F
topics: algebra/rings-fields, algebra/polynomials

$\mathbb{R}[x]/(x^4 + x^2 + 2023)$ is an integral domain.

### 20
answer: T
topics: algebra/groups

Every finite group is isomorphic to a subgroup of a finite group generated by two elements.
