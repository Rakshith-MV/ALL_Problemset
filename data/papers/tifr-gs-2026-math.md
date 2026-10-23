---
id: tifr-gs-2026-math
exam: TIFR GS Mathematics
year: 2026
subject: Mathematics
title: TIFR GS 2026 Mathematics (Stage I)
duration_min: 180
answer_source: official
source_note: "Transcribed from GS2025_GS2026_questions_with_answers.pdf; wording and answers checked against GS2026_QP_Mathematics.pdf (official key)."
sections:
  A: {name: Part A (multiple choice), type: MCQ}
  B: {name: Part B (True/False), type: TF}
scoring_rules:
  verified: false
  note: Placeholder marks. Replace with the official TIFR GS 2026 instructions before trusting mock scores.
  by_section:
    A: {correct: 3, wrong: -1, blank: 0}
    B: {correct: 2, wrong: -1, blank: 0}
notation: |
  $\mathbb{N} = \{0, 1, \dots\}$; $\log$ is the natural logarithm; $B(x, r)$ is the open ball; $\#A$ is the cardinality of $A$; $A \setminus B = \{a \in A \mid a \notin B\}$; $M_n(\mathbb{R})$, $GL_n(\mathbb{R})$ as usual; for compact $X$, $C(X, \mathbb{R})$ carries the sup metric.
---
## Part A

### 1

answer: b
topics: real-analysis/sequences-series
difficulty: 1

For $\alpha > 0$ and all positive integers $n$ let $a_n = \log(1 + n^{-\alpha})$. Then

- (a) $\sum a_n$ is convergent for all $\alpha > 0$.
- (b) $\sum a_n$ is convergent for all $\alpha > 1$.
- (c) $\sum a_n$ is convergent for all $0 < \alpha \le 1$.
- (d) $\sum a_n$ is divergent for all $\alpha > 1$.

### 2

answer: d
topics: real-analysis/integration
difficulty: 2

What is the value of

$$
\lim_{n \to \infty} \prod_{k=1}^{n} \left(\frac{k}{k + n}\right)^{1/n}?
$$

- (a) $1/e$
- (b) $1/2$
- (c) $1/\log 4$
- (d) $1/4$

### 3

answer: c
topics: real-analysis/function-sequences
difficulty: 2

For $x \in [0, 1]$ let $f(x) = \sum_{n=1}^{\infty} \frac{x^n}{n^2}$. Then

- (a) $f$ is continuous but nowhere differentiable.
- (b) $f$ is differentiable on $(0, 1)$ and its derivative extends continuously to $[0, 1]$.
- (c) $f$ is differentiable on $(0, 1)$ but the derivative diverges as $x \to 1^-$.
- (d) $f$ can be extended to a real analytic function on $(0, 1 + \epsilon)$ for some $\epsilon > 0$.

### 4

answer: b
topics: real-analysis/function-sequences
difficulty: 2

For each positive integer $n$ and $x \in [0, 1]$ let $f_n(x) = \sin(n) \exp\left(-n^4 \left(x - \frac{1}{n}\right)^2\right)$. Which is true about $(f_n)$ on $[0, 1]$?

- (a) $(f_n)$ converges to $0$ uniformly on $[0, 1]$.
- (b) $(f_n)$ converges to $0$ pointwise, but not uniformly, on $[0, 1]$.
- (c) $(f_n)$ does not converge pointwise on $[0, 1]$.
- (d) $(f_n)$ converges uniformly to a nonzero function on $[0, 1]$.

### 5

answer: d
topics: real-analysis/continuity
difficulty: 1

Let $f : [0, \infty) \to \mathbb{R}$ be continuous. Consider the statements:
(i) If $\lim_{x \to \infty} f(x) = \infty$, then $f$ is not uniformly continuous.
(ii) If $f$ is bounded, then $f$ is uniformly continuous.

- (a) Both (i) and (ii) are true.
- (b) (i) is true, (ii) is false.
- (c) (i) is false, (ii) is true.
- (d) Both (i) and (ii) are false.

### 6

answer: a
topics: linear-algebra/linear-maps
difficulty: 1

Let $\mathcal{A} = \{A \in M_{10}(\mathbb{R}) \mid A^{10} = 0\}$. For $A \in M_{10}(\mathbb{R})$ define $T_A : M_{10}(\mathbb{R}) \to M_{10}(\mathbb{R})$ by $T_A(X) = AX$. Which is true?

