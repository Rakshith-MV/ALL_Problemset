---
id: tifr-gs-2026-cam
exam: TIFR GS CAM
year: 2026
subject: Mathematics (PhD at CAM)
title: TIFR GS 2026 Mathematics, PhD at CAM
duration_min: 180
answer_source: official
default_status: published
default_note: Answer checked against the answers marked in GS2026_QP_Mathematics_PhD_CAM.pdf. The solution sketch is unofficial.
source_note: "Transcribed from GS2025_GS2026_questions_with_answers.pdf; wording and answers checked against GS2026_QP_Mathematics_PhD_CAM.pdf."
sections:
  A: {name: Part A, type: MCQ}
  B: {name: Part B, type: MCQ}
scoring_rules:
  verified: false
  note: Placeholder marks and duration. Replace with the official GS2026 CAM instructions.
  by_section:
    A: {correct: 3, wrong: -1, blank: 0}
    B: {correct: 3, wrong: -1, blank: 0}
notation: |
  All sets are nonempty; $\mathbb{N} = \{1, 2, \dots\}$; $\mathbb{D} = \{z \in \mathbb{C} : |z| < 1\}$; $\overline{A}$ is the closure of $A$; $C^1([0, 1])$ is the set of functions differentiable on $[0, 1]$ (one-sided at the endpoints) with $f' \in C([0, 1])$; $L^p(S)$ is the standard Lebesgue space with norm $\|\cdot\|_p$; for a subset $S$ of a Hilbert space $H$, $S^\perp = \{h \in H : \langle h, s \rangle = 0\ \forall s \in S\}$.
---

## Part A

### 1
answer: c
topics: topology/connectedness
difficulty: 1

Consider the subsets of $\mathbb{R}^2$: $X = \{(t, \sin(1/t)) : t \in (0, 1)\}$, $Y = \{(t, \cos(1/t)) : t \in (0, 1)\}$, $Z = \{(t, \exp(1/t)) : t \in (0, 1)\}$. Choose the correct option.

- (a) Only one of the sets $X, Y, Z$ is connected.
- (b) Exactly two of the sets $X, Y, Z$ are connected.
- (c) All of the three sets $X, Y, Z$ are connected.
- (d) None of the sets $X, Y, Z$ are connected.

> Each is the graph of a continuous function on an interval, i.e. a continuous image of a connected set.

### 2
answer: d
topics: topology/metric-spaces, topology/compactness
difficulty: 1

**Theorem.** Let $(X, d)$ be a metric space and $E, F \subseteq X$ disjoint, with $E$ unbounded. If $\underline{\qquad\qquad}$, then there exists $\delta > 0$ with $d(e, f) \ge \delta$ for all $e \in E$, $f \in F$. Which statement, put in the blank, makes the theorem true?

- (a) $E$ is open and $F$ is open.
- (b) $E$ is open and $F$ is compact.
- (c) $E$ is closed and $F$ is closed.
- (d) $E$ is closed and $F$ is compact.

> Disjoint closed and compact sets are at positive distance. Counterexamples for the others: $E = (0, \infty)$, $F = \{0\}$ for (a) and (b); the two branches of a hyperbola for (c).

### 3
answer: b
topics: real-analysis/function-sequences
difficulty: 2

Let $X = (0, 1)$ and $f_n, f : X \to \mathbb{R}$ continuous. Consider the statements:
(i) $f_n \to f$ uniformly on $X$.
(ii) For every convergent sequence $(x_n)$ in $X$ (with $\lim x_n \in X$), $\lim f_n(x_n) = f(\lim x_n)$.

- (a) (i) $\Rightarrow$ (ii) and (ii) $\Rightarrow$ (i).
- (b) (i) $\Rightarrow$ (ii) but (ii) $\not\Rightarrow$ (i).
- (c) (i) $\not\Rightarrow$ (ii) but (ii) $\Rightarrow$ (i).
- (d) (i) $\not\Rightarrow$ (ii) and (ii) $\not\Rightarrow$ (i).

