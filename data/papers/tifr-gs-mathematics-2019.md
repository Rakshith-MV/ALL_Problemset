---
id: tifr-gs-mathematics-2019
exam: TIFR GS Mathematics
year: 2019
subject: Mathematics
title: TIFR GS 2019 Mathematics
duration_min: 180
answer_source: official
default_status: published
source_note: "Transcribed from GS2019_QP_MTH.pdf, answers as marked in that PDF."
sections:
  A: {name: Part A (multiple choice), type: MCQ}
  B: {name: Part B (True/False), type: TF}
scoring_rules:
  verified: false
  note: Placeholder marks and duration - the PDF has no instructions page. Replace with the official GS2019 marking scheme.
  by_section:
    A: {correct: 3, wrong: -1, blank: 0}
    B: {correct: 2, wrong: -1, blank: 0}
notation: |
  $\mathbb{N}$ denotes the set of natural numbers $\{0, 1, \dots\}$, $\mathbb{Z}$ the integers, $\mathbb{Q}$ the rationals, $\mathbb{R}$ the reals and $\mathbb{C}$ the complex numbers, with the usual algebraic and metric structures. Subsets of $\mathbb{R}^n$ are metric spaces with the Euclidean distance. $M_n(\mathbb{R})$ is the real vector space of $n \times n$ real matrices with the Euclidean metric, and $I$ is the identity matrix. All rings are associative, with a multiplicative identity. For a prime $p$, $\mathbb{F}_p$ is the field with $p$ elements. $A - B = \{x \in A \mid x \notin B\}$. For a ring $R$, $R[x]$ and $R[x, y]$ are polynomial rings in one and two variables.
---

## Part A

### 1
answer: a
topics: number-theory/elementary

The following sum of numbers (expressed in decimal notation)
$$1 + 11 + 111 + \cdots + \underbrace{11\ldots1}_{n}$$
is equal to

- (a) $(10^{n+1} - 10 - 9n)/81$
- (b) $(10^{n+1} - 10 + 9n)/81$
- (c) $(10^{n+1} - 10 - n)/81$
- (d) $(10^{n+1} - 10 + n)/81$

### 2
answer: a
topics: real-analysis/sequences-series

For $n \ge 1$, the sequence $\{x_n\}_{n=1}^\infty$, where
$$x_n = 1 + \frac{1}{\sqrt{2}} + \cdots + \frac{1}{\sqrt{n}} - 2\sqrt{n},$$
is

- (a) decreasing
- (b) increasing
- (c) constant
- (d) oscillating

### 3
answer: c
topics: real-analysis/differentiation

Define a function:
$$f(x) = \begin{cases} x + x^2\cos\left(\frac{\pi}{x}\right), & x \ne 0 \\ 0, & x = 0. \end{cases}$$
Consider the following statements:
(i) $f'(0)$ exists and is equal to $1$
(ii) $f$ is not increasing in any neighborhood of $0$
(iii) $f'(0)$ does not exist
(iv) $f$ is increasing on $\mathbb{R}$.
How many of the above statements is/are true?

- (a) $0$
- (b) $1$
- (c) $2$
- (d) $3$

### 4
answer: a
topics: real-analysis/differentiation

Consider differentiable functions $f : \mathbb{R} \to \mathbb{R}$ with the property that for all $a, b \in \mathbb{R}$ we have:
$$f(b) - f(a) = (b - a)f'\left(\frac{a + b}{2}\right).$$
Then which one of the following sentences is true?

- (a) Every such $f$ is a polynomial of degree less than or equal to $2$
- (b) There exists such a function $f$ which is a polynomial of degree bigger than $2$
- (c) There exists such a function $f$ which is not a polynomial
- (d) Every such $f$ satisfies the condition $f\left(\frac{a+b}{2}\right) \le \frac{f(a) + f(b)}{2}$ for all $a, b \in \mathbb{R}$

### 5
answer: b
topics: linear-algebra/linear-maps

Let $V$ be an $n$-dimensional vector space and let $T : V \to V$ be a linear transformation such that
$$\operatorname{Rank} T \le \operatorname{Rank} T^3.$$
Then which one of the following statements is necessarily true?

- (a) $\operatorname{Null\,space}(T) = \operatorname{Range}(T)$
- (b) $\operatorname{Null\,space}(T) \cap \operatorname{Range}(T) = \{0\}$
- (c) There exists a nonzero subspace $W$ of $V$ such that $\operatorname{Null\,space}(T) \cap \operatorname{Range}(T) = W$
- (d) $\operatorname{Null\,space}(T) \subseteq \operatorname{Range}(T)$

