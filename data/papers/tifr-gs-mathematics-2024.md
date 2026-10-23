---
id: tifr-gs-mathematics-2024
exam: TIFR GS Mathematics
year: 2024
subject: Mathematics
title: TIFR GS 2024 Mathematics
duration_min: 180
answer_source: official
default_status: published
source_note: "Transcribed from GS2024_QP_Maths.pdf, answers as marked in that PDF."
sections:
  A: {name: Part A (multiple choice), type: MCQ}
  B: {name: Part B (True/False), type: TF}
scoring_rules:
  verified: false
  note: Placeholder marks and duration - the PDF has no instructions page. Replace with the official GS2024 marking scheme.
  by_section:
    A: {correct: 3, wrong: -1, blank: 0}
    B: {correct: 2, wrong: -1, blank: 0}
notation: |
  $\mathbb{N}$ denotes the set of natural numbers $\{0, 1, \dots\}$, $\mathbb{Z}$ the integers, $\mathbb{Q}$ the rationals, $\mathbb{R}$ the reals and $\mathbb{C}$ the complex numbers, with the usual algebraic and metric structures. Subsets of $\mathbb{R}^n$ are metric spaces with the Euclidean distance. All rings are associative, with a multiplicative identity. For a ring $R$, $M_n(R)$ is the ring of $n \times n$ matrices over $R$, with identity $\mathrm{Id}$ or $\mathrm{Id}_n$; $R[x_1, \dots, x_n]$ is the polynomial ring. $\#A$ is the cardinality of $A$ ($\infty$ if $A$ is infinite). $A \setminus B = \{a \in A \mid a \notin B\}$. For a finite group $G$ and $S \subset G$, $S$ generates $G$ if no proper subgroup of $G$ contains $S$.
---

## Part A

### 1
answer: b
topics: algebra/groups

What is the number of even positive integers $n$ such that every group of order $n$ is abelian?

- (a) $1$
- (b) $2$
- (c) Greater than $2$, but finite
- (d) Infinite

### 2
answer: b
topics: real-analysis/differentiation