> (i) $\Rightarrow$ (ii): $|f_n(x_n) - f(x)| \le \|f_n - f\|_\infty + |f(x_n) - f(x)|$. Conversely $f_n(x) = x^n$ on $(0, 1)$ satisfies (ii) with $f = 0$ but does not converge uniformly.

### 4
answer: b
topics: measure-theory/lebesgue
difficulty: 1

For two dimensional Lebesgue measure and $X = \{(t^2, t^3) : t \in \mathbb{R}\}$, consider the statements:
(i) If $Y \subseteq X$ then $Y$ is measurable.
(ii) $\mathbb{R}^2 \setminus X$ is measurable.
(iii) $X$ has infinite measure.

- (a) (i), (ii), (iii) are true.
- (b) (i) and (ii) are true, but (iii) is false.
- (c) (ii) and (iii) are true, but (i) is false.
- (d) (i), (ii), (iii) are false.

> $X$ is a smooth curve apart from one cusp, so it has measure $0$; Lebesgue measure is complete.

### 5
answer: d
topics: functional-analysis/lp-spaces
difficulty: 1

Let $f : \mathbb{R} \to \mathbb{R}$ be continuous with $f(0) = 1$ and $f(x) = 0$ for $|x| > 1$, and let $f_n(x) = f(x + n)$. Consider the statements:
(i) $(f_n)$ converges in $L^\infty(\mathbb{R})$.
(ii) $(f_n)$ converges in $L^p(\mathbb{R})$ for some $1 \le p < \infty$.
(iii) $(f_n)$ converges in $L^p(\mathbb{R})$ for all $1 \le p < \infty$.

- (a) (i), (ii), (iii) are true.
- (b) (i) and (ii) are true, but (iii) is false.
- (c) (i) and (iii) are true, but (ii) is false.
- (d) (i), (ii), (iii) are false.

> $f_n \to 0$ pointwise, but $\|f_n\|_p = \|f\|_p \ne 0$ for every $p \le \infty$, so there is no limit in any $L^p$.

### 6
answer: a
topics: functional-analysis/banach-hilbert
difficulty: 1

Let $M = \left\{f \in L^2(-1, 1) : \int_{-1}^{1} f(x)\, dx = 0\right\}$ and $g(x) = x^2$. What is $\inf\{\|g - f\|_2 : f \in M\}$?

- (a) $\frac{\sqrt{2}}{3}$
- (b) $\frac{1}{3}$
- (c) $\frac{2}{3}$
- (d) $1$

> $M^\perp$ is the constants; the distance is the norm of the projection of $x^2$ onto them, $\|\tfrac{1}{3}\|_2 = \sqrt{2/9}$.

### 7
answer: a
topics: functional-analysis/operators
difficulty: 2

Let $T : (C^1([0, 1]), \|\cdot\|_\infty) \to (C([0, 1]), \|\cdot\|_\infty)$, $T(f) = f'$. Consider the statements:
(i) $T$ is a closed operator.
(ii) $(C^1([0, 1]), \|\cdot\|_\infty)$ is a Banach space.

- (a) (i) is true but (ii) is false.
- (b) (i) and (ii) are both true.
- (c) (i) and (ii) are both false.
- (d) (i) is false but (ii) is true.

> If $f_n \to f$ and $f_n' \to g$ uniformly then $f \in C^1$ with $f' = g$, so $T$ is closed. But $C^1$ is not complete in the sup norm (polynomials approximating $|x - \frac{1}{2}|$).

### 8
answer: d
topics: complex-analysis/singularities
difficulty: 1

Consider $f(z) = \frac{\sin z}{z^3}$ and $g(w) = f(1/w)$, for $z, w \in \mathbb{C} \setminus \{0\}$. Choose the correct statement.

- (a) $f$ has a pole of order $3$ at $0$ and $g$ has a pole of order $3$ at $0$.
- (b) $f$ has a pole of order $3$ at $0$ and $g$ has an essential singularity at $0$.
- (c) $f$ has a pole of order $2$ at $0$ and $g$ has a pole of order $3$ at $0$.
- (d) $f$ has a pole of order $2$ at $0$ and $g$ has an essential singularity at $0$.

