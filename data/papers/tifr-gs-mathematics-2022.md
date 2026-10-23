---
id: tifr-gs-mathematics-2022
exam: TIFR GS Mathematics
year: 2022
subject: Mathematics
title: TIFR GS 2022 Mathematics
duration_min: 180
answer_source: official
default_status: published
source_note: "Transcribed from GS2022_QP_MTH.pdf, answers as highlighted in that PDF."
sections:
  A: {name: Part A (multiple choice), type: MCQ}
  B: {name: Part B (True/False), type: TF}
scoring_rules:
  verified: false
  note: Placeholder marks and duration - the PDF has no instructions page. Replace with the official GS2022 marking scheme.
  by_section:
    A: {correct: 3, wrong: -1, blank: 0}
    B: {correct: 2, wrong: -1, blank: 0}
notation: |
  $\mathbb{N}$ denotes the set of natural numbers $\{0, 1, \dots\}$, $\mathbb{Z}$ the integers, $\mathbb{Q}$ the rationals, $\mathbb{R}$ the reals and $\mathbb{C}$ the complex numbers, with the usual algebraic and metric structures. Subsets of $\mathbb{R}^n$ are metric spaces with the Euclidean distance. $M_n(\mathbb{R})$ and $M_n(\mathbb{C})$ are the spaces of $n \times n$ real and complex matrices; $M_n(\mathbb{R})$ has the topology of $\mathbb{R}^{n^2}$. $\mathrm{Id}$ is the identity matrix. For a metric space $X$, $C(X, \mathbb{R})$ and $C(X, \mathbb{C})$ are the rings of continuous real and complex valued functions under pointwise operations. A matrix or linear map $T$ is idempotent if $T^2 = T$ and nilpotent if $T^m = 0$ for some positive integer $m$. All rings are associative, with a multiplicative identity, and a subring contains that identity. $\mathbb{F}_q$ is the field with $q$ elements. For a ring $R$, $R[x_1, \dots, x_n]$ is the polynomial ring and $R^\times$ the group of units. All logarithms are natural logarithms. $A \setminus B = \{a \in A \mid a \notin B\}$. The group of isometries of $(X, d)$ is the group of bijections $f : X \to X$ with $d(x, y) = d(f(x), f(y))$, under composition. $f'$ and $f''$ are the first and second derivatives.
---

## Part A

### 1
answer: a
topics: topology/metric-spaces

Consider the following properties of a metric space $(X, d)$:
(I) $(X, d)$ is complete as a metric space.
(II) For any sequence $\{Z_n\}_{n \in \mathbb{N}}$ of closed nonempty subsets of $X$, such that $Z_1 \supseteq Z_2 \supseteq \cdots$ and
$$\lim_{n \to \infty}\left(\sup_{x, y \in Z_n} d(x, y)\right) = 0,$$
$\bigcap_{n=1}^\infty Z_n$ is a singleton set.
Which of the following sentences is true?

- (a) (I) implies (II) and (II) implies (I).
- (b) (I) implies (II) but (II) does not imply (I).
- (c) (I) does not imply (II) but (II) implies (I).
- (d) (I) does not imply (II) and (II) does not imply (I).

### 2
answer: c
topics: topology/connectedness

Consider the following assertions:
(I) $\{(x, y) \in \mathbb{R}^2 \mid xy = 1\}$ is connected.
(II) $\{(x, y) \in \mathbb{C}^2 \mid xy = 1\}$ is connected.
Which of the following sentences is true?

- (a) Both (I) and (II) are true.
- (b) (I) is true but (II) is false.
- (c) (I) is false but (II) is true.
- (d) Both (I) and (II) are false.

### 3
answer: b
topics: real-analysis/continuity

What is the number of solutions of:
$$x = \frac{x^2}{50} - \cos\frac{x}{2} + 2$$
in $[0, 10]$?

- (a) $0$
- (b) $1$
- (c) $2$
- (d) $\infty$

### 4
answer: a
topics: linear-algebra/eigenvalues

Let $A$ be an element of $M_4(\mathbb{R})$ with characteristic polynomial $t^4 - t$. What is the characteristic polynomial of $A^2$?

- (a) $t^4 - t$
- (b) $t^4 - 2t^3 + t^2$
- (c) $t^4 - t^2$
- (d) None of the other three options

### 5
answer: c
topics: linear-algebra/linear-maps

