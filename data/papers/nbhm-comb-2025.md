---
id: nbhm-comb-2025
exam: NBHM Scholarship Test
year: 2025
subject: Mathematics
title: NBHM Master's and Doctoral Scholarship Written Test 2025
duration_min: 180

default_status: published
default_note: Official NBHM answer key.

source_note: NBHM Master's and Doctoral Scholarship Written Test held 25 January 2025 with the official key (comb25key.pdf). Transcribed from the PDF text layer so spot-check garbled formulas. TF pairs are flattened one assertion per question in original order (original Q21-25 and Q36-40 each give an (a) then a (b)).

sections:
  A: {name: Part M Section 1 - short answer (original Q1-20), type: SA}
  B: {name: Part M Section 2 - true/false (original Q21-25 as a/b pairs), type: TF}
  C: {name: Part D Section 1 - short answer (original Q26-35), type: SA}
  D: {name: Part D Section 2 - true/false (original Q36-40 as a/b pairs), type: TF}

scoring_rules:
  verified: true
  note: From the paper cover. Short answer +4 with no negative marking. True/false +2 or -2 per assertion. The M-Score and D-Score combinations (D-Score weights Part D sections by 1.5) are not computed here.
  by_section:
    A: {correct: 4, wrong: 0, blank: 0}
    B: {correct: 2, wrong: -2, blank: 0}
    C: {correct: 4, wrong: 0, blank: 0}
    D: {correct: 2, wrong: -2, blank: 0}

notation: |
  $\mathbb{N}=\{0,1,2,\dots\}$ unless stated; $\{x\}$ is the fractional part of $x$; standard notation otherwise.
---

## Part A

### 1
answer: b, c
type: MSQ
topics: topology/metric-spaces
difficulty: 3

Let $X$ be the set of all continuous real-valued functions on the interval $I=[0,1]$. Equip $X$ with the metric $d(f,g)=\int_0^1|f(x)-g(x)|\,dx$. Consider the sequence $(f_n)_{n\ge1}$ in $X$ where $f_n(x)=n$ if $0\le x\le\frac1{n^2}$ and $f_n(x)=\frac1{\sqrt x}$ if $\frac1{n^2}\le x\le1$. On the metric space $(X,d)$, which of the following is/are true?

- (a) The sequence $(f_n)_{n\ge1}$ is not Cauchy.
- (b) The sequence $(f_n)_{n\ge1}$ is Cauchy.
- (c) The sequence $(f_n)_{n\ge1}$ is Cauchy but does not converge in $X$.
- (d) The sequence $(f_n)_{n\ge1}$ converges in $X$.

### 2
answer: 1/2
type: SA
topics: real-analysis/function-sequences
difficulty: 2

Does $\displaystyle\lim_{n\to\infty}\int_0^1\frac{n\,x^n}{1+x}\,dx$ exist? If it does not exist, then write "limit does not exist" in the answer box; if the limit exists, then compute the limit and enter it in the answer box.

### 3
answer: $k\in(0,1)$
accept: (0,1)
accept: 0<k<1
type: SA
topics: real-analysis/sequences-series
difficulty: 3

For what non-zero reals $k$ does the series $\displaystyle\sum_{n=2}^{\infty}\frac{1}{n^{\,1+\frac{\log\log n}{k\log n}}}$ converge?

### 4
answer: b, d
type: MSQ
topics: algebra/rings-fields
difficulty: 2

The prime elements of the ring $\mathbb{Z}[i]=\{a+ib\mid a,b\in\mathbb{Z}\}$ are called Gaussian primes. Which of the following are Gaussian primes?

- (a) $5+0i$
- (b) $0+7i$
- (c) $3+5i$
- (d) $4+5i$

### 5
answer: a, b, d
type: MSQ
topics: topology/metric-spaces
difficulty: 2