> $f = z^{-2} - \frac{1}{6} + \cdots$; $g(w) = w^3 \sin(1/w)$ has infinitely many negative-power terms.

### 9
answer: b
topics: complex-analysis/conformal
difficulty: 2

Consider the domains in $\mathbb{C}$: (i) $\{\operatorname{Re} z > 0,\ \operatorname{Im} z > 0\}$; (ii) a bounded domain; (iii) $\mathbb{C} \setminus \{0\}$; (iv) $\mathbb{C} \setminus \overline{U}$, where $U$ is an open subset of $\mathbb{C}$ with $U \ne \mathbb{C}$. From which of these does there exist an injective holomorphic function into the unit disc $\mathbb{D}$?

- (a) (i), (ii), and (iii).
- (b) (i), (ii), and (iv).
- (c) (i), (iii), and (iv).
- (d) (i) and (ii).

> (i) Riemann map; (ii) scale into $\mathbb{D}$. (iv) By the paper's convention all sets are nonempty, so $U$ contains a disc $|z - a| < r$; then $z \mapsto \frac{r}{2(z - a)}$ is injective from $\mathbb{C} \setminus \overline{U}$ into $\mathbb{D}$. (iii) A bounded holomorphic function on $\mathbb{C} \setminus \{0\}$ extends to a bounded entire one, hence is constant.

### 10
answer: a
topics: topology/point-set
difficulty: 2

Let $X$ be a Hausdorff space such that for every closed $A \subseteq X$ and continuous $f : A \to [0, 1]$ there is a continuous $\tilde{f} : X \to [0, 1]$ with $\tilde{f}|_A = f$. Which is necessarily true?

- (a) If $C_1, C_2$ are disjoint closed sets, there are disjoint open sets $O_1 \supseteq C_1$, $O_2 \supseteq C_2$.
- (b) $X$ is compact.
- (c) $X$ is connected.
- (d) All singleton subsets of $X$ are open.

> Extend the function equal to $0$ on $C_1$ and $1$ on $C_2$ and take $O_1 = \tilde{f}^{-1}[0, \frac{1}{2})$, $O_2 = \tilde{f}^{-1}(\frac{1}{2}, 1]$ (so $X$ is normal). $\mathbb{R}$ and discrete spaces refute the others.

## Part B

### 1
answer: a
topics: topology/compactness
difficulty: 1

Let $X, Y$ be metric spaces and $f : X \to Y$ a bijective continuous function. Choose the correct statement.

- (a) If $X$ is compact, then $f$ is a homeomorphism.
- (b) If $Y$ is compact, then $X$ is compact.
- (c) If $Y$ is connected, then $X$ is connected.
- (d) If $X = \mathbb{R}$ and $Y \subseteq \mathbb{R}^2$, then $Y$ is a closed set.

> A continuous bijection from a compact space to a Hausdorff space is closed. Counterexamples: $[0, 2\pi) \to S^1$ for (b); $[0, 1) \cup [2, 3] \to [0, 2]$ for (c); a non-closed injectively immersed curve, e.g. a spiral winding toward a circle, for (d).

### 2
answer: b
topics: functional-analysis/banach-hilbert
difficulty: 1

Let $E$ be a closed convex subset of a Hilbert space $H$. For each $x \in H$ there is a unique $y_0 \in E$ minimizing $\|x - y\|$ over $y \in E$. Which does $y_0$ satisfy?

- (a) $\langle x - y_0, z - y_0 \rangle = 0$ for all $z \in E$.
- (b) $\langle x - y_0, z - y_0 \rangle \le 0$ for all $z \in E$.
- (c) $\langle x - y_0, z - y_0 \rangle \ge 0$ for all $z \in E$.
- (d) $y_0 \in x + E^\perp$.

> This is the variational inequality for the metric projection onto a closed convex set.

### 3
answer: b
topics: topology/metric-spaces, functional-analysis/banach-hilbert
difficulty: 2