Let $n$ be a positive integer, and let
$$S = \{g \in \mathbb{R}[x] \mid g \text{ is a polynomial of degree at most } n\}.$$
For $g \in S$, let $A_g = \{x \in \mathbb{R} \mid e^x = g(x)\} \subset \mathbb{R}$. Let
$$m = \min\{\#A_g \mid g \in S\}, \quad \text{and} \quad M = \max\{\#A_g \mid g \in S\}.$$
Then

- (a) $m = 0$, $M = n$
- (b) $m = 0$, $M = n + 1$
- (c) $m = 1$, $M = n$
- (d) $m = 1$, $M = n + 1$

### 3
answer: c
topics: linear-algebra/vector-spaces

Let $V, W$ be nonzero finite dimensional vector spaces over $\mathbb{C}$. Let $m$ be the dimension of the space of $\mathbb{C}$-linear transformations $V \to W$, viewed as a real vector space. Let $n$ be the dimension of the space of $\mathbb{R}$-linear transformations $V \to W$, viewed as a real vector space. Then

- (a) $n = m$
- (b) $2n = m$
- (c) $n = 2m$
- (d) $4n = m$

### 4
answer: b
topics: linear-algebra/vector-spaces

Consider the real vector space of infinite sequences of real numbers
$$S = \{(a_0, a_1, a_2, \dots) \mid a_k \in \mathbb{R},\ k = 0, 1, 2, \dots\}.$$
Let $W$ be the subspace of $S$ consisting of all sequences $(a_0, a_1, a_2, \dots)$ which satisfy the relation
$$a_{k+2} = 2a_{k+1} + a_k, \quad k = 0, 1, 2, \dots.$$
What is the dimension of $W$?

- (a) $1$
- (b) $2$
- (c) $3$
- (d) $\infty$

### 5
answer: c
topics: real-analysis/integration

Let $f : [0, \infty) \to \mathbb{R}$ be a continuous function. If
$$\lim_{n \to \infty} \int_0^1 f(x + n)\,dx = 2,$$
then which of the following statements about the limit
$$\lim_{n \to \infty} \int_0^1 f(nx)\,dx$$
is correct?

- (a) The limit exists and equals $0$
- (b) The limit exists and equals $\frac{1}{2}$
- (c) The limit exists and equals $2$
- (d) None of the remaining three options is correct

### 6
answer: d
topics: topology/point-set

Let $f : \mathbb{R} \to [0, \infty)$ be a function such that for any finite set $E \subset \mathbb{R}$ we have
$$\sum_{x \in E} f(x) \le 1.$$
Let
$$C_f = \{x \in \mathbb{R} \mid f(x) > 0\} \subset \mathbb{R}.$$
Then

- (a) $C_f$ is finite
- (b) $C_f$ is a bounded subset of $\mathbb{R}$
- (c) $C_f$ has at most one limit point
- (d) $C_f$ is a countable set

### 7
answer: c
topics: algebra/rings-fields

Let $p$ be a prime. Which of the following statements is true?

- (a) There exists a noncommutative ring with exactly $p$ elements
- (b) There exists a noncommutative ring with exactly $p^2$ elements
- (c) There exists a noncommutative ring with exactly $p^3$ elements
- (d) None of the remaining three statements is correct

### 8
answer: c
topics: real-analysis/sequences-series

Consider the sequence $\{a_n\}$ for $n \ge 1$ defined by
$$a_n = \lim_{N \to \infty} \sum_{k=n}^N \frac{1}{k^2}.$$
Which of the following statements about this sequence is true?

- (a) $\lim_{n \to \infty} na_n$ does not exist
- (b) $\lim_{n \to \infty} na_n$ exists and equals $2$
- (c) $\lim_{n \to \infty} na_n$ exists and equals $1$
- (d) $\lim_{n \to \infty} n^2a_n$ exists and equals $1$

### 9
answer: c
topics: ode/odes

Let $f : \mathbb{R} \to \mathbb{R}$ be a differentiable function that is a solution to the ordinary differential equation
$$f'(t) = \sin^2(f(t)) \ (\forall\, t \in \mathbb{R}), \quad f(0) = 1.$$
Which of the following statements is true?

- (a) $f$ is neither bounded nor periodic
- (b) $f$ is bounded and periodic
- (c) $f$ is bounded, but not periodic
- (d) None of the remaining three statements is correct

### 10
answer: a
topics: algebra/groups

Let $B$ denote the set of invertible upper triangular $2 \times 2$ matrices with entries in $\mathbb{C}$, viewed as a group under matrix multiplication. Which of the following subgroups of $B$ is the normalizer of itself in $B$?

- (a) $\left\{\begin{pmatrix} a & 0 \\ 0 & b \end{pmatrix} \;\middle|\; a, b \in \mathbb{C} \setminus \{0\}\right\}$
- (b) $\left\{\begin{pmatrix} a & 0 \\ 0 & a \end{pmatrix} \;\middle|\; a \in \mathbb{C} \setminus \{0\}\right\}$
- (c) $\left\{\begin{pmatrix} 1 & c \\ 0 & 1 \end{pmatrix} \;\middle|\; c \in \mathbb{C}\right\}$
- (d) $\left\{\begin{pmatrix} a & c \\ 0 & a \end{pmatrix} \;\middle|\; a \in \mathbb{C} \setminus \{0\},\ c \in \mathbb{C}\right\}$

### 11
answer: d
topics: algebra/groups

What is the least positive integer $n > 1$ such that $x^n$ and $x$ are conjugate, for every $x \in S_{11}$? Here, $S_{11}$ denotes the symmetric group on $11$ letters.

- (a) $10$
- (b) $11$
- (c) $12$
- (d) $13$

### 12
answer: a
topics: algebra/groups

Consider the following statements:
(A) Let $G$ be a group and let $H \subset G$ be a subgroup of index $2$. Then $[G, G] \subseteq H$.
(B) Let $G$ be a group and let $H \subset G$ be a subgroup that contains the commutator subgroup $[G, G]$ of $G$. Then $H$ is a normal subgroup of $G$.
Which of the following statements is correct?

- (a) (A) and (B) are both true
- (b) (A) and (B) are both false
- (c) (A) is true and (B) is false
- (d) (A) is false and (B) is true

### 13
answer: b
topics: linear-algebra/eigenvalues

For any symmetric real matrix $A$, let $\lambda(A)$ denote the largest eigenvalue of $A$. Let $S$ be the set of positive definite symmetric $3 \times 3$ real matrices. Which of the following assertions is correct?

- (a) There exist $A, B \in S$ such that $\lambda(A + B) < \max(\lambda(A), \lambda(B))$
- (b) For all $A, B \in S$, $\lambda(A + B) > \max(\lambda(A), \lambda(B))$
- (c) There exist $A, B \in S$ such that $\lambda(A + B) = \max(\lambda(A), \lambda(B))$
- (d) None of the remaining three assertions is correct

### 14
answer: a
topics: linear-algebra/linear-maps

Let $\theta \in (0, \pi/2)$. Let $T : \mathbb{R}^2 \to \mathbb{R}^2$ be the linear map which sends a vector $v$ to its reflection with respect to the line through $(0, 0)$ and $(\cos\theta, \sin\theta)$. Then the matrix of $T$ with respect to the standard basis of $\mathbb{R}^2$ is given by

- (a) $\begin{pmatrix} \cos 2\theta & \sin 2\theta \\ \sin 2\theta & -\cos 2\theta \end{pmatrix}$
- (b) $\begin{pmatrix} \cos 2\theta & \sin 2\theta \\ -\sin 2\theta & \cos 2\theta \end{pmatrix}$
- (c) $\begin{pmatrix} \cos\theta & \sin\theta \\ \sin\theta & -\cos\theta \end{pmatrix}$
- (d) $\begin{pmatrix} \cos\theta & \sin\theta \\ -\sin\theta & \cos\theta \end{pmatrix}$

### 15
answer: b
topics: topology/compactness

For a polynomial $f(x, y) \in \mathbb{R}[x, y]$, let $X_f = \{(a, b) \in \mathbb{R}^2 \mid f(a, b) = 1\} \subset \mathbb{R}^2$. Which of the following statements is correct?

- (a) If $f(x, y) = x^2 + 4xy + 3y^2$, then $X_f$ is compact
- (b) If $f(x, y) = x^2 - 3xy + 3y^2$, then $X_f$ is compact
- (c) If $f(x, y) = x^2 - 4xy - y^2$, then $X_f$ is compact
- (d) None of the remaining three statements is correct

### 16
answer: c
topics: algebra/rings-fields

What is the number of distinct subfields of $\mathbb{C}$ isomorphic to $\mathbb{Q}[\sqrt[3]{2}]$?

- (a) $1$
- (b) $2$
- (c) $3$
- (d) Infinite

### 17
answer: b
topics: linear-algebra/vector-spaces

Let $\mathbb{F}_3$ denote the finite field with $3$ elements. What is the number of one dimensional vector subspaces of the vector space $\mathbb{F}_3^5$ over $\mathbb{F}_3$?

- (a) $5$
- (b) $121$
- (c) $81$
- (d) None of the remaining three options

### 18
answer: d
topics: real-analysis/sequences-series, linear-algebra/matrices

For a positive integer $n$, let $a_n, b_n, c_n, d_n$ be the real numbers such that
$$\begin{pmatrix} 1 & 1 \\ 1 & 0 \end{pmatrix}^n = \begin{pmatrix} a_n & b_n \\ c_n & d_n \end{pmatrix}.$$
Which of the following numbers equals $\lim_{n \to \infty} a_n/b_n$?

- (a) $1$
- (b) $e$
- (c) $3/2$
- (d) None of the remaining three options

### 19
answer: c
topics: linear-algebra/vector-spaces, algebra/polynomials

Consider the complex vector space
$$V = \{f \in \mathbb{C}[x] \mid f \text{ has degree at most } 50, \text{ and } f(ix) = -f(x) \text{ for all } x \in \mathbb{C}\}.$$
Then the dimension of $V$ equals

- (a) $50$
- (b) $25$
- (c) $13$
- (d) $47$

### 20
answer: a
topics: topology/point-set

Let $S$ denote the set of sequences $a = (a_1, a_2, \dots)$ of real numbers such that $a_k$ equals $0$ or $1$ for each $k$. Then the function $f : S \to \mathbb{R}$ defined by
$$f((a_1, a_2, \dots)) = \frac{a_1}{10} + \frac{a_2}{10^2} + \cdots$$
is

- (a) injective but not surjective
- (b) surjective but not injective
- (c) bijective
- (d) neither injective nor surjective

## Part B

### 1
answer: T
topics: algebra/groups

If $G$ is a group of order $361$, then $G$ has a normal subgroup $H$ such that $H \cong G/H$.

### 2
answer: F
topics: topology/metric-spaces

There exists a metric space $X$ such that the number of open subsets of $X$ is exactly $2024$.

### 3
answer: F
topics: topology/metric-spaces

The function $d : \mathbb{R} \times \mathbb{R} \to \mathbb{R}$ given by $d(x, y) = |e^x - e^y|$ defines a metric on $\mathbb{R}$, and $(\mathbb{R}, d)$ is a complete metric space.

### 4
answer: F
topics: linear-algebra/canonical-forms

Let $n$ be a positive integer, and $A$ an $n \times n$ matrix over $\mathbb{R}$ such that $A^3 = \mathrm{Id}$. Then $A$ is diagonalizable in $M_n(\mathbb{R})$, i.e., there exists $P \in M_n(\mathbb{R})$ such that $P$ is invertible and $PAP^{-1}$ is a diagonal matrix.

### 5
answer: T
topics: linear-algebra/canonical-forms

If $A \in M_n(\mathbb{Q})$ is such that the characteristic polynomial of $A$ is irreducible over $\mathbb{Q}$, then $A$ is diagonalizable in $M_n(\mathbb{C})$, i.e., there exists $P \in M_n(\mathbb{C})$ such that $P$ is invertible and $PAP^{-1}$ is a diagonal matrix.

### 6
answer: T
topics: topology/connectedness

The complement of any countable union of lines in $\mathbb{R}^3$ is path connected.

### 7
answer: T
topics: topology/point-set

The subsets $\{(x, y) \in \mathbb{R}^2 \mid (y^2 - x)(y^2 - x - 1) = 0\}$ and $\{(x, y) \in \mathbb{R}^2 \mid y^2 - x^2 = 1\}$ of $\mathbb{R}^2$ (with the induced metric) are homeomorphic.

### 8
answer: F
topics: topology/compactness

$\mathbb{Q} \cap [0, 1]$ is a compact subset of $\mathbb{Q}$.

### 9
answer: T
topics: topology/metric-spaces

Suppose $f : X \to Y$ is a function between metric spaces, such that whenever a sequence $\{x_n\}$ converges to $x$ in $X$, the sequence $\{f(x_n)\}$ converges in $Y$ (but it is not given that the limit of $\{f(x_n)\}$ is $f(x)$). Then $f$ is continuous.

### 10
answer: T
topics: real-analysis/differentiation, topology/compactness

Let $f : \mathbb{R} \to \mathbb{R}$ be differentiable, and assume that $|f'(x)| \ge 1$ for all $x \in \mathbb{R}$. Then for each compact set $C \subset \mathbb{R}$, the set $f^{-1}(C)$ is compact.

### 11
answer: F
topics: real-analysis/integration

There exists a function $f : [0, 1] \to \mathbb{R}$, which is not Riemann integrable and satisfies
$$\sum_{i=1}^n |f(t_i) - f(t_{i-1})|^2 < 1,$$
for every choice of a positive integer $n$ and of $0 \le t_0 < t_1 < t_2 < \cdots < t_n \le 1$.

### 12
answer: F
topics: topology/point-set

Let $E \subset [0, 1]$ be the subset consisting of numbers that have a decimal expansion which does not contain the digit $8$. Then $E$ is dense in $[0, 1]$.

### 13
answer: T
topics: algebra/groups, topology/point-set

Let $G$ be a proper subgroup of $(\mathbb{R}, +)$ which is closed as a subset of $\mathbb{R}$. Then $G$ is generated by a single element.

### 14
answer: T
topics: real-analysis/continuity

There exists a unique function $f : \mathbb{R} \to \mathbb{R}$ such that $f$ is continuous at $x = 0$, and such that for all $x \in \mathbb{R}$
$$f(x) + f\left(\frac{x}{2}\right) = x.$$

### 15
answer: F
topics: linear-algebra/linear-maps

A map $f : V \to W$ between finite dimensional vector spaces over $\mathbb{Q}$ is a linear transformation if and only if $f(x) = f(x - a) + f(x - b) - f(x - a - b)$, for all $x, a, b \in V$.

### 16
answer: F
topics: algebra/rings-fields, algebra/groups

Let $R$ be the ring $\mathbb{C}[x]/(x^2)$ obtained as the quotient of the polynomial ring $\mathbb{C}[x]$ by its ideal generated by $x^2$. Let $R^\times$ be the multiplicative group of units of this ring. Then there is an injective group homomorphism from $(\mathbb{Z}/2\mathbb{Z}) \times (\mathbb{Z}/2\mathbb{Z})$ into $R^\times$.

### 17
answer: T
topics: linear-algebra/matrices

Let $A \in M_2(\mathbb{Z})$ be such that $|A_{ij}(n)| \le 50$ for all $1 \le n \le 10^{50}$ and all $1 \le i, j \le 2$, where $A_{ij}(n)$ denotes the $(i, j)$-th entry of the $2 \times 2$ matrix $A^n$. Then $|A_{ij}(n)| \le 50$ for all positive integers $n$.

### 18
answer: F
topics: probability/probability

Let $A, B$ be subsets of $\{0, \dots, 9\}$. It is given that, on choosing elements $a \in A$ and $b \in B$ at random, $a + b$ takes each of the values $0, \dots, 9$ with equal probability. Then one of $A$ or $B$ is singleton.

### 19
answer: T
topics: real-analysis/continuity

If $f : \mathbb{R} \to \mathbb{R}$ is uniformly continuous, then there exists $M > 0$ such that for all $x \in \mathbb{R} \setminus [-M, M]$, we have $f(x) < x^{100}$.

### 20
answer: T
topics: real-analysis/function-sequences

If a sequence $\{f_n\}$ of continuous functions from $[0, 1]$ to $\mathbb{R}$ converges uniformly on $(0, 1)$ to a continuous function $f : [0, 1] \to \mathbb{R}$, then $\{f_n\}$ converges uniformly on $[0, 1]$ to $f$.
