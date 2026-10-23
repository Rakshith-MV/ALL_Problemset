---
id: tifr-gs-mathematics-2017
exam: TIFR GS Mathematics
year: 2017
subject: Mathematics
title: TIFR GS 2017 Mathematics (Part I)
duration_min: 90
answer_source: official
default_status: published
source_note: "Transcribed from GS2017_QP_MTH.pdf, answers as marked in that PDF. Part II (ten proof questions with no answer key) is not included."
sections:
  I: {name: Part I (True/False), type: TF}
scoring_rules:
  verified: true
  note: From the paper's instructions - Part I is +2 for a correct answer, -1 for a wrong answer, 0 for not answering; 90 minutes.
  by_section:
    I: {correct: 2, wrong: -1, blank: 0}
notation: |
  $\mathbb{N}$ denotes the set of natural numbers $\{0, 1, 2, 3, \dots\}$, $\mathbb{Z}$ the integers, $\mathbb{Q}$ the rationals, $\mathbb{R}$ the reals and $\mathbb{C}$ the complex numbers, with the usual algebraic and metric structures. $\mathbb{R}^n$ is Euclidean space; for $v = (v_1, \dots, v_n) \in \mathbb{R}^n$, $\|v\|^2 = v_1^2 + \cdots + v_n^2$. $M_n(\mathbb{R})$ is the real vector space of $n \times n$ real matrices with the Euclidean metric. All logarithms are natural logarithms.
---

## Part I

### 1
answer: T
topics: real-analysis/integration

Let $f : [0, 1] \to \mathbb{R}$ be a continuous function such that $f(x) \ge x^3$ for all $x \in [0, 1]$ with $\int_0^1 f(x)\,dx = \frac{1}{4}$. Then $f(x) = x^3$ for all $x \in \mathbb{R}$.

### 2
answer: T
topics: real-analysis/inequalities

Suppose $a, b, c$ are positive real numbers such that
$$(1 + a + b + c)\left(1 + \frac{1}{a} + \frac{1}{b} + \frac{1}{c}\right) = 16.$$
Then $a + b + c = 3$.

### 3
answer: F
topics: real-analysis/differentiation

There exists a function $f : \mathbb{R} \to \mathbb{R}$ satisfying $f(-1) = -1$, $f(1) = 1$ and $|f(x) - f(y)| \le |x - y|^{3/2}$ for all $x, y \in \mathbb{R}$.

### 4
answer: F
topics: real-analysis/sequences-series

Over the real line,
$$\lim_{x \to \infty} \log\left(1 + \sqrt{4 + x} - \sqrt{1 + x}\right) = \log(2).$$

### 5
answer: F
topics: real-analysis/differentiation

Suppose $f$ is a continuously differentiable function on $\mathbb{R}$ such that $f(x) \to 1$ and $f'(x) \to b$ as $x \to \infty$. Then $b = 1$.

### 6
answer: F
topics: real-analysis/differentiation

If $f : \mathbb{R} \to \mathbb{R}$ is differentiable and bijective, then $f^{-1}$ is also differentiable.

### 7
answer: F
topics: topology/connectedness, probability/counting

Let $H_1, H_2, H_3, H_4$ be four hyperplanes in $\mathbb{R}^3$. The maximum possible number of connected components of $\mathbb{R}^3 - (H_1 \cup H_2 \cup H_3 \cup H_4)$ is $14$.

### 8
answer: F
topics: linear-algebra/matrices

Let $n \ge 2$ be a natural number. Let $S$ be the set of all $n \times n$ real matrices whose entries are only $0$, $1$ or $2$. Then the average determinant of a matrix in $S$ is greater than or equal to $1$.

### 9
answer: F
topics: topology/metric-spaces

For any metric space $(X, d)$ with $X$ finite, there exists an isometric embedding $f : X \to \mathbb{R}^4$.

### 10
answer: F
topics: real-analysis/integration

There exists a non-negative continuous function $f : [0, 1] \to \mathbb{R}$ such that $\int_0^1 f^n\,dx \to 2$ as $n \to \infty$.

### 11
answer: F
topics: number-theory/elementary

There exists a subset $A$ of $\mathbb{N}$ with exactly five elements such that the sum of any three elements of $A$ is a prime number.

### 12
answer: F
topics: algebra/groups