Consider, for $f \in C([0, 1])$, the equation
$$2 f(x) - \int_0^1 \cos(f(y)) \sqrt{1 + (x - y)^2}\, dy + \sin(e^x) = 0, \quad x \in [0, 1].$$
Choose the correct statement.

- (a) There exists no solution in $C([0, 1])$.
- (b) There exists a unique solution $f \in C([0, 1])$.
- (c) There exist exactly two solutions in $C([0, 1])$.
- (d) There exist infinitely many solutions in $C([0, 1])$.

> Write it as $f = \Phi(f)$ with $\Phi f(x) = \frac{1}{2}\left[\int_0^1 \cos(f(y)) \sqrt{1 + (x - y)^2}\, dy - \sin e^x\right]$. Since $|\cos a - \cos b| \le |a - b|$ and $\sqrt{1 + (x - y)^2} \le \sqrt{2}$, $\|\Phi f - \Phi g\|_\infty \le \frac{\sqrt{2}}{2} \|f - g\|_\infty$: a contraction.

### 4
answer: b
topics: real-analysis/differentiation
difficulty: 2

Consider the functions on $\mathbb{R} \setminus \{0\}$: (i) $f(t) = t + 2t^2 \sin(1/t)$; (ii) $g(t) = t + 2t^3 \sin(1/t)$; (iii) $h(t) = t^3 \cos t$. Which has an inverse on $(-\epsilon, \epsilon) \setminus \{0\}$ for some $\epsilon > 0$?

- (a) Only (iii).
- (b) Only (ii) and (iii).
- (c) Only (ii).
- (d) All the functions (i), (ii), and (iii).

> (i) $f'(t) = 1 + 4t \sin\frac{1}{t} - 2\cos\frac{1}{t}$ changes sign in every $(0, \epsilon)$, so $f$ is not injective there. (ii) $g'(t) \to 1$, so $g$ is increasing near $0$, negative for $t < 0$ and positive for $t > 0$. (iii) $h' = t^2 (3\cos t - t \sin t) > 0$ for small $t \ne 0$.

### 5
answer: b
topics: measure-theory/lebesgue
difficulty: 2

Let $f_n, f$ be real Lebesgue measurable functions on $[0, 1]$ with $f_n \to f$ pointwise. Consider the statements:
(i) For all $\epsilon > 0$ there is a compact $K \subseteq [0, 1]$ of measure $> 1 - \epsilon$ on which $f_n \to f$ uniformly.
(ii) There is a dense set $U \subseteq [0, 1]$ on which $f_n \to f$ uniformly.
Which are necessarily true?

- (a) (i) and (ii) are both true.
- (b) (i) is true but (ii) is false.
- (c) (ii) is true but (i) is false.
- (d) (i) and (ii) are both false.

> (i) is Egorov's theorem plus inner regularity. For (ii) take $f_n(x) = x^n$: a dense $U$ contains points of $[0, 1)$ arbitrarily close to $1$, where $\sup x^n = 1$.

### 6
answer: d
topics: measure-theory/lebesgue
difficulty: 1

Choose the correct option.

- (a) There exists $f \in C(\mathbb{R})$ such that $\lim_{\epsilon \to 0} \int_0^1 (f(x + \epsilon) - f(x))\, dx \ne 0$.
- (b) There exists $f \in L^\infty(\mathbb{R})$ such that $\lim_{\epsilon \to 0} \int_0^1 (f(x + \epsilon) - f(x))\, dx \ne 0$.
- (c) There exists $f \in L^2(\mathbb{R})$ such that $\lim_{\epsilon \to 0} \int_0^1 (f(x + \epsilon) - f(x))\, dx \ne 0$.
- (d) For all $f \in L^1(\mathbb{R})$, $\lim_{\epsilon \to 0} \int_0^1 (f(x + \epsilon) - f(x))\, dx = 0$.

> The integral equals $\int_1^{1+\epsilon} f - \int_0^\epsilon f \to 0$ by absolute continuity of the integral, for any locally integrable $f$ ($L^2$, $L^\infty$ and $C$ are all in $L^1_{loc}$).

### 7
answer: b
topics: functional-analysis/lp-spaces
difficulty: 1