Given a metric $d$ on $\mathbb{R}^2$, the closed unit ball around $(0,0)$ with respect to $d$ is the set $\{(x,y)\in\mathbb{R}^2\mid d((x,y),(0,0))\le1\}$. If $d$ is induced by a norm, then which of the following shapes can the closed unit ball around $(0,0)$ with respect to $d$ take?

- (a) A rectangle
- (b) An ellipse
- (c) An equilateral triangle
- (d) A parallelogram that is not a rectangle

### 6
answer: $9!$
type: SA
topics: algebra/groups
difficulty: 1

Let $S_{11}$ be the symmetric group on 11 letters. How many subgroups of order 11 are there in $S_{11}$?

### 7
answer: $e^{-1}$
type: SA
topics: probability/counting
difficulty: 1

For $n\ge1$, let $S_n$ denote the set of all permutations of $\{1,2,\dots,n\}$. Let $p_n$ denote the probability of the event that a randomly chosen permutation does not fix any integer in its original position. Find $\lim_{n\to\infty}p_n$.

### 8
answer: $\mathrm{Trace}(A)+1$
accept: tr(A)+1
type: SA
topics: linear-algebra/matrices
difficulty: 1

Let $A$ be an $n\times n$ matrix with real entries and having rank 1, where $n\ge2$. Find $\det(A+I)$ in terms of $A$.

### 9
answer: a, c, d
type: MSQ
topics: topology/metric-spaces
difficulty: 3

On $C[-1,1]$, the set of all continuous real-valued functions on the interval $I=[-1,1]$, consider the two metrics $d_1(f,g)=\max_{t\in I}|f(t)-g(t)|$ and $d_2(f,g)=\frac12\int_{-1}^{1}|f(s)-g(s)|\,ds$. Let $A\subset C[-1,1]$ be the set of all continuous functions $f:I\to I$. Which of the following is/are true?

- (a) $A$ is a bounded subset of both $(C[-1,1],d_1)$ and $(C[-1,1],d_2)$.
- (b) $\sup_{f,g\in A}d_2(f,g)<\sup_{F,G\in A}d_1(F,G)$.
- (c) $A$ is a closed subset of $(C[-1,1],d_1)$.
- (d) $A$ is a closed subset of $(C[-1,1],d_2)$.

### 10
answer: 21
type: SA
topics: number-theory/elementary
difficulty: 2

How many 4-digit numbers divisible by 15 can you form using only the digits 2, 3, 5, and 7, with repetition of digits allowed?

### 11
answer: 1, 2, 3, 4, 5
type: SA
topics: linear-algebra/vector-spaces
difficulty: 1

Let $P(4)$ be the vector space of real polynomials of degree less than or equal to 4. Given a basis $B=\{p_0,\dots,p_4\}$ of $P(4)$, let $S_B$ be the set of degrees of the $p_i$. What are the possible cardinalities of $S_B$?

### 12
answer: $(1,-3,4)$
accept: a=1, b=-3, c=4
type: SA
topics: real-analysis/differentiation
difficulty: 1

What is the value of the triple $(a,b,c)$ if $f:\mathbb{R}\to\mathbb{R}$ defined by $f(x)=x^3-2x^2+3$ for $x\ge1$ and $f(x)=ax^2+bx+c$ for $x<1$ is twice differentiable?

### 13
answer: 5/3
type: SA
topics: complex-analysis/holomorphic
difficulty: 1

Let $f:\mathbb{C}\to\mathbb{C}$ be an entire function with $f(x+iy)=u(x,y)+iv(x,y)$ (where $u$ and $v$ are real-valued). Further, let $\dfrac{\partial u}{\partial x}=x^2-y^2$, $\dfrac{\partial u}{\partial y}=-2xy$, and $f(0)=-1$. Evaluate $f(2)$.

### 14
answer: a, d
type: MSQ
topics: number-theory/elementary
difficulty: 2

Which of the following subsets of $\mathbb{N}$, where $\mathbb{N}:=\{0,1,2,\dots\}$, are closed under multiplication?