Let $n$ be a positive integer, and let $V = \{f \in \mathbb{R}[x] \mid \deg f \le n\}$ be the real vector space of real polynomials of degree at most $n$. Let $\operatorname{End}_{\mathbb{R}}(V)$ denote the real vector space of linear transformations from $V$ to itself. For $m \in \mathbb{Z}$, let $T_m \in \operatorname{End}_{\mathbb{R}}(V)$ be such that $(T_mf)(x) = f(x + m)$ for all $f \in V$. Then the dimension of the vector subspace of $\operatorname{End}_{\mathbb{R}}(V)$ given by
$$\operatorname{Span}(\{T_m \mid m \in \mathbb{Z}\})$$
is

- (a) $1$
- (b) $n$
- (c) $n + 1$
- (d) $n^2$

### 6
answer: c
topics: linear-algebra/linear-maps

Let $T$ be the linear transformation from the real vector space $\mathbb{R}[x]$ to itself, given by $T(f) = f'$, where $f'$ is the derivative of $f$. Consider the following statements about $T$:
(I) $T$ is nilpotent.
(II) The only eigenvalue of $T$ is $0$.
Which of the following sentences is true?

- (a) Both (I) and (II) are true.
- (b) (I) is true but (II) is false.
- (c) (I) is false but (II) is true.
- (d) Both (I) and (II) are false.

### 7
answer: b
topics: linear-algebra/eigenvalues

What is the cardinality of the set of $\theta \in [0, 2\pi)$ such that the linear map $\mathbb{R}^2 \to \mathbb{R}^2$ given by the matrix:
$$\begin{pmatrix} \cos\theta & -\sin\theta \\ \sin\theta & \cos\theta \end{pmatrix}$$
has an eigenvector in $\mathbb{R}^2$?

- (a) $1$
- (b) $2$
- (c) $4$
- (d) $\infty$

### 8
answer: c
topics: linear-algebra/matrices, number-theory/elementary

Let $p$ be a prime number, and let $A$ equal $\begin{pmatrix} 2 & -1 \\ 1 & 0 \end{pmatrix}$, viewed as a $2 \times 2$ matrix with integer entries. What is the smallest positive integer $n$ such that the matrix $A^n$ is congruent to the $2 \times 2$ identity matrix modulo $p$?

- (a) $p^2 - 1$
- (b) $p - 1$
- (c) $p$
- (d) $p + 1$

### 9
answer: b
topics: linear-algebra/vector-spaces

What is the largest value of $n$ for which there exists a set $\{A_1, \dots, A_n\}$ of (distinct) nonzero matrices in $M_2(\mathbb{C})$ such that $A_i^*A_j$ has trace zero for all $1 \le i < j \le n$?

- (a) $1$
- (b) Greater than $1$ but at most $4$
- (c) Greater than $4$ but finite
- (d) $\infty$

### 10
answer: b
topics: algebra/groups

Let $p$ be a prime number. What is the number of elements in the group $\mathbb{Q}/\mathbb{Z}$ that have order exactly $p$?

- (a) $0$
- (b) $p - 1$
- (c) $p$
- (d) $\infty$

### 11
answer: a
topics: algebra/polynomials

Consider the real polynomial
$$f(x) = x^{11} - x^7 + x^2 - 1.$$
Which of the following sentences is correct?

- (a) $f(x)$ has exactly one positive root.
- (b) $f(x)$ has exactly two positive roots.
- (c) $f(x)$ has at least three positive roots.
- (d) None of the other three options.

### 12
answer: b
topics: algebra/polynomials

Consider polynomials
$$f_1(x, y) = \sum_{i,j=0}^\infty a_{ij}x^iy^j \quad \text{and} \quad f_2(x, y) = \sum_{i,j=0}^\infty b_{ij}x^iy^j \in \mathbb{R}[x, y]$$
(where $a_{ij} = b_{ij} = 0$ for all but finitely many $(i, j) \in \mathbb{N}^2$), such that $f_1(p, q) = f_2(p, q)$ for all $(p, q) \in \mathbb{R}^2$ satisfying $p^2 = q^2$. Which of the following sentences is true for all such $f_1$ and $f_2$?

- (a) $a_{00} = b_{00}$, but we may not have $a_{ij} = b_{ij}$ for all $(i, j)$ with $i + j = 1$.
- (b) $a_{ij} = b_{ij}$ if $i + j \le 1$, but we may not have $a_{ij} = b_{ij}$ for all $(i, j)$ with $i + j = 2$.
- (c) $a_{ij} = b_{ij}$ if $i + j \le 2$, but we may not have $a_{ij} = b_{ij}$ for all $(i, j)$ with $i + j = 3$.
- (d) $a_{ij} = b_{ij}$ if $i + j \le 3$, but we may not have $f_1 = f_2$.

