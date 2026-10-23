---
id: tifr-gs-2025-cam
exam: TIFR GS CAM
year: 2025
subject: Mathematics (PhD at CAM)
title: TIFR GS 2025 Mathematics, PhD at CAM
duration_min: 180
answer_source: official
default_status: published
default_note: Answer checked against the official final answer key. The solution sketch is unofficial.
source_note: "Transcribed from GS2025_GS2026_questions_with_answers.pdf; wording and answers checked against GS2025_QP_Mathematics_PhD_CAM.pdf (official final answer key)."
sections:
  A: {name: Questions, type: MCQ}
scoring_rules:
  verified: false
  note: Placeholder marks and duration. Replace with the official GS2025 CAM instructions.
  by_section:
    A: {correct: 3, wrong: -1, blank: 0}
notation: |
  $\mathbb{N} = \{0, 1, \dots\}$; $\overline{A}$ is the closure of $A$; for a real normed space $X$, $X^*$ is its dual and $\langle Tx, y \rangle := (Tx)(y)$ for $T : X \to X^*$; $C([0, 1])$ is the space of continuous real functions on $[0, 1]$; $L^p(S)$ is the usual Lebesgue space.
---
## Part A

### 1

answer: c
topics: real-analysis/integration, complex-analysis/holomorphic
difficulty: 2

For $0 < a < 1$ let $\lambda = \frac{1}{a} + ai$ and $z_n = \int_{\mathbb{R}} e^{inx} e^{-\lambda x^2}\, dx$. What is $\lim_{n \to \infty} z_n$?

- (a) $a$
- (b) $\infty$
- (c) $0$
- (d) $1$

> $z_n = \sqrt{\pi/\lambda}\, e^{-n^2/(4\lambda)}$ and $\operatorname{Re}(1/\lambda) = \frac{1/a}{1/a^2 + a^2} > 0$, so $|z_n| \to 0$.

### 2

answer: c
topics: real-analysis/multivariable
difficulty: 2

Let $D = \{(x, y) \in \mathbb{R}^2 : x^2 + y^2 < 1\}$ and, for $p \in \mathbb{R}$,

$$
C_p = \int_D \frac{\sin^2(x^2 + y^2)}{(x^2 + y^2)^p}\, dx\, dy.
$$

Choose the correct option.

- (a) $C_p < \infty$ for all $p > 0$.
- (b) $C_p < \infty$ for all $p > 1$.
- (c) $C_p < \infty$ for all $p < 3$.
- (d) $C_p < \infty$ for all $p < 4$.

> In polar coordinates $C_p = 2\pi \int_0^1 \sin^2(r^2)\, r^{1-2p}\, dr$ and $\sin^2(r^2) \sim r^4$, so $C_p < \infty$ iff $5 - 2p > -1$, i.e. $p < 3$.

### 3

answer: c
topics: linear-algebra/canonical-forms
difficulty: 1

Let $p(x) = x^3 - x^2 - x + 1$. Consider the statements:
(I) If $T : \mathbb{R}^3 \to \mathbb{R}^3$ is linear and $p(T) = 0$, then $T$ is invertible.
(II) If $T : \mathbb{R}^3 \to \mathbb{R}^3$ is linear and $p(T) = 0$, then $T$ is diagonalizable.

- (a) (I) and (II) are both true.
- (b) (I) and (II) are both false.
- (c) (I) is true and (II) is false.
- (d) (I) is false and (II) is true.

> $p = (x - 1)^2 (x + 1)$, so the eigenvalues lie in $\{\pm 1\}$ and $T$ is invertible; but $T$ may have a $2 \times 2$ Jordan block at $1$.

### 4

answer: c
topics: topology/point-set
difficulty: 1

What is the cardinality of $\{A \subseteq \mathbb{R} : \mathbb{R} \setminus \overline{A} = \overline{\mathbb{R} \setminus A}\}$?

- (a) $0$
- (b) $1$
- (c) $2$
- (d) infinite

> $\mathbb{R} \setminus \overline{A}$ is open and $\overline{\mathbb{R} \setminus A}$ is closed, so equality makes both a clopen subset of $\mathbb{R}$: $\emptyset$ or $\mathbb{R}$. If both are $\emptyset$, then $\mathbb{R} \setminus A = \emptyset$, so $A = \mathbb{R}$; if both are $\mathbb{R}$, then $\overline{A} = \emptyset$, so $A = \emptyset$. Both sets work, giving exactly $2$.

### 5

answer: b
topics: ode/odes
difficulty: 1

Let $y \in C^2([0, 1])$ be a non identically zero solution to $y''(t) + e^{t^2} \sin t\; y(t) = 0$, $t \in (0, 1)$. Choose the correct option.