### 6
answer: c
topics: real-analysis/integration

The limit
$$\lim_{n \to \infty} n^2 \int_0^1 \frac{1}{(1 + x^2)^n}\,dx$$
is equal to

- (a) $1$
- (b) $0$
- (c) $+\infty$
- (d) $1/2$

### 7
answer: c
topics: linear-algebra/matrices

Let $A$ be an $n \times n$ matrix with rank $k$. Consider the following statements:
(i) If $A$ has real entries, then $AA^t$ necessarily has rank $k$
(ii) If $A$ has complex entries, then $AA^t$ necessarily has rank $k$.
Then

- (a) (i) and (ii) are true
- (b) (i) and (ii) are false
- (c) (i) is true and (ii) is false
- (d) (i) is false and (ii) is true

### 8
answer: b
topics: real-analysis/function-sequences

Consider the following two statements:
(E) Continuous functions on $[1, 2]$ can be approximated uniformly by a sequence of even polynomials (i.e., polynomials $p(x) \in \mathbb{R}[x]$ such that $p(-x) = p(x)$).
(O) Continuous functions on $[1, 2]$ can be approximated uniformly by a sequence of odd polynomials (i.e., polynomials $p(x) \in \mathbb{R}[x]$ such that $p(-x) = -p(x)$).
Choose the correct option below.

- (a) (E) and (O) are both false
- (b) (E) and (O) are both true
- (c) (E) is true but (O) is false
- (d) (E) is false but (O) is true

### 9
answer: a
topics: real-analysis/continuity

Let $f : (0, \infty) \to \mathbb{R}$ be defined by $f(x) = \frac{\sin(x^3)}{x}$. Then $f$ is

- (a) bounded and uniformly continuous
- (b) bounded but not uniformly continuous
- (c) not bounded but uniformly continuous
- (d) not bounded and not uniformly continuous

### 10
answer: c
topics: linear-algebra/matrices

Let
$$S = \{x \in \mathbb{R} \mid x = \operatorname{Trace}(A) \text{ for some } A \in M_4(\mathbb{R}) \text{ such that } A^2 = A\}.$$
Then which of the following describes $S$?

- (a) $S = \{0, 2, 4\}$
- (b) $S = \{0, 1/2, 1, 3/2, 2, 5/2, 3, 7/2, 4\}$
- (c) $S = \{0, 1, 2, 3, 4\}$
- (d) $S = [0, 4]$

### 11
answer: b
topics: real-analysis/integration

Let $f$ be a continuous function on $[0, 1]$. Then the limit $\lim_{n \to \infty} \int_0^1 nx^n f(x)\,dx$ is equal to

- (a) $f(0)$
- (b) $f(1)$
- (c) $\sup_{x \in [0, 1]} f(x)$
- (d) The limit need not exist

### 12
answer: d
topics: real-analysis/function-sequences

Let $\{f_n\}_{n=1}^\infty$ be a sequence of functions from $\mathbb{R}$ to $\mathbb{R}$, defined by
$$f_n(x) = \frac{1}{n}\exp(-n^2x^2).$$
Then which one of the following statements is true?

