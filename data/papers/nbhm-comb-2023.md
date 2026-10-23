---
id: nbhm-comb-2023
exam: NBHM Scholarship Test
year: 2023
subject: Mathematics
title: NBHM Master's and Doctoral Scholarship Written Test 2023
duration_min: 180

default_status: published
default_note: Official NBHM answer key.

source_note: NBHM Master's and Doctoral Scholarship Written Test held 29 April 2023 with the official key (comb23key.pdf). Transcribed from the PDF text layer so spot-check garbled formulas. TF pairs are flattened one assertion per question in original order (original Q21-25 each give an (a) then a (b)).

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
  $\mathbb{N}=\{1,2,\dots\}$; $\{y\}$ is the fractional part and $\lfloor y\rfloor$ the greatest integer $\le y$ where used; standard notation otherwise.
---

## Part A

### 1
answer: $4^{2023}$
type: SA
topics: probability/counting
difficulty: 1

There are exactly 2023 elements in a set $X$. What is the number of ordered 3-tuples $(P,Q,R)$, where $P,Q,R$ are subsets (possibly empty) of $X$ such that no two of them intersect (that is, all three intersections $P\cap Q$, $Q\cap R$, $R\cap P$ are empty)?

### 2
answer: $\pm\pi/2$
accept: $\pi/2$
type: SA
topics: complex-analysis/holomorphic
difficulty: 2

A complex number $\lambda$ is called a period of a function $f(z)$ on the complex plane if $f(z+\lambda)=f(z)$ for all $z\in\mathbb{C}$. The set of periods of any function is a subgroup of the group $\mathbb{C}$ under addition. Find all possible generators of this group when $f(z)=|\sin z|+|\cos z|$.

### 3
answer: $\ln 4-\ln 3$
accept: $2\ln 2-\ln 3$
type: SA
topics: real-analysis/integration
difficulty: 3

Let $F$ be the set of all continuous functions $f:[1,3]\to[-1,1]$ such that $\int_1^3 f(x)\,dx=0$. Find
$$\sup_{f\in F}\int_1^3 \frac{f(x)}{x}\,dx.$$

### 4
answer: 34
type: SA
topics: probability/counting
difficulty: 3

A finite set of positive integers is called selfish if it contains its own cardinality as a member. For example, $\{2,5\}$ is selfish but $\{1,2,5\}$ is not. A selfish set is called simple selfish if none of its proper subsets is selfish. For example, $\{2,5\}$ is simple selfish; and $\{1,3,7\}$ is selfish but not simple selfish. How many simple selfish subsets does $\{1,2,3,4,5,6,7,8,9\}$ have?

### 5
answer: 2
type: SA
topics: real-analysis/sequences-series
difficulty: 3
note: The expression was garbled in the PDF text layer and reconstructed as the sequence $\lfloor x_n/2\rfloor+\{x_n\}$. Check against the PDF.

A sequence $\{x_n\}$ of real numbers converges to a real number $x$: $\lim_{n\to\infty}x_n=x$. What is the maximum possible number of limit points that the sequence $\left\{\left\lfloor \frac{x_n}{2}\right\rfloor+\{x_n\}\right\}$ can have, where $\lfloor y\rfloor$ denotes the greatest integer less than or equal to the real number $y$ and $\{y\}=y-\lfloor y\rfloor$?

### 6
answer: 1/2
type: SA
topics: geometry/euclidean
difficulty: 1

A tractor is moving with a (non-zero) constant velocity (with its wheels turning normally, without slipping). Its back wheels have twice the radius of its front wheels. Let $f$ be a point on the rim of a front wheel and $b$ a point on the rim of a back wheel. Let $a_f$ and $a_b$ be respectively the magnitudes of the accelerations of the points $f$ and $b$ at some instant of time. If $a_f:a_b=1:k$, what is $k$? (All displacements, velocities, and accelerations are with respect to the ground.)

### 7
answer: 9
type: SA
topics: geometry/euclidean
difficulty: 1

Consider planes passing through the centre of a regular octahedron. With respect to how many of these is the octahedron symmetric? (To say that the octahedron is symmetric with respect to a plane means that the mirror reflection in the plane acts as a bijection on the points of the octahedron.)

### 8
answer: 8
type: SA
topics: linear-algebra/canonical-forms
difficulty: 2

Let $A$ be a $4\times4$ complex matrix with four distinct eigenvalues. Suppose that $0$ is one of the eigenvalues. How many distinct square roots does $A$ have? (A square root of $A$ is any $4\times4$ complex matrix $B$ such that $B^2=A$.)