### 13
answer: a
topics: probability/counting, algebra/groups

What is the number of bijections $f : \{1, 2, \dots, 9\} \to \{1, 2, \dots, 9\}$ such that, for all distinct $i, j \in \{1, \dots, 9\}$, whenever the squares labelled $i$ and $j$ in the diagram below share an edge, the squares labelled $f(i)$ and $f(j)$ share an edge too?
$$\begin{array}{|c|c|c|} \hline 1 & 2 & 3 \\ \hline 4 & 5 & 6 \\ \hline 7 & 8 & 9 \\ \hline \end{array}$$

- (a) $8$
- (b) $9$
- (c) $4$
- (d) $24$

### 14
answer: c
topics: number-theory/elementary

Let $m$ be the number of positive integers $n$ such that $1 \le n \le 2022$ and such that $n$ has an odd number of (positive integer) divisors. Then $m$ is

- (a) $22$
- (b) $33$
- (c) $44$
- (d) $55$

### 15
answer: d
topics: real-analysis/integration

Let $S$ be the set of nonnegative continuous functions $f$ on $[0, 1]$ satisfying
$$\int_0^1 \sin^2(x)f(x)\,dx = \int_0^1 \sin(x)\cos(x)f(x)\,dx = \int_0^1 \cos^2(x)f(x)\,dx = 1.$$
Then $S$ is:

- (a) an uncountable set
- (b) a countably infinite set
- (c) a finite and nonempty set
- (d) the empty set

### 16
answer: c
topics: real-analysis/integration

Let $f(x) = 1 - \sin x$ for $x \in \mathbb{R}$. Define
$$a_n = \sqrt[n]{f\left(\frac{1}{n}\right) f\left(\frac{2}{n}\right) \cdots f\left(\frac{n}{n}\right)}.$$
Then

- (a) $\{a_n\}_n$ converges to $0$
- (b) $\{a_n\}_n$ diverges to $\infty$
- (c) $\{a_n\}_n$ converges and $\lim_{n \to \infty} a_n > 0$
- (d) none of the other three options is correct

### 17
answer: c
topics: real-analysis/differentiation