- (a) For all $A \in \mathcal{A}$, $\det(T_A) = 0$ and $\operatorname{tr}(T_A) = 0$.
- (b) There exists $A \in \mathcal{A}$ with $\det(T_A) \ne 0$ whereas $\operatorname{tr}(T_A) = 0$.
- (c) There exists $A \in \mathcal{A}$ with $\det(T_A) = 0$ whereas $\operatorname{tr}(T_A) \ne 0$.
- (d) There exists $A \in \mathcal{A}$ with $\det(T_A) \ne 0$ and $\operatorname{tr}(T_A) \ne 0$.

### 7

answer: d
topics: topology/metric-spaces
difficulty: 1

Let $(X, d)$ be a complete metric space, $U$ a proper dense subset of $X$, and $f : U \to \mathbb{R}$. Consider the statements:
(i) If $f$ is continuous, then it can be extended to a continuous $g : X \to \mathbb{R}$.
(ii) If $f$ is uniformly continuous, then it can be uniquely extended to a continuous $g : X \to \mathbb{R}$.

- (a) Both (i) and (ii) are true.
- (b) Both (i) and (ii) are false.
- (c) (i) is true but (ii) is false.
- (d) (ii) is true but (i) is false.

### 8

answer: a
topics: topology/metric-spaces
difficulty: 2

Let $(X, d)$ be a metric space such that $d(x, y) \le \max\{d(x, z), d(y, z)\}$ for all $x, y, z \in X$. Consider the statements:
(i) For all $x, y, z \in X$, at least two of $d(x, y), d(y, z), d(x, z)$ are equal.
(ii) For each $r > 0$ and $x, y \in X$, the sets $B(x, r)$ and $B(y, r)$ are either equal or disjoint.

- (a) (i) and (ii) are true.
- (b) (i) and (ii) are false.
- (c) (i) is true and (ii) is false.
- (d) (ii) is true and (i) is false.

### 9

answer: a
topics: linear-algebra/canonical-forms
difficulty: 2

Let $T : \mathbb{R}^n \to \mathbb{R}^n$ be linear, $T \ne 0$, with $\mathbb{R}^n = \operatorname{range}(T) \oplus \operatorname{nullspace}(T)$. Consider the statements:
(i) $T$ is diagonalisable.
(ii) There does not exist an integer $k > 0$ with $T^k = 0$.
Which must be true?

- (a) (i) is false and (ii) is true.
- (b) (i) is true and (ii) is false.
- (c) (i) and (ii) are true.
- (d) (i) and (ii) are false.

### 10

answer: b
topics: real-analysis/differentiation
difficulty: 2