There exists a finite abelian group $G$ containing exactly $60$ elements of order $2$.

### 13
answer: T
topics: complex-analysis/holomorphic

Let $\alpha, \beta$ be complex numbers with non-positive real parts. Then
$$|e^{\alpha} - e^{\beta}| \le |\alpha - \beta|.$$

### 14
answer: F
topics: linear-algebra/canonical-forms

Every $2 \times 2$ matrix over $\mathbb{C}$ is a square of some matrix.

### 15
answer: F
topics: topology/point-set

Under the projection map $\mathbb{R}^2 \to \mathbb{R}$ sending $(x, y)$ to $x$, the image of any closed set is closed.

### 16
answer: T
topics: probability/counting

The number of ways a $2 \times 8$ rectangle can be tiled with rectangular tiles of size $2 \times 1$ is $34$.

### 17
answer: T
topics: real-analysis/sequences-series

Over the real line,
$$\lim_{x \to \infty} \left(\frac{x + \log 9}{x - \log 9}\right)^x = 81.$$

### 18
answer: F
topics: real-analysis/continuity

Let $f : [0, \infty) \to \mathbb{R}$ be a continuous function with $\lim_{x \to \infty} f(x) = 0$. Then $f$ has a maximum value in $[0, \infty)$.

### 19
answer: F
topics: real-analysis/continuity, topology/point-set

Given a continuous function $f : \mathbb{Q} \to \mathbb{Q}$, there exists a continuous function $g : \mathbb{R} \to \mathbb{R}$ such that the restriction of $g$ to $\mathbb{Q}$ is $f$.

### 20
answer: F
topics: linear-algebra/matrices

For all positive integers $m$ and $n$, if $A$ is an $m \times n$ real matrix, and $B$ is an $n \times m$ real matrix such that $AB = I$, then $BA = I$.

### 21
answer: T
topics: topology/point-set

There is a continuous onto function $f : S^2 \to S^1$ from the unit sphere in $\mathbb{R}^3$ to the unit sphere in $\mathbb{R}^2$, where $S^n = \{v \in \mathbb{R}^{n+1} \mid \|v\| = 1\}$ denotes the unit sphere in $\mathbb{R}^{n+1}$.

### 22
answer: T
topics: real-analysis/continuity

Let $P$ be a monic, non-zero polynomial of even degree, and $K > 0$. Then the function $P(x) - Ke^x$ has a real zero.

### 23
answer: T
topics: algebra/rings-fields

A $p$-Sylow subgroup of the underlying additive group of a finite commutative ring $R$ is an ideal in $R$.

### 24
answer: F
topics: linear-algebra/eigenvalues

Suppose $A$ is an $n \times n$ real matrix, all of whose eigenvalues have absolute value less than $1$. Then for any $v \in \mathbb{R}^n$, $\|Av\| \le \|v\|$.

### 25
answer: T
topics: real-analysis/sequences-series

For any $x \in \mathbb{R}$, the sequence $\{a_n\}$, where $a_1 = x$ and $a_{n+1} = \cos(a_n)$ for all $n$, is convergent.

### 26
answer: F
topics: linear-algebra/matrices

Suppose $A_1, \dots, A_m$ are distinct $n \times n$ real matrices such that $A_iA_j = 0$ for all $i \ne j$. Then $m \le n$.

### 27
answer: F
topics: algebra/groups

In the symmetric group $S_n$ any two elements of the same order are conjugate.

### 28
answer: T
topics: real-analysis/differentiation

If a particle moving on the Euclidean line traverses distance $1$ in time $1$ starting and ending at rest, then at some time $t \in [0, 1]$, the absolute value of its acceleration should be at least $4$.

### 29
answer: F
topics: ode/odes

Let $y(t)$ be a real valued function defined on the real line such that $y' = y(1 - y)$, with $y(0) \in [0, 1]$. Then $\lim_{t \to \infty} y(t) = 1$.

### 30
answer: T
topics: linear-algebra/canonical-forms

The matrices
$$\begin{pmatrix} x & 0 \\ 0 & y \end{pmatrix} \quad \text{and} \quad \begin{pmatrix} x & 1 \\ 0 & y \end{pmatrix}, \quad x \ne y,$$
for any $x, y \in \mathbb{R}$ are conjugate in $M_2(\mathbb{R})$.