Which of the following is true for every function $u : \mathbb{R} \to \mathbb{R}$ which is continuously differentiable on $\mathbb{R}$ (i.e., $u$ is differentiable on $\mathbb{R}$ and its derivative $u'$ is continuous on $\mathbb{R}$), and satisfies
$$u(y) \ge u(x) + u'(x)(y - x)$$
for all $x, y \in \mathbb{R}$?

- (a) $u'$ is nonnegative.
- (b) $u$ attains a minimum at some $x \in \mathbb{R}$.
- (c) $u'$ is nondecreasing.
- (d) $u'$ is nonincreasing.

### 18
answer: d
topics: real-analysis/sequences-series

Let $\{x_n\}$ be a sequence of positive numbers such that $\lim_{n \to \infty} x_n = x$. Define
$$z_n = \frac{1}{n}\left[x_1\left(1 + \frac{x}{n}\right)^n + x_2\left(1 + \frac{x}{n - 1}\right)^{n-1} + \cdots + x_n(1 + x)\right].$$
Then

- (a) $\{z_n\}$ converges to $xe$
- (b) $\{z_n\}$ converges to $e^x$
- (c) $\{z_n\}$ does not have a limit
- (d) $\{z_n\}$ converges to $xe^x$

### 19
answer: b
topics: real-analysis/integration

The value of
$$\lim_{n \to \infty} \int_0^1 \frac{ne^x}{1 + n^2x^2}\,dx$$
is

- (a) $\pi e$
- (b) $\frac{\pi}{2}$
- (c) $\frac{\pi}{2}e$
- (d) $\pi$

### 20
answer: a
topics: real-analysis/continuity

What is the number of real solutions of the equation
$$e^{\sin x} = \pi?$$

- (a) $0$
- (b) $1$
- (c) Countably infinite
- (d) Uncountable

## Part B

### 1
answer: F
topics: topology/connectedness

$\mathbb{R}^2 \setminus \mathbb{Q}^2$ is connected but not path-connected.

### 2
answer: T
topics: algebra/rings-fields, topology/connectedness

If $X$ is a connected metric space, and $F$ is a subring of $C(X, \mathbb{R})$ that is a field, then every element of $C(X, \mathbb{R})$ that belongs to $F$ is a constant function.

### 3
answer: F
topics: topology/point-set, algebra/rings-fields

Let $K \subseteq [0, 1]$ be the Cantor set. Then there exists no injective ring homomorphism $C([0, 1], \mathbb{R}) \to C(K, \mathbb{R})$.

### 4
answer: T
topics: topology/metric-spaces

There exists a metric space $(X, d)$ such that the group of isometries of $X$ is isomorphic to $\mathbb{Z}$.

### 5
answer: T
topics: topology/connectedness

Let $A \subset \mathbb{R}^2$ be a nonempty subset such that any continuous function $f : A \to \mathbb{R}$ is constant. Then $A$ is a singleton set.

### 6
answer: T
topics: linear-algebra/matrices

For a nilpotent matrix $A \in M_n(\mathbb{R})$, let
$$\exp(A) := \sum_{n=0}^\infty \frac{A^n}{n!} = \mathrm{Id} + \frac{A}{1!} + \frac{A^2}{2!} + \cdots \in M_n(\mathbb{R}).$$
If $A$ is a nilpotent matrix such that $\exp(A) = \mathrm{Id}$, then $A$ is the zero matrix.

### 7
answer: F
topics: linear-algebra/matrices

There exists $A = \begin{pmatrix} a & b \\ c & d \end{pmatrix} \in M_2(\mathbb{R})$, with $A^2 = A \ne 0$, such that
$$|a| + |b| < 1 \quad \text{and} \quad |c| + |d| < 1.$$

### 8
answer: T
topics: linear-algebra/eigenvalues

If $A \in M_3(\mathbb{C})$ is such that $A^i$ has trace zero for all positive integers $i$, then $A$ is nilpotent.

### 9
answer: T
topics: algebra/groups, algebra/rings-fields

For any finite cyclic group $G$, there exists a prime power $q$ such that $G$ is a subgroup of $\mathbb{F}_q^\times$.

### 10
answer: F
topics: algebra/groups

There are only finitely many isomorphism classes of finite nonabelian groups, all of whose proper subgroups are abelian.

### 11
answer: F
topics: algebra/rings-fields

Every subring of a unique factorization domain is a unique factorization domain.

### 12
answer: T
topics: algebra/polynomials

Let $f_1, f_2, f_3, f_4 \in \mathbb{R}[x]$ be monic polynomials each of degree exactly two. Then there exist a real polynomial $p \in \mathbb{R}[x]$ and a subset $\{i, j\} \subset \{1, 2, 3, 4\}$ with $i \ne j$, such that $f_i \circ p = cf_j$ for some $c \in \mathbb{R}$.

### 13
answer: F
topics: algebra/groups

There exists a finite abelian group $G$ such that the group $\operatorname{Aut}(G)$ of automorphisms of $G$ is isomorphic to $\mathbb{Z}/7\mathbb{Z}$.

### 14
answer: T
topics: algebra/rings-fields

There exists an integral domain $R$ and a surjective homomorphism $R \to R$ of rings that is not injective.

### 15
answer: F
topics: real-analysis/integration

There exists $f \in C([0, 1], \mathbb{R})$ satisfying the following two conditions:
(i) $\int_0^1 f(x)\,dx = 1$; and
(ii) $\lim_{n \to \infty} \int_0^1 f(x)^n\,dx = 0$.

### 16
answer: T
topics: real-analysis/sequences-series

Let $a_n \ge 0$ for each positive integer $n$. If the series $\sum_{n=1}^\infty \sqrt{a_n}$ converges, then so does the series $\sum_{n=1}^\infty \frac{a_n}{n^{1/4}}$.

### 17
answer: F
topics: real-analysis/differentiation

There exists a differentiable function $f : \mathbb{R} \to \mathbb{R}$ such that
$$\lim_{x \to \infty} f(x) = 2 \quad \text{and} \quad \lim_{x \to \infty} f'(x) = 1.$$

### 18
answer: T
topics: real-analysis/differentiation, ode/odes

Let $f : [0, 1] \to [0, \infty)$ be continuous on $[0, 1]$ and twice differentiable in $(0, 1)$. If $f''(x) = 7f(x)$ for all $x \in (0, 1)$, then $f(x) \le \max\{f(0), f(1)\}$ for all $x \in [0, 1]$.

### 19
answer: T
topics: probability/probability

There are $N$ balls in a box, out of which $n$ are blue $(1 < n < N)$ and the rest are red. Balls are drawn from the box one by one at random, and discarded. Then the probability of picking all the blue balls in the first $n$ draws is the same as the probability of picking all the red balls in the first $(N - n)$ draws.

### 20
answer: F
topics: algebra/polynomials

The set $\{f(x) \in \mathbb{R}[x] \mid f(n) \in \mathbb{Z} \text{ for all } n \in \mathbb{Z}\}$ is uncountable.