- (a) $y$ can have infinitely many zeroes.
- (b) Either $y$ has no zeroes or finitely many zeroes.
- (c) The third derivative of $y$ does not exist at $1/2$.
- (d) The equation has a unique non identically zero solution.

> Zeros of a nonzero solution are simple, hence isolated, so there are finitely many in $[0, 1]$. The coefficient is smooth, so $y$ is smooth, and any scalar multiple is again a solution.

### 6

answer: d
topics: complex-analysis/holomorphic
difficulty: 2

Let $f$ be an entire function with $|f(z)| \ge |z|^2$ for all $z \in \mathbb{C}$ and $f(i) = -i$. Then

- (a) $f(0) \ne 0$
- (b) $f(1) = -3$
- (c) $f(2)$ cannot be uniquely determined from the given information.
- (d) $f(3) = 9i$

> $z^2 / f(z)$ has only a removable singularity at $0$ and is bounded by $1$, hence is a constant $c$; so $f(z) = z^2 / c$, and $f(i) = -i$ gives $f(z) = iz^2$.

### 7

answer: a
topics: complex-analysis/conformal
difficulty: 2

Let $H = \{x + iy : x \in \mathbb{R},\ y > 0\}$ and let $f : H \to H$ be a bijective holomorphic function with $\lim_{|z| \to \infty} |f(z)| = \infty$. Choose the correct option.

- (a) $f$ is a linear function.
- (b) $f$ is a rational function that is not a polynomial.
- (c) $f(\{it : t > 0\})$ is a subset of a circle of finite radius.
- (d) $f(\{it : t > 0\})$ is a subset of a horizontal line.

> $f(z) = \frac{az + b}{cz + d}$ with $ad - bc > 0$; $|f| \to \infty$ forces $c = 0$, so $f$ is affine and $f(it)$ lies on a vertical line.

### 8

answer: b
topics: ode/odes
difficulty: 2

Let $f : \mathbb{R} \to \mathbb{R}$, $f(y) = y \sin(1/y)$ for $y \ne 0$, $f(0) = 0$. The initial value problem $\frac{dy}{dt} = f(y)$, $y(0) = 0$, has

- (a) at least one strictly monotonic solution.
- (b) a unique solution, which is $y \equiv 0$.
- (c) infinitely many solutions.
- (d) at least one oscillatory solution (not identically zero, infinitely many zeroes).

> $f$ is locally Lipschitz away from $0$ and vanishes at $y = \frac{1}{n\pi}$, which accumulate at $0$. A solution cannot cross these equilibria in finite time, so none can leave $0$.

### 9

answer: c
topics: functional-analysis/operators
difficulty: 2

For any real Banach space $X$ and any linear operator $T : X \to X^*$, if $\langle Tx, y \rangle = \langle Ty, x \rangle$ for all $x, y \in X$, then

- (a) $T$ is invertible.
- (b) $T$ is surjective.
- (c) $T$ is bounded.
- (d) $T = 0$.

> Symmetry makes the graph closed (Hellinger–Toeplitz via the closed graph theorem); $T = 0$ rules out (a) and (b).

### 10

answer: c
topics: real-analysis/differentiation
difficulty: 1

Choose the correct option.

- (a) If $f : \mathbb{R} \to \mathbb{R}$ is a bijective differentiable map then its inverse is also a bijective differentiable map.
- (b) If $f : \mathbb{R} \to \mathbb{R}$ is a bijective differentiable map then for all $x \in \mathbb{R}$ there exist $\epsilon > 0$ and a differentiable $g : (x - \epsilon, x + \epsilon) \to \mathbb{R}$ with $f \circ g(t) = t$ for all $t \in (x - \epsilon, x + \epsilon)$.
- (c) If $f : \mathbb{R} \to \mathbb{R}$ is a bijective differentiable map then $f$ is either monotonically increasing or monotonically decreasing.
- (d) If $f : \mathbb{R} \to \mathbb{R}$ is a bijective differentiable map then $f'(x) > 0$ for all $x$ or $f'(x) < 0$ for all $x$.

> A continuous injection of $\mathbb{R}$ is strictly monotone. $f(x) = x^3$ breaks (a), (b) and (d).

### 11

answer: b
topics: real-analysis/integration
difficulty: 2

Let $f : \mathbb{R} \to \mathbb{R}$ be continuous with $f(x_0) = \frac{1}{r} \int_{x_0 - r}^{x_0 + r} f(y)\, dy$ for each $x_0$ and each $r > 0$. Choose the correct statement.