### 9
answer: 100, 20, 4
type: SA
topics: algebra/groups
difficulty: 3

Let $G$ be a group of order 100. Let $n$ be the order of the normalizer (in $G$) of a Sylow-2 subgroup of $G$. What values can $n$ take?

### 10
answer: $4/\pi$
type: SA
topics: complex-analysis/residues
difficulty: 2

Consider the unit circle $\{z\in\mathbb{C}\mid |z|=1\}$ in the complex plane oriented in the anti-clockwise direction. Let $C$ be the portion of this oriented curve that lies in the lower half plane. Note that $C$ starts at $z=-1$ and ends at $z=1$. Evaluate the line integral
$$\int_C (1+z)\cos\left(\frac{\pi}{2}z\right)dz.$$

### 11
answer: 2
type: SA
topics: geometry/euclidean
difficulty: 2

Find the volume of the space in $\mathbb{R}^3$ bounded by the six planes $x+y+z=\pm1$, $x-y+z=\pm1$, and $x+y-z=\pm1$.

### 12
answer: 35/36
type: SA
topics: real-analysis/sequences-series
difficulty: 3

Compute the limit
$$\lim_{n\to\infty}\frac{\left(\sqrt1+\sqrt2+\cdots+\sqrt n\right)\left(\sqrt[3]1+\sqrt[3]2+\cdots+\sqrt[3]n\right)}{\left(\sqrt[6]1+\sqrt[6]2+\cdots+\sqrt[6]n\right)\left(\sqrt[3]{1^2}+\sqrt[3]{2^2}+\cdots+\sqrt[3]{n^2}\right)}.$$

### 13
answer: 376, 625
type: SA
topics: number-theory/elementary
difficulty: 1

Find all integers $m$, $2\le m\le 999$, such that $m^2\equiv m \pmod{1000}$.

### 14
answer: $n=2k$ for every integer $k\ge1$ (all even positive integers)
accept: even
accept: n is even
accept: n even
accept: n=2k
accept: all even n
accept: all even integers
accept: all even positive integers
type: SA
topics: linear-algebra/canonical-forms
difficulty: 2

Let $A$ be a real $n\times n$ matrix such that $A^{10}=I$, where $I$ denotes the $n\times n$ identity matrix. Suppose that $A$ has no real eigenvalues. Specify all values that $n$ could possibly take.

### 15
answer: 12
type: SA
topics: algebra/groups
difficulty: 1

Let $C_9$ denote the cyclic group of order 9. What is the number of subgroups of the Cartesian product $C_9\times C_9$ that are isomorphic to $C_9$?

### 16
answer: 2, 4
type: SA
topics: linear-algebra/matrices
difficulty: 2

Let $A$ be a real matrix of size $3\times n$ and rank $r$. Given that the equation $Ax=\begin{pmatrix}1\\0\\1\end{pmatrix}$ has no solution and that $Ax=\begin{pmatrix}0\\1\\0\end{pmatrix}$ has exactly one solution (as $x$ varies over all $n\times1$ real matrices), specify all values that $n+r$ can take.

### 17
answer: -5
type: SA
topics: real-analysis/multivariable
difficulty: 1

Let $A$, $b$, and $x$ be
$$A=\begin{pmatrix}1&1\\-1&1\\1&0\\0&-1\end{pmatrix},\quad b=\begin{pmatrix}1\\3\\0\\0\end{pmatrix},\quad x=\begin{pmatrix}x\\y\end{pmatrix}.$$
Let $C$ be the region of $\mathbb{R}^2$ defined by $C=\{x\in\mathbb{R}^2\mid Ax\le b\}$ ($Ax\le b$ means that the entries of $Ax$ are component-wise less than or equal to those of $b$). Find the minimum value of $f(x)=-3x-4y$ as $x$ varies over $C$.

### 18
answer: 1/3
type: SA
topics: topology/metric-spaces
difficulty: 1

For $x=(x_1,x_2,x_3)\in\mathbb{R}^3$, let $\|x\|_\infty=\max\{|x_1|,|x_2|,|x_3|\}$ and $\|x\|_1=|x_1|+|x_2|+|x_3|$. What is the largest positive $\lambda$ such that $\lambda\|x\|_1\le\|x\|_\infty$ for all $x\in\mathbb{R}^3$?