- (a) $\{a^2+b^2\mid a,b\in\mathbb{N}\}$
- (b) $\{a^3+b^3\mid a,b\in\mathbb{N}\}$
- (c) $\{a^2+b^2+c^2\mid a,b,c\in\mathbb{N}\}$
- (d) $\{a^2+b^2+c^2+d^2\mid a,b,c,d\in\mathbb{N}\}$

### 15
answer: 316
type: SA
topics: algebra/groups
difficulty: 3

What is the number of homomorphisms from the symmetric group $S_7$ to the alternating group $A_8$ (the subgroup of all even permutations in the symmetric group $S_8$)?

### 16
answer: $\dfrac{3^{n-1}}{2^{n-2}}$
type: SA
topics: real-analysis/sequences-series
difficulty: 2

Consider the finite sequence $A_1=(2,2^2,2^3,\dots,2^n)$ with $n$ terms, $n\ge3$. We form the new finite sequence $A_2$ with $(n-1)$ terms by taking the averages of consecutive terms in $A_1$, i.e. $A_2=\left(\frac{2+2^2}{2},\frac{2^2+2^3}{2},\dots,\frac{2^{n-1}+2^n}{2}\right)$. Similarly, define $A_{i+1}$ by taking averages of consecutive elements of the sequence $A_i$ for $i\ge2$. Repeat this process until you have only one term. What is its value?

### 17
answer: 224
type: SA
topics: linear-algebra/matrices
difficulty: 2

Find the number of $2\times2$ real invertible matrices whose entries are 1, 2, 3, or 4, allowing repetition of these numbers for different entries.

### 18
answer: 2, 3
type: SA
topics: number-theory/elementary
difficulty: 3

Let $x,y,z$ be integers and let $1<x<y<z$. You are given that $(x-1)(y-1)(z-1)$ divides $xyz-1$. You are also given that there is more than one integer value of $\dfrac{xyz-1}{(x-1)(y-1)(z-1)}$ for $x,y,z$ as above. Find all integer values of $\dfrac{xyz-1}{(x-1)(y-1)(z-1)}$ for $x,y,z\in\mathbb{Z}$ and $1<x<y<z$.

### 19
answer: $n\,\mathrm{Trace}(A)$
accept: n tr(A)
type: SA
topics: linear-algebra/linear-maps
difficulty: 1

Let $V=M_n(\mathbb{R})$ be the real vector space of $n\times n$ matrices with real entries. Let $A\in V$ and consider the linear map $T(X)=AX$ for all $X\in V$. The trace of $T$ in terms of $A$ is given by what?

### 20
answer: $1+4^n$
type: SA
topics: real-analysis/sequences-series
difficulty: 1

Let $a_n$ be a sequence defined recursively as $a_0=2$, $a_1=5$, and $a_{n+2}=5a_{n+1}-4a_n$ for all $n\ge0$. Find a formula (a closed-form expression in terms of $n$) for $a_n$.

## Part B

### 1
answer: T
topics: ode/odes
difficulty: 3

Let $x$ be a non-zero solution to the ODE $\ddot x-\sin^2(t)\,x^3=0$ with initial condition $x(0)=x_0$. For $x_0=0$, there are infinitely many solutions in any neighbourhood of $t=0$.

### 2
answer: T
topics: ode/odes
difficulty: 3

Let $x$ be a non-zero solution to the ODE $\ddot x-\sin^2(t)\,x^3=0$ with initial condition $x(0)=x_0$. Any nonzero solution can vanish at most once in $[0,\infty)$.

### 3
answer: F
topics: number-theory/elementary
difficulty: 3

It is known that in an arithmetic progression $\{a,a+d,a+2d,\dots\}$, where $a,d\in\mathbb{Z}_+$, there are infinitely many primes, provided that $\gcd(a,d)=1$. For a prime number $p$, let $m_p=\max\{m\in\mathbb{Z}_+\setminus\{1\}:\text{each of the numbers }p-1,\,p+1,\text{ and }p+2\text{ has at least }m\text{ distinct prime factors}\}$. Then there exists an $N$ such that $m_p<N$ for all primes $p$.