- (a) There exists a non constant function $f \in L^2(\mathbb{R})$ satisfying the above property.
- (b) There exists at most one function in $L^2(\mathbb{R})$ that satisfies the above property.
- (c) The space of functions $f \in L^2(\mathbb{R})$ satisfying the above property is one dimensional.
- (d) The space of functions $f \in L^2(\mathbb{R})$ satisfying the above property is infinite dimensional.

> Letting $r \to 0$ gives $f(x_0) = 2 f(x_0)$, so $f \equiv 0$ and the space is $\{0\}$. (Even with the mean-value normalisation $\frac{1}{2r}$, only affine $f$ qualify and none is in $L^2$ except $0$.)

### 12

answer: d
topics: linear-algebra/eigenvalues
difficulty: 2

Consider the $11 \times 11$ matrix:
$$A = \begin{pmatrix} -2 & 1 & -\frac{1}{2^2} & \frac{1}{3^2} & \cdots & -\frac{1}{10^2} \\[6pt] \frac{1}{11^2} & 2 & -\frac{1}{12^2} & \frac{1}{13^2} & \cdots & -\frac{1}{20^2} \\[6pt] \frac{1}{21^2} & -\frac{1}{22^2} & -2 & \frac{1}{23^2} & \cdots & -\frac{1}{30^2} \\[6pt] \vdots & \vdots & \vdots & \vdots & \ddots & \vdots \\[6pt] \frac{1}{101^2} & \cdots & \cdots & \cdots & -\frac{1}{110^2} & -2 \end{pmatrix}.$$
Consider the following statements.
(I) The eigenvalues of $A$ are all non-negative.
(II) $A$ is invertible.
Choose the correct option.

- (a) (I) and (II) are both true.
- (b) (I) and (II) are both false.
- (c) (I) is true and (II) is false.
- (d) (I) is false and (II) is true.

> Each diagonal entry is $\pm 2$, and every off-diagonal row sum of absolute values is $< \sum_{k \ge 1} k^{-2} = \pi^2/6 < 2$. By Gershgorin every eigenvalue lies in a disc of radius $< 2$ about $-2$ or $2$, so $0$ is not an eigenvalue and $A$ is invertible. The disc about $-2$ (rows with diagonal $-2$) contains eigenvalues with negative real part, so (I) fails.

### 13

answer: c
topics: topology/compactness
difficulty: 1

For $A, B \subseteq \mathbb{R}^n$ define $A + B = \{a + b : a \in A,\ b \in B\}$. Choose the correct option.

- (a) If $A$ is compact and $B$ is closed, then $A + B$ is compact.
- (b) If $A$ is closed and $B$ is closed, then $A + B$ is closed.
- (c) If $A$ is open and $B$ is compact, then $A + B$ is open.
- (d) If $A$ is open and $B$ is compact, then $A + B$ is compact.

> $A + B = \bigcup_{b \in B} (A + b)$ is a union of open sets. (a) fails for $B = \mathbb{R}^n$; (b) fails for $A = \mathbb{N}$, $B = \{-n + \frac{1}{n} : n \ge 2\}$ in $\mathbb{R}$.

### 14

answer: d
topics: real-analysis/integration
difficulty: 2

If $g : \mathbb{R} \to \mathbb{R}$ is a positive continuous function with $\int_0^\infty e^{\alpha x} g(x)\, dx < \infty$ for some $\alpha > 0$, then

- (a) $\int_0^\infty \frac{g(x)}{x^n}\, dx < \infty$ for all $n \in \mathbb{N}$.
- (b) $\lim_{x \to \infty} g(x)$ exists.
- (c) $\int_0^\infty \frac{1}{g^\beta(x)}\, dx < \infty$ for some $\beta > 0$.
- (d) there exist $C > 0$ and $\beta > 0$ such that $\int_t^\infty g(x)\, dx \le C e^{-\beta t}$ for all $t > 0$.

> (d): $\int_t^\infty g \le e^{-\alpha t} \int_0^\infty e^{\alpha x} g$. (a) fails at $0$ since $g(0) > 0$; (b) fails for thin spikes; (c) fails since $\int_n^{n+1} g \ge c \left(\int g^{-\beta}\right)^{-1/\beta}$ by Hölder would make $\int g = \infty$.

### 15

answer: a
topics: real-analysis/function-sequences
difficulty: 2

Let $f_n : \mathbb{R} \to \mathbb{R}$ be differentiable with $\int_0^1 f_n(x)\, dx = 0$ and $|f_n'(x)| \le x^{-1/2}$ for $x \in (0, 1]$. Consider the statements:
(I) $\{f_n\}$ is uniformly bounded on $[0, 1]$.
(II) $\{f_n\}$ has a subsequence converging uniformly on $[0, 1]$.