### 19
answer: $[-2,1]$
accept: $-2\le x\le 1$
type: SA
topics: real-analysis/sequences-series
difficulty: 2

Let $f:\mathbb{R}\to\mathbb{R}$ be the function $f(y)=(y^2+y)/2$. Given a real number $x$, we take it to be the zeroth term $x_0$ of a sequence $\{x_n\}_{n\ge0}$ where, for every $n\ge1$, $x_n=f(x_{n-1})$. We define $g(x)$ to be $\lim_{n\to\infty}x_n$ provided that the limit exists as a real number ($\pm\infty$ are not considered real numbers for the present purpose), and say that $g(x)$ is undefined otherwise. What is the domain of definition of the function $g(x)$?

### 20
answer: $n^2-r^2$
type: SA
topics: linear-algebra/linear-maps
difficulty: 3

Let $C$ be an $n\times n$ real matrix of rank $r$ and consider the real vector space $V_C=\{A \text{ a real } n\times n \text{ matrix}\mid CAC=0\}$. What is the dimension (as a real vector space) of $V_C$? If this dimension is only a function of $n$ and $r$, determine that function; otherwise write "varies".

## Part B

### 1
answer: T
topics: real-analysis/continuity
difficulty: 3

Let $f$ be a real valued function on $[0,1]$ such that $f(\lambda x+(1-\lambda)y)\ge\lambda f(x)+(1-\lambda)f(y)$ for all $x,y,\lambda\in[0,1]$. Then the set $\{u\in[0,1]\mid f(u)\le\alpha\}$ is closed for all real $\alpha$.

### 2
answer: F
topics: real-analysis/continuity
difficulty: 3

Let $f$ be a real valued function on $[0,1]$ such that $f(\lambda x+(1-\lambda)y)\ge\lambda f(x)+(1-\lambda)f(y)$ for all $x,y,\lambda\in[0,1]$. Then the set $\{u\in[0,1]\mid f(u)\ge\alpha\}$ is closed for all real $\alpha$.

### 3
answer: F
topics: real-analysis/sequences-series
difficulty: 3

Let $\{\alpha_n\}$ be a strictly increasing sequence of positive integers. For $k$ a positive integer, set $\beta_k=1$ if $k$ belongs to the sequence $\{\alpha_n\}$ and $\beta_k=0$ otherwise. The series $\sum_{k\ge1}(-1)^{\beta_k}/k$ converges when $\alpha_n=n^2$.

### 4
answer: T
topics: real-analysis/sequences-series
difficulty: 3

Let $\{\alpha_n\}$ be a strictly increasing sequence of positive integers. For $k$ a positive integer, set $\beta_k=1$ if $k$ belongs to the sequence $\{\alpha_n\}$ and $\beta_k=0$ otherwise. The series $\sum_{k\ge1}(-1)^{\beta_k}/k$ converges when $\alpha_n=2n-1$.

### 5
answer: T
topics: algebra/groups
difficulty: 3

Let $\{a_1,\dots,a_n\}\subseteq G$ be a conjugacy class in a finite group $G$, with $n\ge2$. Let $H_1,\dots,H_n$ be the centralisers of $a_1,\dots,a_n$ respectively: $H_i=\{g\in G\mid ga_i=a_ig\}$. Then the union of $H_1,\dots,H_n$ can never equal $G$.

### 6
answer: F
topics: algebra/groups
difficulty: 3

Let $\{a_1,\dots,a_n\}\subseteq G$ be a conjugacy class in a finite group $G$, with $n\ge2$. Let $H_1,\dots,H_n$ be the centralisers of $a_1,\dots,a_n$ respectively. Then no two $H_i$ can ever be equal.

### 7
answer: T
topics: real-analysis/continuity
difficulty: 3

Let $f:[0,\infty)\to\mathbb{R}$ be continuous and such that $\int_0^\infty f(x)\,dx<\infty$. If $f$ is uniformly continuous, then $\lim_{t\to\infty}f(t)$ exists.

### 8
answer: F
topics: real-analysis/continuity
difficulty: 3

Let $f:[0,\infty)\to\mathbb{R}$ be continuous and such that $\int_0^\infty f(x)\,dx<\infty$. Then $f$ is uniformly continuous.

### 9
answer: T
topics: linear-algebra/invariant-subspaces
difficulty: 1

Let $V$ be a real 3-dimensional vector space and let $T:V\to V$ be a linear transformation. A subspace $W$ is invariant if $T(w)\in W$ for every $w\in W$. Every such $T$ admits an invariant one-dimensional subspace.