Let $f_n(x) = \sin(n\pi x)$. Choose the correct statement.

- (a) $(f_n)$ converges in $L^2(0, 2)$.
- (b) $(f_n)$ does not have any convergent subsequence in $L^2(0, 2)$.
- (c) There exists $E \subseteq (0, 2)$ of Lebesgue measure $2$ such that $f_n|_E$ converges pointwise.
- (d) There exists an interval $F \subset (0, 2)$ such that $f_n|_F$ converges in $L^2(F)$.

> On $(0, 2)$ the $f_n$ are orthogonal with $\|f_n\|_2 = 1$, so $\|f_n - f_m\|_2 = \sqrt{2}$ for $n \ne m$ and no subsequence is Cauchy.

### 8
answer: b
topics: topology/metric-spaces
difficulty: 3

Let $X = \mathbb{R}^{2025}$ with the norm $\|(x_1, \dots, x_{2025})\| = \sum |x_i|$ and $T : X \to X$, $T(u) = u$ if $\|u\| \le 1$, $T(u) = u / \|u\|$ if $\|u\| > 1$. Consider the statements:
(i) $\|T(u) - T(v)\| \le \|u - v\|$ for all $u, v$.
(ii) $\|T(u) - T(v)\| \le 2\|u - v\|$ for all $u, v$.
(iii) $\|T(u) - T(v)\| \le 3\|u - v\|$ for all $u, v$.

- (a) (i), (ii) and (iii) are true.
- (b) Only (ii) and (iii) are true.
- (c) Only (iii) is true.
- (d) (i), (ii) and (iii) are false.

> For $u = (1, 0, \dots)$, $v = (1, \delta, 0, \dots)$: $\|Tu - Tv\| = \frac{2\delta}{1 + \delta} > \delta = \|u - v\|$, so (i) fails. The radial retraction is $2$-Lipschitz in any normed space: if $\|u\| \le 1 < \|v\|$, $\|Tv - Tu\| \le (\|v\| - 1) + \|v - u\| \le 2\|v - u\|$, and similarly when both exceed $1$.

### 9
answer: c
topics: complex-analysis/holomorphic
difficulty: 2

Let $\mathcal{F} = \{f : \mathbb{D} \to \mathbb{D} \text{ holomorphic} : f(\tfrac{1}{2}) = 0\}$ and $\alpha = \sup\{\operatorname{Im} f(0) : f \in \mathcal{F}\}$. Choose the correct option.

- (a) $\alpha = 1$
- (b) $\alpha = \frac{1}{3}$
- (c) $\alpha = \frac{1}{2}$
- (d) $\alpha = \frac{2}{3}$

> Schwarz–Pick gives $|f(0)| \le \left|\frac{0 - 1/2}{1 - 0}\right| = \frac{1}{2}$, attained by $f(z) = -i\, \frac{z - 1/2}{1 - z/2}$, for which $f(0) = \frac{i}{2}$.

### 10
answer: b
topics: complex-analysis/holomorphic
difficulty: 3

Let $f : \mathbb{D} \to \mathbb{C}$ be holomorphic with $|f(z)| \ge \sqrt{|z|}$ for all $z \in \mathbb{D}$. Consider the statements:
(i) There exists $z_0 \in \mathbb{D}$ with $|f(z_0)| < 1$.
(ii) There exists $z_0 \in \mathbb{D}$ with $|f(z_0)| \ge 1$.
(iii) $f$ is bounded.

- (a) Only (i) is true.
- (b) Only (ii) is true.
- (c) Only (i) and (ii) are true.
- (d) Only (ii) and (iii) are true.

> $f(0) \ne 0$ (otherwise $|f| \sim |z|^k$ with $k \ge 1$, contradicting $|f| \ge |z|^{1/2}$), so $1/f$ is holomorphic with $|1/f| \le r^{-1/2}$ on $|z| = r$; the maximum principle and $r \to 1$ give $|f(0)| \ge 1$, hence (ii). $f \equiv 1$ shows (i) need not hold and $f = e^{(1+z)/(1-z)}$ shows (iii) need not hold.