- (a) (I) and (II) are both true.
- (b) (I) and (II) are both false.
- (c) (I) is true and (II) is false.
- (d) (I) is false and (II) is true.

> $|f_n(x) - f_n(y)| \le 2\sqrt{|x - y|}$; mean zero forces a zero in $[0, 1]$, so $|f_n| \le 2$; then Arzelà–Ascoli.

### 16

answer: c
topics: linear-algebra/eigenvalues
difficulty: 2

Let $n \ge 2$ and let $A$ be a real symmetric positive definite $n \times n$ matrix with $\operatorname{trace}(A) = \det(A)$. Choose the statement that holds for every such $A$.

- (a) $\operatorname{trace}(A) < n^{\frac{n}{n-1}}$.
- (b) $\operatorname{trace}(A) \le n$.
- (c) $\det(A) \ge n^{\frac{n}{n-1}}$.
- (d) All eigenvalues of $A$ are $\le \frac{1}{2}$.

> With $t = \operatorname{tr} A = \det A$, AM–GM gives $t/n \ge t^{1/n}$, i.e. $t \ge n^{n/(n-1)}$, with equality when all eigenvalues equal $n^{1/(n-1)}$.

### 17

answer: b
topics: probability/probability
difficulty: 1

A box contains $2024$ balls, $200$ blue and the rest red. Balls are chosen one by one at random and discarded. Consider the statements:
(I) The probability of a red ball at the $k$-th pick is the same for all $k = 1, \dots, 2024$.
(II) The probability of a blue ball at the $200$-th pick equals the probability of a red ball at the $1824$-th pick.
(III) The probability of picking all the blue balls in the first $200$ draws equals the probability of picking all the red balls in the first $1824$ draws.

- (a) (I) and (II) are true, (III) is false.
- (b) (I) and (III) are true, (II) is false.
- (c) (II) and (III) are true, (I) is false.
- (d) (I), (II), and (III) are all true.

> (I) by symmetry ($1824/2024$). (II) compares $200/2024$ with $1824/2024$. (III) both equal $1/\binom{2024}{200}$.

### 18

answer: c
topics: functional-analysis/operators
difficulty: 2

Let $X$ be $C([0, 1])$ with $\langle f, g \rangle = \int_0^1 f(x) g(x)\, dx$, and $T : X \to X$, $(Tf)(x) = \int_x^1 f(t)\, dt$. Choose the correct statement.

- (a) $T$ is surjective.
- (b) There exists a bounded linear operator $U : X \to X$ such that $U \circ T$ is the identity.
- (c) $T(X)$ is dense in $X$.
- (d) $T(X)$ is a closed subset of $X$.

> $T(X) = \{g \in C^1 : g(1) = 0\}$, dense in the $L^2$ norm but $\ne X$, hence not closed and not onto. A bounded left inverse would need $\|f\| \le C \|Tf\|$, false for $f = \cos(nx)$.

### 19

answer: a
topics: functional-analysis/lp-spaces
difficulty: 2

Let $T : L^2(0, 1) \to L^2(0, 1)$, $(Tf)(x) = f(\sqrt{x})$, with operator norm $\|T\|$. Choose the correct option.

- (a) $\|T\| = \sqrt{2}$.
- (b) $\|T\| = 2$.
- (c) $\|T\| = \sqrt{1/2}$.
- (d) $\|T\| = \frac{1}{2}$.

> Substituting $u = \sqrt{x}$: $\|Tf\|^2 = \int_0^1 |f(u)|^2\, 2u\, du \le 2\|f\|^2$, sharp by concentrating $f$ near $u = 1$.

### 20

answer: b
topics: measure-theory/lebesgue, functional-analysis/lp-spaces
difficulty: 2

Let $f(x) = x^{-1/2}$ for $0 < x < 1$ and $f(x) = 0$ otherwise. Let $(r_n)$ enumerate the rationals and $h(x) = \sum_{n=1}^{\infty} 2^{-n} f(x - r_n)$. Choose the correct statement.

- (a) $h \in L^1(\mathbb{R})$ and $h \in L^2(\mathbb{R})$.
- (b) $h \in L^1(\mathbb{R})$ and $h \notin L^2(\mathbb{R})$.
- (c) $h \notin L^1(\mathbb{R})$ and $h \in L^2(\mathbb{R})$.
- (d) $h \notin L^1(\mathbb{R})$ and $h \notin L^2(\mathbb{R})$.

> $\|h\|_1 \le \sum 2^{-n} \cdot 2 = 2$. All terms are $\ge 0$, so $h \ge 2^{-n} f(\cdot - r_n)$, and $f \notin L^2$.