- (a) Both the sequences $\{f_n\}$ and $\{f_n'\}$ converge uniformly on $\mathbb{R}$
- (b) Neither $\{f_n\}$ nor $\{f_n'\}$ converges uniformly on $\mathbb{R}$
- (c) $\{f_n\}$ converges pointwise but not uniformly on any interval containing the origin
- (d) $\{f_n'\}$ converges pointwise but not uniformly on any interval containing the origin

### 13
answer: a
topics: real-analysis/sequences-series

Let the sequence $\{x_n\}_{n=1}^\infty$ be defined by $x_1 = \sqrt{2}$ and $x_{n+1} = (\sqrt{2})^{x_n}$ for $n \ge 1$. Then which one of the following statements is true?

- (a) The sequence $\{x_n\}$ is monotonically increasing and $\lim_{n \to \infty} x_n = 2$
- (b) The sequence $\{x_n\}$ is neither monotonically increasing nor monotonically decreasing
- (c) $\lim_{n \to \infty} x_n$ does not exist
- (d) $\lim_{n \to \infty} x_n = \infty$

### 14
answer: c
topics: real-analysis/differentiation

Consider functions $f : \mathbb{R} \to \mathbb{R}$ with the property that $|f(x) - f(y)| \le 4321|x - y|$ for all real numbers $x, y$. Then which one of the following statements is true?

- (a) $f$ is always differentiable
- (b) There exists at least one such $f$ that is continuous and such that $\lim_{x \to \pm\infty} \frac{f(x)}{|x|} = \infty$
- (c) There exists at least one such $f$ that is continuous, but is non-differentiable at exactly $2018$ points, and satisfies $\lim_{x \to \pm\infty} \frac{f(x)}{|x|} = 2018$
- (d) It is not possible to find a sequence $\{x_n\}$ of real numbers such that $\lim_{n \to \infty} x_n = \infty$ and further satisfying $\lim_{n \to \infty} \left|\frac{f(x_n)}{x_n}\right| \le 10000$

### 15
answer: c
topics: real-analysis/function-sequences

Let $\{f_n\}_{n=1}^\infty$ be a sequence of functions from $\mathbb{R}$ to $\mathbb{R}$, defined by
$$f_n(x) = \frac{\sqrt{1 + (nx)^2}}{n}.$$
Then which one of the following statements is true?

- (a) $\{f_n\}$ and $\{f_n'\}$ converge uniformly on $\mathbb{R}$
- (b) $\{f_n'\}$ converges uniformly on $\mathbb{R}$ but $\{f_n\}$ does not
- (c) $\{f_n\}$ converges uniformly on $\mathbb{R}$ but $\{f_n'\}$ does not
- (d) $\{f_n\}$ converges uniformly to a differentiable function on $\mathbb{R}$

### 16
answer: a
topics: algebra/rings-fields

The number of ring homomorphisms from $\mathbb{Z}[x, y]$ to $\mathbb{F}_2[x]/(x^3 + x^2 + x + 1)$ equals

- (a) $2^6$
- (b) $2^{18}$
- (c) $1$
- (d) $2^9$

### 17
answer: c
topics: topology/connectedness, topology/compactness

Let $X \subset \mathbb{R}^2$ be the subset
$$X = \{(x, y) \mid x = 0,\ |y| \le 1\} \cup \left\{(x, y) \;\middle|\; 0 < x \le 1,\ y = \sin\frac{1}{x}\right\}.$$
Consider the following statements:
(i) $X$ is compact
(ii) $X$ is connected
(iii) $X$ is path connected.
How many of the statements (i)-(iii) is/are true?

- (a) $0$
- (b) $1$
- (c) $2$
- (d) $3$

### 18
answer: c
topics: probability/counting, algebra/groups

Consider the different ways to colour the faces of a cube with six given colours, such that each face is given exactly one colour and all the six colours are used. Define two such colouring schemes to be equivalent if the resulting configurations can be obtained from one another by a rotation of the cube. Then the number of inequivalent colouring schemes is

- (a) $15$
- (b) $24$
- (c) $30$
- (d) $48$

### 19
answer: b
topics: linear-algebra/linear-maps, ode/odes

Let $C^\infty(0, 1)$ stand for the set of all real-valued functions on $(0, 1)$ that have derivatives of all orders. Then the map $C^\infty(0, 1) \to C^\infty(0, 1)$ given by
$$f \mapsto f + \frac{df}{dx}$$
is

- (a) injective but not surjective
- (b) surjective but not injective
- (c) neither injective nor surjective
- (d) both injective and surjective

### 20
answer: b
topics: probability/probability

A stick of length $1$ is broken into two pieces by cutting at a randomly chosen point. What is the expected length of the smaller piece?

- (a) $1/8$
- (b) $1/4$
- (c) $1/e$
- (d) $1/\pi$

## Part B

### 1
answer: F
topics: real-analysis/continuity

There exists a continuous function $f : \mathbb{R} \to \mathbb{R}$ such that $f(\mathbb{Q}) \subseteq \mathbb{R} - \mathbb{Q}$ and $f(\mathbb{R} - \mathbb{Q}) \subseteq \mathbb{Q}$.

### 2
answer: T
topics: linear-algebra/matrices

If $A \in M_{10}(\mathbb{R})$ satisfies $A^2 + A + I = 0$, then $A$ is invertible.

### 3
answer: F
topics: topology/compactness

Let $X \subseteq \mathbb{Q}^2$. Suppose each continuous function $f : X \to \mathbb{R}^2$ is bounded. Then $X$ is necessarily finite.

### 4
answer: F
topics: linear-algebra/eigenvalues

If $A$ is a $2 \times 2$ complex matrix that is invertible and diagonalizable, and such that $A$ and $A^2$ have the same characteristic polynomial, then $A$ is the $2 \times 2$ identity matrix.

### 5
answer: F
topics: linear-algebra/matrices

Suppose $A, B, C$ are $3 \times 3$ real matrices with $\operatorname{Rank} A = 2$, $\operatorname{Rank} B = 1$, $\operatorname{Rank} C = 2$. Then $\operatorname{Rank}(ABC) = 1$.

### 6
answer: F
topics: linear-algebra/matrices

For any $n \ge 2$, there exists an $n \times n$ real matrix $A$ such that the set $\{A^p \mid p \ge 1\}$ spans the $\mathbb{R}$-vector space $M_n(\mathbb{R})$.

### 7
answer: T
topics: linear-algebra/canonical-forms

The matrices
$$\begin{pmatrix} 0 & i & 0 \\ 0 & 0 & 1 \\ 0 & 0 & 0 \end{pmatrix} \quad \text{and} \quad \begin{pmatrix} 0 & 0 & 0 \\ -i & 0 & 0 \\ 0 & 1 & 0 \end{pmatrix}$$
are similar.

### 8
answer: F
topics: topology/compactness, linear-algebra/matrices

Consider the set $A \subset M_3(\mathbb{R})$ of $3 \times 3$ real matrices with characteristic polynomial $x^3 - 3x^2 + 2x - 1$. Then $A$ is a compact subset of $M_3(\mathbb{R}) \cong \mathbb{R}^9$.

### 9
answer: F
topics: algebra/rings-fields

There exists an injective ring homomorphism from the product ring $\mathbb{R} \times \mathbb{R}$ into $C(\mathbb{R})$, where $C(\mathbb{R})$ denotes the ring of all continuous functions $\mathbb{R} \to \mathbb{R}$ under pointwise addition and multiplication.

### 10
answer: T
topics: linear-algebra/vector-spaces

$\mathbb{R}$ and $\mathbb{R} \oplus \mathbb{R}$ are isomorphic as vector spaces over $\mathbb{Q}$.

### 11
answer: T
topics: topology/point-set

If $0$ is a limit point of a set $A \subseteq (0, \infty)$, then the set of all $x \in (0, \infty)$ that can be expressed as a sum of (not necessarily distinct) elements of $A$ is dense in $(0, \infty)$.

### 12
answer: F
topics: algebra/rings-fields

The only idempotents in the ring $\mathbb{Z}_{51}$ (i.e., $\mathbb{Z}/51\mathbb{Z}$) are $0$ and $1$. (An idempotent is an element $x$ such that $x^2 = x$.)

### 13
answer: T
topics: algebra/rings-fields

Let $A$ be a commutative ring with $1$, and let $a, b, c \in A$. Suppose there exist $x, y, z \in A$ such that $ax + by + cz = 1$. Then there exist $x', y', z' \in A$ such that $a^{50}x' + b^{20}y' + c^{15}z' = 1$.

### 14
answer: F
topics: algebra/rings-fields, algebra/polynomials

The ring $\mathbb{R}[x]/(x^5 + x - 3)$ is an integral domain.

### 15
answer: F
topics: algebra/groups

Given any group $G$ of order $12$, and any $n$ that divides $12$, there exists a subgroup $H$ of $G$ of order $n$.

### 16
answer: T
topics: algebra/groups

Let $H, N$ be subgroups of a finite group $G$, with $N$ a normal subgroup of $G$. If the orders of $G/N$ and $H$ are relatively prime, then $H$ is necessarily contained in $N$.

### 17
answer: F
topics: algebra/groups

If every proper subgroup of an infinite group $G$ is cyclic, then $G$ is cyclic.

### 18
answer: T
topics: ode/odes

Each solution of the differential equation
$$y'' + e^x y = 0$$
remains bounded as $x \to \infty$.

### 19
answer: F
topics: real-analysis/continuity, real-analysis/sequences-series

There exists a uniformly continuous function $f : (0, \infty) \to (0, \infty)$ such that
$$\sum_{n=1}^\infty \frac{1}{f(n)}$$
converges.

### 20
answer: F
topics: real-analysis/multivariable

Let $v : \mathbb{R} \to \mathbb{R}^2$ be $C^\infty$ (i.e., has derivatives of all orders). Then there exists $t_0 \in (0, 1)$ such that $v(1) - v(0)$ is a scalar multiple of $\left.\frac{dv}{dt}\right|_{t = t_0}$.