### 4
answer: T
topics: number-theory/elementary
difficulty: 3

It is known that in an arithmetic progression $\{a,a+d,a+2d,\dots\}$, where $a,d\in\mathbb{Z}_+$, there are infinitely many primes, provided that $\gcd(a,d)=1$. Let $\gcd(a,d)=1$. Then there are infinitely many numbers in the arithmetic progression $\{a,a+d,a+2d,\dots\}$ having exactly two prime factors.

### 5
answer: F
topics: algebra/rings-fields
difficulty: 3

Let $i:=\sqrt{-1}$. All subrings of $\mathbb{Q}[i]$ are unique factorization domains.

### 6
answer: F
topics: algebra/rings-fields
difficulty: 2

All subrings of $\mathbb{Q}$ are exactly of the form $\mathbb{Z}\left[\frac1n\right]$ for some non-zero integer $n$.

### 7
answer: F
topics: linear-algebra/vector-spaces
difficulty: 2

Let $V$ be a subset of $\mathbb{R}$. If $V$ can be endowed with the structure of a non-zero vector space over $\mathbb{R}$, then $V$ must necessarily be an unbounded set.

### 8
answer: F
topics: linear-algebra/vector-spaces
difficulty: 3

Let $V=(0,+\infty)$ and define $x\oplus y:=xy$ (the usual multiplication in $\mathbb{R}$) for each $x,y\in V$. There does not exist any scalar multiplication between the reals and the elements of $V$ that will make $V$ a vector space over $\mathbb{R}$ with vector addition given by $\oplus$.

### 9
answer: T
topics: linear-algebra/canonical-forms
difficulty: 3

Let $A$ be a non-zero $2\times2$ complex matrix such that $\exp(A)=I_2$, where $I_2$ is the $2\times2$ identity matrix. Then $A$ is diagonalizable.

### 10
answer: F
topics: linear-algebra/canonical-forms
difficulty: 2

Let $A$ be a non-zero $2\times2$ complex matrix such that $\exp(A)=I_2$, where $I_2$ is the $2\times2$ identity matrix. Then $\mathrm{Trace}(A)$ is zero.

## Part C

### 1
answer: 1
type: SA
topics: ode/odes
difficulty: 3

Let $(x(t),y(t))\in\mathbb{R}^2$ be a non-constant solution to the ODE $\dot x=\dfrac{x^3}{1+y^2}$, $\dot y=\dfrac{y^3}{1+x^2}$, $t>0$, and assume that the limits $\lim_{t\to0^+}x(t)=:x(0)$ and $\lim_{t\to0^+}y(t)=:y(0)$ exist. Let $T=\{t\ge0:(x(t),y(t))=(x(0),y(0))\}$. What is the cardinality of $T$?

### 2
answer: $\dfrac{15!}{10!}$
accept: 360360
type: SA
topics: probability/counting
difficulty: 3

Suppose 40 identical empty boxes are arranged in a line. You are given 30 balls of identical size and of 5 different colours. In how many ways can you put these balls into the given boxes so that each box contains at most one ball and all balls of the same colour are consecutively placed in line?

### 3
answer: $1-\gamma$
type: SA
topics: real-analysis/sequences-series
difficulty: 3

It is known that $\lim_{n\to\infty}\left(\sum_{j=1}^n\frac1j-\log n\right)=\gamma$, where $\gamma$ is the Euler--Mascheroni constant. For a real number $x$, suppose $\{x\}$ denotes the fractional part of $x$, i.e. $\{x\}\in[0,1)$ and $x-\{x\}\in\mathbb{Z}$. In terms of $\gamma$, evaluate $\displaystyle\lim_{n\to\infty}\frac1n\sum_{j=1}^n\left\{\frac nj\right\}$.

### 4
answer: 11
type: SA
topics: algebra/polynomials
difficulty: 3