### 10
answer: T
topics: linear-algebra/invariant-subspaces
difficulty: 2

Let $V$ be a real 3-dimensional vector space and let $T:V\to V$ be a linear transformation. A subspace $W$ is invariant if $T(w)\in W$ for every $w\in W$. Every such $T$ admits an invariant two-dimensional subspace.

## Part C

### 1
answer: 4
type: SA
topics: linear-algebra/matrices
difficulty: 1

Let $A$ be a real matrix of size $7\times6$ and rank 4. Let $n$ be the number of real (strictly) positive eigenvalues of $A^tA$, counted with multiplicity, where $A^t$ denotes the transpose of $A$. Specify all possibilities for $n$.

### 2
answer: 4
type: SA
topics: topology/point-set
difficulty: 3

There are precisely seven open sets in a topological space on a finite set $X$. What is the minimum possible cardinality of $X$?

### 3
answer: 2023
type: SA
topics: complex-analysis/residues
difficulty: 2

Let $C=\{z\in\mathbb{C}\mid|z|=2023\}$ be the circle in the complex plane with centre at the origin and radius 2023, oriented in the anti-clockwise direction. Let $f(z)=e^{\frac{\pi}{2}z}-e^{-\frac{\pi}{2}z}$. Evaluate the contour integral
$$\frac{1}{2\pi i}\oint_C\frac{f'(z)}{f(z)}\,dz.$$

### 4
answer: 4
type: SA
topics: algebra/rings-fields
difficulty: 2

How many different (non-isomorphic) structures of a ring with identity (not necessarily commutative) can a set with four elements carry?

### 5
answer: $[-1,\infty)$
accept: $y_0\ge-1$
accept: $y\ge-1$
type: SA
topics: ode/odes
difficulty: 3

Find the set of real values of $y_0$ such that there exists a bounded function $y(t):[0,\infty)\to\mathbb{R}$ that solves the initial value problem $y'(t)=(1-y^2(t))\cosh y(t)$ for $t>0$, $y(0)=y_0$.

### 6
answer: 60
type: SA
topics: algebra/groups
difficulty: 2

Consider the subgroup $V$ of $\mathbb{Q}^2$ (under addition) generated by $v_1=(\tfrac12,\tfrac13)$ and $v_2=(\tfrac14,\tfrac15)$: in other words, $V$ consists of integer linear combinations $av_1+bv_2$, $a,b\in\mathbb{Z}$. Let $U$ be the subgroup $\mathbb{Z}^2$ of $\mathbb{Q}^2$. What is the index of $U$ in $V$, i.e. the cardinality of the quotient group $V/U$?

### 7
answer: 1
type: SA
topics: complex-analysis/holomorphic
difficulty: 2

Consider the complex equation $e^z=3z+1$. How many roots does this equation admit in the region $|z|<1$?

### 8
answer: 400
type: SA
topics: algebra/groups
difficulty: 2

Let $G$ be the group of invertible $2\times2$ matrices with entries in the field $\mathbb{Z}/5\mathbb{Z}$ of 5 elements, with respect to the usual matrix multiplication. Let $S$ be the subset of those elements of $G$ that can be written in the form $LU$ where $L$ is a lower triangular matrix in $G$ and $U$ an upper triangular matrix in $G$. How many elements does $S$ have?

### 9
answer: 8
type: SA
topics: linear-algebra/matrices
difficulty: 3

Let $A$, $B$, and $C$ be matrices with real entries of sizes $40\times20$, $20\times30$, and $30\times40$ respectively. Given that the ranks of the matrices $AB$, $BC$, and $B$ are respectively 11, 12, and 15, what is the minimum possible rank of the matrix $ABC$?

### 10
answer: 1/32
type: SA
topics: ode/pde
difficulty: 3

Find $u(\pi/2,\,7\pi/4)$, where $u$ is the solution of $u_{tt}(x,t)=u_{xx}(x,t)$ for $x\in(0,\pi)$, $t>0$; $u(x,0)=\sin^{10}x$ and $u_t(x,0)=0$ for $x\in(0,\pi)$; $u(0,t)=u(\pi,t)=0$ for $t>0$.

## Part D

### 1
answer: T
topics: linear-algebra/vector-spaces
difficulty: 3

Let $v_1,\dots,v_6$ be six distinct vectors in a vector space. There are $\binom64=15$ distinct subsets consisting of precisely four of these vectors. Suppose that, out of these 15 subsets, only $\{v_1,v_2,v_3,v_4\}$ and $\{v_1,v_2,v_3,v_5\}$ are linearly independent, and the remaining 13 are linearly dependent. Then $v_6$ is the zero vector.

### 2
answer: T
topics: linear-algebra/vector-spaces
difficulty: 3

Let $v_1,\dots,v_6$ be six distinct vectors in a vector space. Suppose that, out of the 15 four-element subsets, only $\{v_1,v_2,v_3,v_4\}$ and $\{v_1,v_2,v_3,v_5\}$ are linearly independent, and the remaining 13 are linearly dependent. Then $v_4$ and $v_5$ are non-zero scalar multiples of each other.

### 3
answer: F
topics: complex-analysis/holomorphic
difficulty: 2

Let $f(z)$ be an arbitrary non-constant entire function. It is possible for $f(z)$ not to take any real value; in other words, the image of $f$ could be contained in $\mathbb{C}\setminus\mathbb{R}$.

### 4
answer: T
topics: complex-analysis/holomorphic
difficulty: 2

Let $f(z)$ be an arbitrary non-constant entire function. A complex number $z_0$ is called a local minimum of $f$ if $|f(z_0)|\le|f(z)|$ for all $z$ in some open set $U$ around $z_0$. If $z_0$ is a local minimum of $f$, then $f(z_0)=0$.

### 5
answer: T
topics: algebra/polynomials
difficulty: 3

Let $k=\mathbb{Z}/p\mathbb{Z}$ for a prime $p$. Any polynomial $f(x)$ over $k$ can be considered a $k$-valued function on $k$ by $\alpha\mapsto f(\alpha)$. Such a polynomial of degree $d$ is monic if its leading coefficient is 1. For any function $\varphi:k\to k$, and any integer $d\ge p$, there exists a monic polynomial $f(x)$ of degree $d$ such that $\varphi(\alpha)=f(\alpha)$ for all $\alpha\in k$.

### 6
answer: T
topics: algebra/polynomials
difficulty: 3

Let $k=\mathbb{Z}/p\mathbb{Z}$ for a prime $p$, and view polynomials over $k$ as functions $k\to k$. For any integer $d\ge1$ and any monic polynomial $f(x)$ of degree $d$, the number of polynomials $g(x)$ (not necessarily monic) of degree exactly $d$ such that $f(\alpha)=g(\alpha)$ for all $\alpha\in k$ is independent of $f(x)$ (the same for all monic $f$ of degree $d$).

### 7
answer: T
topics: topology/connectedness, algebra/polynomials
difficulty: 2

Let $p(x)=x^3+ax^2+bx+c$ be a cubic polynomial with real coefficients $a,b,c$, and define $D=\{(a,b,c)\in\mathbb{R}^3\mid p(x)\text{ factors into linear factors over }\mathbb{R}\}$. Then $D$ is connected (as a subset of $\mathbb{R}^3$).

### 8
answer: T
topics: algebra/polynomials
difficulty: 2

Let $p(x)=x^3+ax^2+bx+c$ be a cubic polynomial with real coefficients, and let $D=\{(a,b,c)\in\mathbb{R}^3\mid p(x)\text{ factors into linear factors over }\mathbb{R}\}$. For any $(a,b,c)\in D$, we have $a^2\ge3b$.

### 9
answer: T
topics: algebra/rings-fields, algebra/polynomials
difficulty: 3

Let $\mathbb{Q}[x]$ be the ring of polynomials with rational coefficients. Let $S$ be the sub-ring of $\mathbb{Q}[x]$ consisting of all polynomials $f(x)$ with the property that $f(\alpha)$ is an integer whenever $\alpha$ is an integer. Given a positive integer $n$, distinct integers $a_1,\dots,a_n$ and any integers $b_1,\dots,b_n$, there exists a polynomial $f(x)\in S$ such that $f(a_i)=b_i$ for all $1\le i\le n$.

### 10
answer: F
topics: algebra/rings-fields
difficulty: 3

Let $\mathbb{Q}[x]$ be the ring of polynomials with rational coefficients. Let $S$ be the sub-ring of $\mathbb{Q}[x]$ consisting of all polynomials $f(x)$ with the property that $f(\alpha)$ is an integer whenever $\alpha$ is an integer. The ring $S$ is finitely generated as a ring over the ring $\mathbb{Z}$ of integers.
