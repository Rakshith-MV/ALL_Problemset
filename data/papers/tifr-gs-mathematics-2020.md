---
id: tifr-gs-mathematics-2020
exam: TIFR GS Mathematics
year: 2020
subject: Mathematics
title: TIFR GS 2020 Mathematics
duration_min: 180
answer_source: official
default_status: published
source_note: "Transcribed from GS2020_QP_MTH.pdf, answers as marked in that PDF."
sections:
  A: {name: Part A (multiple choice), type: MCQ}
  B: {name: Part B (True/False), type: TF}
scoring_rules:
  verified: false
  note: Placeholder marks and duration - the PDF has no instructions page. Replace with the official GS2020 marking scheme.
  by_section:
    A: {correct: 3, wrong: -1, blank: 0}
    B: {correct: 2, wrong: -1, blank: 0}
notation: |
  $\mathbb{N}$ denotes the set of natural numbers $\{0, 1, \dots\}$, $\mathbb{Z}$ the integers, $\mathbb{Q}$ the rationals, $\mathbb{R}$ the reals and $\mathbb{C}$ the complex numbers, with the usual algebraic and metric structures. Subsets of $\mathbb{R}^n$ are metric spaces with the Euclidean distance. $M_n(\mathbb{R})$ and $M_n(\mathbb{C})$ are the spaces of $n \times n$ real and complex matrices; $I$ is the identity matrix. For $A \in M_n(\mathbb{C})$, $\operatorname{tr}(A)$ is its trace and $\det(A)$ its determinant. All rings are associative, with a multiplicative identity. For a ring $R$, $R[x]$ is the polynomial ring in one variable and $R^\times$ the group of units. All logarithms are natural logarithms. $A \setminus B = \{a \in A \mid a \notin B\}$.
---

## Part A

### 1
answer: b
topics: real-analysis/sequences-series

Consider the sequences $\{a_n\}_{n=1}^\infty$ and $\{b_n\}_{n=1}^\infty$ defined by
$$a_n = (2^n + 3^n)^{1/n} \quad \text{and} \quad b_n = \frac{n}{\sum_{i=1}^n \frac{1}{a_i}}.$$
What is the limit of $\{b_n\}_{n=1}^\infty$?

- (a) $2$.
- (b) $3$.
- (c) $5$.
- (d) The limit does not exist.

### 2
answer: b
topics: real-analysis/integration

Consider the set of continuous functions $f : [0, 1] \to \mathbb{R}$ that satisfy:
$$\int_0^1 f(x)(1 - f(x))\,dx = \frac{1}{4}.$$
Then the cardinality of this set is:

- (a) $0$.
- (b) $1$.
- (c) $2$.
- (d) more than $2$.

### 3
answer: a
topics: real-analysis/differentiation

Let $f : \mathbb{R} \to \mathbb{R}$ be defined as:
$$f(x) = \begin{cases} x^2 \sin\frac{1}{x}, & \text{if } x \ne 0, \text{ and} \\ 0, & \text{if } x = 0. \end{cases}$$
Which of the following statements is correct?

- (a) $f$ is a surjective function.
- (b) $f$ is bounded.
- (c) The derivative of $f$ exists and is continuous on $\mathbb{R}$.
- (d) $\{x \in \mathbb{R} \mid f(x) = 0\}$ is a finite set.

### 4
answer: b
topics: real-analysis/continuity

Let $\{a_n\}_{n=1}^\infty$ be a strictly increasing bounded sequence of real numbers such that $\lim_{n \to \infty} a_n = A$. Let $f : [a_1, A] \to \mathbb{R}$ be a continuous function such that for each positive integer $i$, $f|_{[a_i, a_{i+1}]} : [a_i, a_{i+1}] \to \mathbb{R}$ is either strictly increasing or strictly decreasing. Consider the set
$$B = \{M \in \mathbb{R} \mid \text{there exist infinitely many } x \in [a_1, A] \text{ such that } f(x) = M\}.$$
Then the cardinality of $B$ is:

- (a) necessarily $0$.
- (b) at most $1$.
- (c) possibly greater than $1$, but finite.
- (d) possibly infinite.

### 5
answer: d
topics: real-analysis/differentiation

Let $f : \mathbb{R} \to \mathbb{R}$ be a function that satisfies:
$$|f(x) - f(y)| \le |x - y|\,|\sin(x - y)|, \quad \text{for all } x, y \in \mathbb{R}.$$
Which of the following statements is correct?