Let $R=\mathbb{Z}/n\mathbb{Z}$ be the commutative ring of integers modulo $n$ and consider $p(x)=x^2+x+1$ and $q(x)=x^4+2x^3+x^2+2025x+2024$ from $R[x]$. The number of integers $n$, where $n\ge10$, such that $p(x)$ divides $q(x)$ in $R[x]$ is equal to what?

### 5
answer: Either $f(a)=0$ or $f$ is a constant function
accept: f(a)=0 or f is constant
accept: f(a)=0 or f is a constant function
accept: f(a)=0 or f constant
accept: f(a)=0 or f = constant
type: SA
topics: complex-analysis/holomorphic
difficulty: 2

Let $D$ be a domain in the complex plane, let $a\in D$, and let $f:D\to\mathbb{C}$ be a holomorphic function. Suppose there exists a number $r>0$ such that the disc $D(a,r):=\{z\in\mathbb{C}:|z-a|<r\}$ is contained in $D$ and such that $|f(a)|\le|f(z)|$ for every $z\in D(a,r)$. What more can you say about $f$? Give the most specific answer possible from the information given.

### 6
answer: 4
type: SA
topics: topology/algebraic-topology
difficulty: 2

Let $X$ be a path connected, locally path connected, and semi-locally simply connected topological space. If the fundamental group of $X$ is $\mathbb{Z}/6\mathbb{Z}$, then how many equivalence classes of path connected covering spaces does $X$ have?

### 7
answer: $\prod(x-\lambda_i)^{n_i+1}$
type: SA
topics: linear-algebra/canonical-forms
difficulty: 3

Let $\prod(x-\lambda_i)^{n_i}$, $n_i\in\mathbb{Z}_+$, be the minimal polynomial of an $n\times n$ matrix $A$ with real entries, $n\ge2$. Find the minimal polynomial of the matrix $\begin{pmatrix}A&I\\0&A\end{pmatrix}$.

### 8
answer: the set of all odd functions in $L^2[-1,1]$
accept: odd functions
accept: the set of odd functions
accept: all odd functions
accept: odd
accept: odd functions in L^2[-1,1]
type: SA
topics: functional-analysis/banach-hilbert
difficulty: 2

Consider the real space $L^2[-1,1]$ with the standard inner product and the subspace $M=\mathrm{span}\{t^{2k}:k=0,1,2,\dots\}$. Find $M^\perp$, i.e. the orthogonal complement to $M$ in $L^2[-1,1]$.

### 9
answer: c
type: MSQ
topics: complex-analysis/singularities
difficulty: 2

Let $D^*$ denote the set $\{z\in\mathbb{C}:|z|<1,\ z\neq0\}$. Let $f:D^*\to\mathbb{C}\setminus\{\pm10\}$ be a holomorphic map. Which of the following is/are true?

- (a) $f$ always has an essential singularity at $z=0$.
- (b) $f$ either has an essential singularity or a pole at $z=0$.
- (c) $f$ can never have an essential singularity at $z=0$.
- (d) $f$ has neither an essential singularity nor a pole at $z=0$.

### 10
answer: $[0,\infty)$ (equivalently $\{c^2\mid c\in\mathbb{R}\}$)
accept: $[0,\infty)$
accept: non-negative reals
accept: nonnegative real numbers
accept: all non-negative real numbers
accept: x>=0
type: SA
topics: linear-algebra/matrices
difficulty: 3

Identify explicitly the set $\{\det(A-A^T)\in\mathbb{R}:A\in M_4(\mathbb{R})\}$, where $M_4(\mathbb{R})$ is the real vector space of $4\times4$ matrices with real entries and $A^T$ denotes the transpose of the matrix $A$.

## Part D

### 1
answer: F
topics: measure-theory/lebesgue
difficulty: 3

Let $I$ denote the interval $[0,1]$. Let $f:I\to\mathbb{R}$ be continuous almost everywhere. Then there exists a continuous function $g:I\to\mathbb{R}$ such that $f=g$ almost everywhere.