For a differentiable $g : \mathbb{R} \to \mathbb{R}$ let $A_g = \{x \in [0, 1] \mid g(x) = 0\}$, $B_g = \{x \in [0, 1] \mid g'(x) = 0\}$, and let $S = \{g : \mathbb{R} \to \mathbb{R} \text{ differentiable} \mid A_g \cap B_g = \emptyset\}$. Which is true?

- (a) For all $g \in S$, $B_g$ is finite.
- (b) For all $g \in S$, $A_g$ is finite.
- (c) There exists $g \in S$ such that both $A_g$ and $B_g$ are infinite.
- (d) None of the other statements is true.

### 11

answer: b
topics: ode/odes
difficulty: 2

Let $g : [1, \infty) \to \mathbb{R}$ satisfy $g(1) = 1$ and

$$
g'(x) = \frac{1}{x^2 + g^2(x)} \quad \text{for all } x \ge 1.
$$

Which is true?

- (a) $\lim_{x \to \infty} g(x)$ exists and belongs to $(2, \infty)$.
- (b) $\lim_{x \to \infty} g(x)$ exists and belongs to $(-\infty, 2]$.
- (c) None of the other statements is true.
- (d) $\lim_{x \to \infty} g(x) = \infty$.

### 12

answer: b
topics: linear-algebra/eigenvalues
difficulty: 1

Let $A, B$ be linear endomorphisms of a finite dimensional vector space over a field. Consider the statements:
(i) Every eigenvalue of $AB$ is an eigenvalue of $BA$.
(ii) Every eigenvector of $AB$ is an eigenvector of $BA$.

- (a) Both (i) and (ii) are true.
- (b) (i) is true, (ii) is false.
- (c) (i) is false, (ii) is true.
- (d) Both (i) and (ii) are false.

### 13

answer: a
topics: number-theory/elementary
difficulty: 2

For a real number $a$, let $\lfloor a \rfloor$ denote the greatest integer that is less than or equal to $a$, and let $\{a\} = a - \lfloor a \rfloor$. Let $n \ge 4$ be an integer. Then the expression

$$
\left\lfloor \frac{1}{\{n!\, e\}} \right\rfloor
$$

equals

- (a) $n$
- (b) $n - 1$
- (c) $\lfloor (n - 2)e \rfloor$
- (d) None of the other options.

### 14

answer: c
topics: topology/connectedness, linear-algebra/matrices
difficulty: 2

Consider

$$
X = \left\{A \in M_2(\mathbb{R}) \;\middle|\; AA^{\top} = \begin{pmatrix} 2 & -2 \\ -2 & 3 \end{pmatrix}\right\}.
$$

The number of connected components of $X$ equals

- (a) $0$
- (b) $1$
- (c) $2$
- (d) $4$

### 15

answer: b
topics: linear-algebra/linear-maps
difficulty: 1

Let $V$ be the real vector space of polynomials in $\mathbb{R}[x]$ of degree $\le 10$ and let $T : V \to V$ be given by $(Tp)(x) = p(2x + 1)$. What is the trace of $T$?

- (a) $11$
- (b) $2047$
- (c) $121$
- (d) None of the other options.

### 16

answer: b
topics: algebra/rings-fields
difficulty: 3

Let $1 \le p < q$ be integers, $f(x, y) = y^p - x^q$, and

$$
V = \frac{\mathbb{C}[x, y]}{\left(f, \frac{\partial f}{\partial x}, \frac{\partial f}{\partial y}\right)}.
$$

Then $\dim_{\mathbb{C}} V$ is

- (a) $pq$
- (b) $pq - p - q + 1$
- (c) $p + q$
- (d) Infinite.

### 17

answer: d
topics: real-analysis/differentiation
difficulty: 2

Let $\Gamma \subset \mathbb{R}^2$ be the graph of $y = \sin x$ and $\ell$ a line in $\mathbb{R}^2$ with $\#(\Gamma \cap \ell) = n \in \mathbb{N}$. Which is necessarily true?

- (a) $n$ is even.
- (b) $n$ is odd.
- (c) $n \le 10$.
- (d) None of the remaining three options.

### 18

answer: c
topics: real-analysis/differentiation
difficulty: 1

Suppose $f : (-1, 1) \to \mathbb{R}$ is infinitely differentiable and $|f(x) - 1 - x - x^2| \le |x|^3$ for all $x \in \left(-\frac{1}{3}, \frac{1}{3}\right)$. Then

- (a) $f(0) = f'(0) = f''(0) = 1$.
- (b) $f(0) = f'(0) = 1$ and $f'''(0) = 6$.
- (c) $f(0) = f'(0) = 1$ and $f''(0) = 2$.
- (d) None of the other statements is true.

### 19

answer: a
topics: algebra/groups
difficulty: 1

Consider the following two assertions about a group $G$.
(I) $G$ is abelian.
(II) The map $\varphi : G \to G$, $\varphi(g) = g^2$, is a group homomorphism.

- (a) (I) implies (II), and (II) implies (I).
- (b) (I) implies (II), but (II) does not imply (I).
- (c) (I) does not imply (II), but (II) implies (I).
- (d) (I) does not imply (II), and (II) does not imply (I).

### 20

answer: b
topics: real-analysis/function-sequences
difficulty: 2

Suppose $f_n : [0, 1] \to [0, 1]$ is continuous and increasing for each $n \ge 1$, and $(f_n(x))_{n \ge 1}$ is decreasing for all $x \in [0, 1]$. Let $f(x) = \lim_n f_n(x)$. Then

- (a) $f$ is continuous.
- (b) $f$ is right-continuous but not necessarily left-continuous.
- (c) $f$ is left-continuous but not necessarily right-continuous.
- (d) None of the other assertions is true.

## Part B

### 1

answer: T
topics: real-analysis/differentiation
difficulty: 1

If $f : \mathbb{R} \to \mathbb{R}$ is continuously differentiable and $S \subset \mathbb{R}$ is bounded, then there is $C_S > 0$ with $|f(x) - f(y)| \le C_S |x - y|$ for all $x, y \in S$.

### 2

answer: T
topics: topology/point-set
difficulty: 1

There exists a continuous surjection from $\mathbb{Q}$ to $\{0, 1, \dots, 2026\}$.

### 3

answer: F
topics: topology/compactness
difficulty: 2

The subset $X = \{f \in C([0, 1], \mathbb{R}) : |f(x) - f(y)| \le |x - y|^{1/2}\ \forall x, y \in [0, 1]\}$ of $C([0, 1], \mathbb{R})$ is compact.

### 4

answer: T
topics: topology/point-set
difficulty: 1

There is no continuous bijection $f : \mathbb{R} \to [0, 1]$.

### 5

answer: F
topics: linear-algebra/canonical-forms
difficulty: 1

Let $A, B$ be linear endomorphisms of a finite dimensional vector space over a field. If $A$ and $B$ are diagonalizable, then $AB$ is also diagonalizable.

### 6

answer: T
topics: linear-algebra/canonical-forms
difficulty: 2

If $A \in GL_5(\mathbb{C})$ and $A^2$ is diagonalizable, then $A$ is diagonalizable.

### 7

answer: F
topics: linear-algebra/vector-spaces
difficulty: 2

A function $f : \mathbb{R} \to \mathbb{R}$ is periodic if there is $c > 0$ with $f(x + c) = f(x)$ for all $x$. The set of all periodic functions is a linear subspace of the real vector space of all functions $\mathbb{R} \to \mathbb{R}$.

### 8

answer: T
topics: algebra/polynomials
difficulty: 2

If $p(x) \in \mathbb{C}[x]$ is a polynomial not equal to $x$, then $p(x) - x$ divides $p(p(x)) - x$.

### 9

answer: T
topics: linear-algebra/eigenvalues
difficulty: 1

Let $A$ be a square matrix with non-negative real entries such that the entries of each row sum to $1$. Then each eigenvalue of $A$ has absolute value $\le 1$.

### 10

answer: F
topics: topology/metric-spaces
difficulty: 2

Let $X$ be a metric space with exactly $4$ points. Then for some positive integer $n$ there exists a distance preserving map $f : X \to \mathbb{R}^n$ ($\mathbb{R}^n$ with its Euclidean metric).

### 11

answer: T
topics: real-analysis/function-sequences
difficulty: 3

Let $f : \mathbb{R} \to \mathbb{R}$ be continuous and $f_n(x) = f(x^n)$. If $(f_n)$ converges uniformly on $\mathbb{R}$, then $f$ must be constant.

### 12

answer: T
topics: topology/metric-spaces
difficulty: 1

Let $X, Y$ be finite metric spaces. Then $X$ and $Y$ are homeomorphic if and only if the real vector spaces $C(X, \mathbb{R})$ and $C(Y, \mathbb{R})$ are isomorphic.

### 13

answer: F
topics: algebra/groups
difficulty: 3

Suppose a finite group $G$ is the union of its Sylow subgroups. Then the order of $G$ is a power of some prime.

### 14

answer: F
topics: linear-algebra/matrices
difficulty: 2

For a $2 \times 2$ real matrix $A$, if the limit

$$
\sin(A) = \lim_{N \to \infty} \sum_{n=1}^{N} (-1)^{n-1} \frac{A^{2n-1}}{(2n-1)!}
$$

exists in $M_2(\mathbb{R})$, then all eigenvalues of $\sin(A)$ have absolute value $\le 1$.

### 15

answer: F
topics: algebra/groups
difficulty: 2

Let $A$ be a finite abelian group of order $2025$. Then for every subgroup $H \le A$, $A \cong H \times A/H$.

### 16

answer: F
topics: linear-algebra/linear-maps
difficulty: 2

Let $L : \mathbb{R}[t] \to \mathbb{R}[t]$, $L(f) = 3f + 2f'$. Then $L$ is injective, but not surjective.

### 17

answer: T
topics: algebra/groups
difficulty: 2

Let $\sigma_1, \dots, \sigma_{80} \in S_{236}$ with $\sigma_i^3 = \mathrm{id}$ for each $i$. Then there exist $1 \le i < j \le 80$ such that $\sigma_i$ is conjugate to $\sigma_j$.

### 18

answer: T
topics: algebra/groups, probability/probability
difficulty: 1

For $\sigma \in S_{10}$ let $\operatorname{Fix}(\sigma)$ be its set of fixed points. Then $\displaystyle\frac{1}{10!} \sum_{\sigma \in S_{10}} \#\operatorname{Fix}(\sigma) = 1$.

### 19

answer: F
topics: topology/connectedness
difficulty: 1

The set $X = \{(b, c) \in \mathbb{R}^2 \mid x^2 + bx + c \text{ has distinct roots in } \mathbb{C}\}$ is connected.

### 20

answer: T
topics: number-theory/elementary
difficulty: 2

The integer $1^{6n} + 2^{6n} + 3^{6n} + \cdots + 2025^{6n}$ is divisible by $7$ for all integers $n \ge 10$.