- (a) $f$ is continuous but need not be uniformly continuous.
- (b) $f$ is uniformly continuous but not necessarily differentiable.
- (c) $f$ is differentiable, but its derivative may not be continuous.
- (d) $f$ is constant.

### 6
answer: b
topics: real-analysis/differentiation

Let
$$\mathcal{C} = \left\{f : \mathbb{R} \to \mathbb{R} \;\middle|\; f \text{ is differentiable, and } \lim_{x \to \infty}(2f(x) + f'(x)) = 0\right\}.$$
Which of the following statements is correct?

- (a) For each $L$ with $0 \ne L < \infty$, there exists $f \in \mathcal{C}$ such that $\lim_{x \to \infty} f(x) = L$.
- (b) For all $f \in \mathcal{C}$, $\lim_{x \to \infty} f(x) = 0$.
- (c) There exists $f \in \mathcal{C}$ such that $\lim_{x \to \infty} f(x)$ does not exist.
- (d) There exists $f \in \mathcal{C}$ such that $\lim_{x \to \infty} f(x) = \frac{1}{2}$.

### 7
answer: d
topics: real-analysis/integration

Let $f(x) = \frac{\log(2 + x)}{\sqrt{1 + x}}$ for $x \ge 0$, and $a_m = \frac{1}{m}\int_0^m f(t)\,dt$ for every positive integer $m$. Then the sequence $\{a_m\}_{m=1}^\infty$

- (a) diverges to $+\infty$.
- (b) has more than one limit point.
- (c) converges and satisfies $\lim_{m \to \infty} a_m = \frac{1}{2}\log 2$.
- (d) converges and satisfies $\lim_{m \to \infty} a_m = 0$.

### 8
answer: d
topics: real-analysis/continuity

Let $f : \mathbb{R} \to \mathbb{R}$ be a continuous function such that:
$$|f(x) - f(y)| \ge \log(1 + |x - y|), \quad \text{for all } x, y \in \mathbb{R}.$$
Then:

- (a) $f$ is injective but not surjective.
- (b) $f$ is surjective but not injective.
- (c) $f$ is neither injective nor surjective.
- (d) $f$ is bijective.

### 9
answer: a
topics: real-analysis/integration

What is the greatest integer less than or equal to
$$\sum_{n=1}^{9999} \frac{1}{\sqrt[4]{n}}?$$

- (a) $1332$
- (b) $1352$
- (c) $1372$
- (d) $1392$

### 10
answer: d
topics: topology/connectedness

Consider the following sentences:
(I) For every connected subset $Y$ of a metric space $X$, its interior $Y^\circ$ is connected.
(II) For every connected subset $Y$ of a metric space $X$, its boundary $\partial Y$ is connected.
Which of the following options is correct?

- (a) (I) is true, but (II) is false.
- (b) (II) is true, but (I) is false.
- (c) (I) and (II) are both true.
- (d) (I) and (II) are both false.

### 11
answer: c
topics: probability/probability

Consider a set $\{A_1, \dots, A_n\}$ of events, $n > 1$. Suppose that one of the events in $\{A_1, \dots, A_n\}$ is certain to occur, but that no more than two of them can occur. Suppose that for each $1 \le r, s \le n$ such that $r \ne s$, the probability of $A_r$ occurring is $p$, while the probability of both $A_r$ and $A_s$ occurring is $q$. Then:

- (a) $p \le 1/n$ and $q \le 2/n$.
- (b) $p \le 1/n$ and $q \ge 2/n$.
- (c) $p \ge 1/n$ and $q \le 2/n$.
- (d) $p \ge 1/n$ and $q \ge 2/n$.

### 12
answer: a
topics: algebra/polynomials

Let $\{z_1, z_2, \dots, z_7\}$ be a set of seven complex numbers with unit modulus. Assume that they form the vertices of a regular heptagon in the complex plane. Define
$$w = \sum_{i < j} z_iz_j.$$
Then:

- (a) $w = 0$.
- (b) $|w| = \sqrt{7}$.
- (c) $|w| = 7$.
- (d) $|w| = 1$.

### 13
answer: b
topics: algebra/groups, linear-algebra/matrices

Consider $\mathbb{R}^3$ as the space of $3 \times 1$ real matrices. The multiplicative group $GL_3(\mathbb{R})$ of invertible $3 \times 3$ real matrices acts on this space by left multiplication. What is the number of orbits for this action?

- (a) $1$.
- (b) $2$.
- (c) $4$.
- (d) $\infty$.

### 14
answer: d
topics: linear-algebra/vector-spaces

Let $V$ be a finite dimensional vector space over $\mathbb{R}$, and $W \subset V$ a subspace. Then $W \cap T(W) \ne \{0\}$ for every linear automorphism $T : V \to V$ if and only if:

- (a) $W = V$.
- (b) $\dim W < \frac{1}{2}\dim V$.
- (c) $\dim W = \frac{1}{2}\dim V$.
- (d) $\dim W > \frac{1}{2}\dim V$.

### 15
answer: a
topics: linear-algebra/canonical-forms

Let $A \in M_n(\mathbb{C})$. Then $\begin{pmatrix} A & A \\ 0 & A \end{pmatrix}$ is diagonalizable if and only if:

- (a) $A = 0$.
- (b) $A = I$.
- (c) $n = 2$.
- (d) None of the other three options.

### 16
answer: c
topics: linear-algebra/linear-maps

Let $T : \mathbb{C} \to \mathbb{R}$ be the map defined by $T(z) = z + \bar{z}$. For a $\mathbb{C}$-vector space $V$, consider the map
$$\varphi : \{f : V \to \mathbb{C} \mid f \text{ is } \mathbb{C}\text{-linear}\} \to \{g : V \to \mathbb{R} \mid g \text{ is } \mathbb{R}\text{-linear}\},$$
defined by $\varphi(f) = T \circ f$. Then this map is

- (a) injective, but not surjective.
- (b) surjective, but not injective.
- (c) bijective.
- (d) neither injective nor surjective.

### 17
answer: b
topics: linear-algebra/canonical-forms

Which of the following statements is correct for every linear transformation $T : \mathbb{R}^3 \to \mathbb{R}^3$ such that $T^3 - T^2 - T + I = 0$?

- (a) $T$ is invertible as well as diagonalizable.
- (b) $T$ is invertible, but not necessarily diagonalizable.
- (c) $T$ is diagonalizable, but not necessarily invertible.
- (d) None of the other three statements.

### 18
answer: a
topics: linear-algebra/matrices

Let $n \ge 2$. Which of the following statements is true for every $n \times n$ real matrix $A$ of rank one?

- (a) There exist matrices $P, Q \in M_n(\mathbb{R})$ such that all the entries of the matrix $PAQ$ are equal to $1$.
- (b) There exists an invertible matrix $P \in M_n(\mathbb{R})$ such that $PAP^{-1}$ is a diagonal matrix.
- (c) $A$ has a nonzero eigenvalue.
- (d) The vector $(1, 1, \dots, 1) \in \mathbb{R}^n$ is an eigenvector for $A$.

### 19
answer: c
topics: algebra/polynomials

Let $m, n$ be positive integers. Then the greatest common divisor (gcd) of the polynomials $x^m - 1$ and $x^n - 1$ in the ring $\mathbb{C}[x]$ equals

- (a) $x^{\min(m, n)} - 1$.
- (b) $x - 1$.
- (c) $x^{\gcd(m, n)} - 1$.
- (d) None of the other three options.

### 20
answer: b
topics: algebra/groups

Let $A_4$ denote the group of even permutations of $\{1, 2, 3, 4\}$. Consider the following statements:
(I) There exists a surjective group homomorphism $A_4 \to \mathbb{Z}/4\mathbb{Z}$.
(II) There exists a surjective group homomorphism $A_4 \to \mathbb{Z}/3\mathbb{Z}$.
Which of the following statements is correct?

- (a) (I) is true and (II) is false.
- (b) (II) is true and (I) is false.
- (c) (I) and (II) are both true.
- (d) (I) and (II) are both false.

## Part B

### 1
answer: F
topics: real-analysis/continuity

There exists no monotone function $f : \mathbb{R} \to \mathbb{R}$ which is discontinuous at every rational number.

### 2
answer: T
topics: topology/point-set

Let $C([0, 1])$ denote the set of continuous real valued functions on $[0, 1]$, and $\mathbb{R}^{\mathbb{N}}$ the set of all sequences of real numbers. Then there exists an injective map from $C([0, 1])$ to $\mathbb{R}^{\mathbb{N}}$.

### 3
answer: T
topics: real-analysis/sequences-series

Let $\{a_n\}_{n=1}^\infty$ be a bounded sequence of positive real numbers. Then:
$$\limsup_{n \to \infty} \frac{1}{a_n} = \frac{1}{\liminf_{n \to \infty} a_n}.$$

### 4
answer: T
topics: real-analysis/function-sequences

Let $C([0, 1])$ denote the metric space of continuous real valued functions on $[0, 1]$ under the supremum metric, i.e., the distance between $f$ and $g$ in $C([0, 1])$ equals $\sup\{|f(x) - g(x)| \mid x \in [0, 1]\}$. Let $Q \subset C([0, 1])$ be the set of all polynomials in $\mathbb{R}[x]$ in which the coefficient of $x^2$ is $0$. Then $Q$ is dense in $C([0, 1])$.

### 5
answer: F
topics: topology/metric-spaces

If $X$ is a metric space such that every continuous function $f : X \to \mathbb{R}$ is uniformly continuous, then $X$ is compact.

### 6
answer: T
topics: topology/metric-spaces

Let $X$ be a metric space, and let $C(X)$ denote the $\mathbb{R}$-vector space of continuous real valued functions on $X$. Then $X$ is infinite if and only if $\dim_{\mathbb{R}} C(X) = \infty$.

### 7
answer: T
topics: topology/connectedness

Let $A$ be a countable union of lines in $\mathbb{R}^3$. Then $\mathbb{R}^3 \setminus A$ is connected.

### 8
answer: T
topics: linear-algebra/linear-maps

An invertible linear map from $\mathbb{R}^2$ to itself takes parallel lines to parallel lines.

### 9
answer: F
topics: linear-algebra/canonical-forms

For any matrix $C$ with entries in $\mathbb{C}$, let $m(C)$ denote the minimal polynomial of $C$, and $p(C)$ its characteristic polynomial. Then for any $n \in \mathbb{N}$, two matrices $A, B \in M_n(\mathbb{C})$ are similar if and only if $m(A) = m(B)$ and $p(A) = p(B)$.

### 10
answer: T
topics: linear-algebra/matrices

Let $A, B \in M_3(\mathbb{R})$. Then
$$\det(AB - BA) = \frac{\operatorname{tr}[(AB - BA)^3]}{3}.$$

### 11
answer: F
topics: linear-algebra/eigenvalues

There exist an integer $r \ge 1$ and a symmetric matrix $A \in M_r(\mathbb{R})$ such that for all $n \in \mathbb{N}$, we have:
$$2^{\sqrt{n}} \le |\operatorname{tr}(A^n)| \le 2020 \cdot 2^{\sqrt{n}}.$$

### 12
answer: T
topics: algebra/polynomials

The polynomial $1 + x + \frac{x^2}{2!} + \cdots + \frac{x^{101}}{101!}$ is irreducible in $\mathbb{Q}[x]$.

### 13
answer: F
topics: algebra/groups, number-theory/elementary

There exists an integer $n > 3$ such that the group of units of the ring $\mathbb{Z}/2^n\mathbb{Z}$ is cyclic.

### 14
answer: F
topics: algebra/rings-fields

For every surjective ring homomorphism $\varphi : R \to S$, we have $\varphi(R^\times) = S^\times$.

### 15
answer: F
topics: algebra/groups

Let $G$ be a finite group and $P$ a $p$-Sylow subgroup of $G$, where $p$ is a prime number. Then for every subgroup $H$ of $G$, $H \cap P$ is a $p$-Sylow subgroup of $H$.

### 16
answer: T
topics: algebra/groups

Let $G$ be an abelian group, with identity element $e$. If
$$\{g \in G \mid g = e \text{ or } g \text{ has infinite order}\}$$
is a subgroup of $G$, then either all elements of $G \setminus \{e\}$ have infinite order, or all elements of $G$ have finite order.

### 17
answer: F
topics: algebra/groups

There exists a natural number $n$, with $1 < n \le 10$, such that $x^n$ and $x$ are conjugate for every element $x$ of $S_7$, the group of permutations of $\{1, \dots, 7\}$.

### 18
answer: F
topics: algebra/rings-fields

Every noncommutative ring has at least $10$ elements.

### 19
answer: T
topics: number-theory/elementary

Let $\{a_n\}_{n=1}^\infty$ be a sequence of elements in $\{0, 1\}$ such that for all positive integers $n$, $\sum_{i=n}^{n+9} a_i$ is divisible by $3$. Then there exists a positive integer $k$ such that $a_{n+k} = a_n$ for all positive integers $n$.

### 20
answer: T
topics: number-theory/elementary

The interior of any strip bounded by two parallel lines in $\mathbb{R}^2$, of width strictly greater than $1$, contains a point with integer coordinates.