### 2
answer: F
topics: measure-theory/lebesgue
difficulty: 2

Let $I$ denote the interval $[0,1]$. Let $g:I\to\mathbb{R}$ be a continuous function. If a function $f:I\to\mathbb{R}$ is such that $f=g$ almost everywhere, then $f$ is continuous almost everywhere.

### 3
answer: F
topics: algebra/galois-theory
difficulty: 3

Let $p$ be a fixed prime and $\mathbb{F}_p$ the finite field with $p$ elements. Suppose $L\supset K\supset\mathbb{F}_p$ are field extensions such that $\mathrm{Gal}(L/K)=\mathbb{Z}/m\mathbb{Z}$ and $\mathrm{Gal}(K/\mathbb{F}_p)=\mathbb{Z}/n\mathbb{Z}$. Then $\mathrm{Gal}(L/\mathbb{F}_p)=\mathbb{Z}/m\mathbb{Z}\times\mathbb{Z}/n\mathbb{Z}$.

### 4
answer: F
topics: algebra/galois-theory
difficulty: 3

There exist infinitely many Galois extensions of $\mathbb{Q}$ with Galois group isomorphic to $\mathbb{Z}$.

### 5
answer: F
topics: functional-analysis/banach-hilbert
difficulty: 3

Let $X$ be a Banach space. Given a sequence of unit vectors $(u_n)_{n\ge1}$ in $X$ and $(\lambda_n)_{n\ge1}\subset\mathbb{R}$, $\sum_n\lambda_nu_n$ converges in $X$ if and only if $\sum_n|\lambda_n|<\infty$.

### 6
answer: T
topics: functional-analysis/banach-hilbert
difficulty: 3

Let $X$ be a Banach space. $X$ is finite dimensional if and only if each of its subspaces is closed.

### 7
answer: F
topics: complex-analysis/conformal
difficulty: 3

By a rational map $f$ we mean a complex-valued function of the form $f=p/q$, where $p,q\in\mathbb{C}[z]$ have no common zeros, defined at all complex numbers other than the zeros of $q$. Let $D$ denote the intersection of two fixed, distinct, intersecting open discs in $\mathbb{C}$. There exists no rational function that maps $D$ conformally and injectively onto the sector $S_a=\{re^{i\theta}\in\mathbb{C}:r>0\text{ and }-a<\theta<a\}$ for some $a\in(0,\pi)$.

### 8
answer: T
topics: complex-analysis/conformal
difficulty: 2

By a rational map $f$ we mean a complex-valued function of the form $f=p/q$, where $p,q\in\mathbb{C}[z]$ have no common zeros, defined at all complex numbers other than the zeros of $q$. Given some (fixed) open disc in $\mathbb{C}$, there exists some rational map $p/q$ with $q$ non-constant that maps this disc onto a bounded image.

### 9
answer: F
topics: algebra/groups
difficulty: 3

Let $S^1\subset\mathbb{C}$ denote the unit circle, which forms a group under $e^{i\theta}\cdot e^{i\gamma}=e^{i(\theta+\gamma)}$ with identity element $1\in\mathbb{C}$. Define $G:=\{a+ib\in S^1:a,b\in\mathbb{Q}\}$. Note that $G$ itself forms a subgroup of $S^1$. The group $G$ is isomorphic to $\mathbb{Q}/\mathbb{Z}$.

### 10
answer: T
topics: algebra/groups
difficulty: 3
note: The condition on $a$ was garbled in the PDF text layer ("a = r/ps") and reconstructed as $a=r/p^s$. Check against the PDF.

Let $S^1\subset\mathbb{C}$ be the unit circle group and $G:=\{a+ib\in S^1:a,b\in\mathbb{Q}\}$, a subgroup of $S^1$. For a fixed prime $p$, the subset $H:=\{(a,b)\in G:a=r/p^s\text{ for some }r,s\in\mathbb{Z}\}$ forms a subgroup of $G$.
