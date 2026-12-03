# Quaternions Encode Conjugate Pairs

<!-- SIDEBAR_TITLE: Quaternions Encode Conjugate Pairs -->

*A complete, unabridged package of the mathematical derivation, literature verification, and follow-on research conducted in this session on representing a complex-conjugate pair as a single quaternion vector.*

## Section 0 — Formal Assertion and Original Derivation

### Setting

Let $\mathbb{H} = \{q = q_0 + q_1\mathbf{i} + q_2\mathbf{j} + q_3\mathbf{k} : q_m \in \mathbb{R}\}$ be the quaternion algebra, with

$$\mathbf{i}^2=\mathbf{j}^2=\mathbf{k}^2=-1,\qquad \mathbf{ij}=\mathbf{k}=-\mathbf{ji},\quad \mathbf{jk}=\mathbf{i}=-\mathbf{kj},\quad \mathbf{ki}=\mathbf{j}=-\mathbf{ik}.$$

As a real vector space $\mathbb{H}\cong\mathbb{R}^4$ via $q\leftrightarrow(q_0,q_1,q_2,q_3)$. Write $q=\mathrm{Sc}(q)+\mathrm{Vec}(q)$ where $\mathrm{Sc}(q)=q_0$ and $\mathrm{Vec}(q)=q_1\mathbf i+q_2\mathbf j+q_3\mathbf k\in\mathrm{Im}\,\mathbb H\cong\mathbb R^3$.

**Quaternion conjugation:** $\bar q = q_0-q_1\mathbf i-q_2\mathbf j-q_3\mathbf k$, an $\mathbb{R}$-linear involutive anti-automorphism: $\overline{\overline q}=q$, $\overline{pq}=\bar q\,\bar p$. The **norm** is $N(q)=q\bar q = q_0^2+q_1^2+q_2^2+q_3^2\in\mathbb{R}_{\ge0}$ and the **trace** is $T(q)=q+\bar q=2q_0$.

A quaternion is **pure** if $q_0=0$. For a nonzero pure $q$, $q^2=-|{\rm Vec}(q)|^2$, a negative real.

### Lemma 1 — Every pure unit quaternion generates a copy of $\mathbb{C}$

Let $\mathbf u\in S^2\subset\mathrm{Im}\,\mathbb H$ be any unit pure quaternion ($\mathbf u^2=-1$). Define

$$\mathbb{C}_{\mathbf u} := \mathrm{span}_{\mathbb R}\{1,\mathbf u\} = \{a+b\mathbf u : a,b\in\mathbb R\}\subset\mathbb H.$$

**Claim:** $\mathbb{C}_{\mathbf u}$ is a commutative subalgebra of $\mathbb H$, and $\phi_{\mathbf u}:\mathbb C\to\mathbb C_{\mathbf u}$, $\phi_{\mathbf u}(a+bi)=a+b\mathbf u$, is a field isomorphism.

*Proof.* $\phi_{\mathbf u}$ is clearly an $\mathbb R$-linear bijection onto the 2-plane $\mathrm{span}\{1,\mathbf u\}$. For multiplicativity, since real scalars commute with everything, for $z_1=a_1+b_1i,\ z_2=a_2+b_2i$:

$$\phi_{\mathbf u}(z_1)\phi_{\mathbf u}(z_2)=(a_1+b_1\mathbf u)(a_2+b_2\mathbf u)=a_1a_2+(a_1b_2+a_2b_1)\mathbf u+b_1b_2\,\mathbf u^2.$$

Using $\mathbf u^2=-1$, this equals $(a_1a_2-b_1b_2)+(a_1b_2+a_2b_1)\mathbf u=\phi_{\mathbf u}(z_1z_2)$. Commutativity of $\mathbb C_{\mathbf u}$ follows from the same computation with $z_1,z_2$ swapped (symmetric in $a_i,b_i$). $\blacksquare$

This holds for **every** $\mathbf u\in S^2$ — there is a whole 2-sphere of distinct embedded copies of $\mathbb C$ inside $\mathbb H$, not just the "obvious" one $\mathbb C_{\mathbf i}=\{a+b\mathbf i\}$.

### Lemma 2 — Quaternion conjugation restricts to complex conjugation

**Claim:** For all $z\in\mathbb C$, $\overline{\phi_{\mathbf u}(z)}=\phi_{\mathbf u}(\bar z)$.

*Proof.* Directly from the definition of quaternion conjugation (flip the sign of the vector part) and $\mathbf u$ being pure:

$$\overline{a+b\mathbf u}=a-b\mathbf u=\phi_{\mathbf u}(a-bi)=\phi_{\mathbf u}(\bar z). \qquad\blacksquare$$

So quaternion conjugation is a **single, universal, embedding-independent operation** on $\mathbb H$ that, restricted to any $\mathbb C_{\mathbf u}$, acts exactly as complex conjugation.

### Theorem — A single quaternion vector represents the conjugate pair

Let $z=a+bi\in\mathbb C$, $b\ne0$, with conjugate pair $\{z,\bar z\}$. Choose **any** pure unit quaternion $\mathbf u\in S^2$ and define the quaternion vector

$$Q \;=\; a+b\,\mathbf u \;=\;(a,\,bu_1,\,bu_2,\,bu_3)\in\mathbb R^4.$$

Then:

1. **$Q$ is a single point of quaternion 4-space** (one vector, not a pair).
2. **Both members of the conjugate pair are recovered from $Q$ alone**, via the single universal involution $q\mapsto\bar q$:

$$\phi_{\mathbf u}^{-1}(Q)=z,\qquad \phi_{\mathbf u}^{-1}(\bar Q)=\bar z,$$

i.e. $\{z,\bar z\}=\phi_{\mathbf u}^{-1}\big(\{Q,\bar Q\}\big)$ — the conjugate pair **is** the orbit of $Q$ under quaternionic conjugation.

3. **$Q$ satisfies the identical real quadratic as $z,\bar z$.** Since $\mathbb C_{\mathbf u}$ is a commutative subalgebra, the usual factoring $x^2-(z+\bar z)x+z\bar z=(x-z)(x-\bar z)$ carries over verbatim:

$$Q^2-2aQ+(a^2+b^2)\mathbf 1=0,$$

which is exactly $x^2-2\operatorname{Re}(z)\,x+|z|^2=0$, the minimal polynomial over $\mathbb R$ whose roots are $z,\bar z$. So $Q$ is literally a quaternionic root of the same real polynomial that defines the pair.

4. **Invariant data matches exactly:**

$$T(Q)=Q+\bar Q=2a=z+\bar z,\qquad N(Q)=Q\bar Q=a^2+b^2=z\bar z=|z|^2.$$

Trace and norm — the two real invariants of the conjugate pair — are reproduced exactly by $Q$'s trace and norm as a quaternion, independent of which $\mathbf u$ was chosen.

*Proof of (1)–(4).* (1) is immediate from $Q\in\mathbb R^4$. (2): $\phi_{\mathbf u}$ is a ring isomorphism (Lemma 1) and commutes with conjugation (Lemma 2), so applying $\phi_{\mathbf u}^{-1}$ to $Q=\phi_{\mathbf u}(z)$ gives $z$, and to $\bar Q=\phi_{\mathbf u}(\bar z)$ gives $\bar z$. (3): apply $\phi_{\mathbf u}$ to the real identity $z^2-2az+(a^2+b^2)=0$; since $\phi_{\mathbf u}$ is a ring homomorphism fixing $\mathbb R$, it carries this identity into $\mathbb C_{\mathbf u}\subset\mathbb H$ unchanged in form. (4) is direct computation from $Q=a+b\mathbf u$, $\bar Q=a-b\mathbf u$, $\mathbf u^2=-1$. $\blacksquare$

### Proposition — Uniqueness up to rotational freedom

**Proposition.** The set of quaternions $Q\in\mathbb H$ satisfying $T(Q)=2a$ and $N(Q)=a^2+b^2$ (same trace/norm as $z$), for fixed $b\ne0$, is exactly

$$\{a+b\mathbf u:\mathbf u\in S^2\}\cong S^2,$$

a single orbit under conjugation by unit quaternions (i.e. under the double cover of $SO(3)$).

*Proof.* $T(Q)=2a\Rightarrow q_0=a$. $N(Q)=a^2+b^2\Rightarrow q_1^2+q_2^2+q_3^2=b^2$, i.e. $\mathrm{Vec}(Q)$ has norm $|b|$, so $\mathrm{Vec}(Q)=b\mathbf u$ for some $\mathbf u\in S^2$. Conversely every such $Q$ arises this way. Any two such $Q,Q'$ (axes $\mathbf u,\mathbf u'$) are related by $Q'=pQp^{-1}$ for a unit quaternion $p$ rotating $\mathbf u$ to $\mathbf u'$, since conjugation by unit quaternions acts on $\mathrm{Im}\,\mathbb H\cong\mathbb R^3$ exactly as the $SO(3)$ rotation it represents (standard quaternion-rotation correspondence), fixing the scalar part. $\blacksquare$

So the representation of a conjugate pair as a quaternion is **not unique as a 4-vector**, but is unique up to exactly the "extra" rotational degrees of freedom that $\mathbb H$ has beyond $\mathbb C$ (2 extra real dimensions $\leftrightarrow$ choice of axis $\mathbf u\in S^2$, a 2-parameter family). The embedding-independent invariants (trace, norm, minimal polynomial) are fixed and reproduce the conjugate pair's data exactly.

### Geometric corollary — connection to $SO(3)$ rotation eigenvalues

If in addition $a^2+b^2=1$ (unit case), write $a=\cos\tfrac\theta2,\ b=\sin\tfrac\theta2$. Then $Q=\cos\tfrac\theta2+\sin\tfrac\theta2\,\mathbf u$ is precisely the **unit quaternion representing a rotation by angle $\theta$ about axis $\mathbf u$** under the standard double cover $\mathrm{Spin}(3)\cong S^3\to SO(3)$. The corresponding rotation matrix $R\in SO(3)$, restricted to the 2-plane orthogonal to $\mathbf u$, has eigenvalues

$$e^{\pm i\theta}=\cos\theta\pm i\sin\theta,$$

exactly the conjugate pair $z=e^{i\theta},\bar z=e^{-i\theta}$ obtained by squaring the correspondence ($z = Q^2$ restricted to $\mathbb{C}_{\mathbf u}$ gives $\cos\theta + \sin\theta\,\mathbf u$, matching the half-angle law for the double cover). This recovers the classical fact that a 3D rotation's complex-conjugate eigenvalue pair in its rotation plane is encoded by a **single** unit quaternion — the general theorem above is the algebraic generalization of that geometric fact to arbitrary (non-unit) conjugate pairs.

### Summary of the assertion

$$z=a+bi,\ \bar z=a-bi \;\longleftrightarrow\; Q=a+b\mathbf u\in\mathbb H\ (\mathbf u\in S^2\text{ arbitrary}),\qquad \{z,\bar z\}=\phi_{\mathbf u}^{-1}\{Q,\bar Q\}.$$

A single quaternionic 4-vector $Q$, together with the universal involution $q\mapsto\bar q$, fully encodes the conjugate pair: its real part reproduces $\operatorname{Re}(z)$, its vector-part magnitude reproduces $|\operatorname{Im}(z)|$, it satisfies the pair's exact minimal polynomial, and the pair itself is recovered as the two-element conjugation orbit $\{Q,\bar Q\}$ — with the extra 2 real dimensions of $\mathbb H$ over $\mathbb C$ accounting for exactly the rotational (axis-choice) freedom in that representation.

### Motivation

The motivating belief behind this representation is that the conventional treatment of a complex-conjugate pair as two separately-named numbers is a representational ambiguity rather than a mathematical necessity: the pair is not actually two independent pieces of data, but one piece of data (the point $a+bi$, or equally $a-bi$) together with one fixed, context-free rule for producing the other member. Quaternion 4-dimensional space provides a setting where this can be made literal: a single four-real-dimensional vector $Q$, together with the single universal involution of quaternion conjugation, determines both members of the pair as $\{Q,\bar Q\}$ — the same vector, viewed before and after one fixed flip. The claim argued throughout this document is that this is a more faithful representation of what a conjugate pair actually is: one determinate object plus one operation, not two objects that happen to agree on a relationship.

## The Complex Numbers as Subfields of the Quaternions: Research Findings

### Objective

This note establishes, with authoritative sources, the standard mathematical fact that the
quaternion algebra $\mathbb{H}$ contains copies of the complex numbers $\mathbb{C}$ as 2-dimensional real
subalgebras span{1, u}, where u is any **pure (purely imaginary) unit quaternion** satisfying
$u^{2}$ = −1 — and that this holds for *every* such u, not merely for the three standard basis
elements i, j, k. It also documents the standard terminology used for this phenomenon.

### 1. $\mathbb{C}$ Embeds as a Subfield/Subalgebra of $\mathbb{H}$

#### 1.1 The canonical case: $\mathbb{H}$ contains $\mathbb{C}_i$, $\mathbb{C}_j$, $\mathbb{C}_k$

ProofWiki gives a fully worked, citation-grade proof that each of the three "coordinate planes"
spanned by {1, i}, {1, j}, {1, k} inside $\mathbb{H}$ is a subfield isomorphic to $\mathbb{C}$. The theorem is stated
precisely as:

> "The field of complex numbers ($\mathbb{C}$, +, $\times$) is isomorphic to the subfields of the quaternions
> ($\mathbb{H}$, +, $\times$) whose underlying subsets are: H_i = {a·1 + b·i $\in$ $\mathbb{H}$}, H_j = {a·1 + c·j $\in$ $\mathbb{H}$},
> H_k = {a·1 + d·k $\in$ $\mathbb{H}$}."
[^1]

The proof explicitly constructs the ring isomorphisms $\phi_i$, $\phi_j$, $\phi_k$ (e.g. $\phi_i$(a·1 + b·i) = a + bi)
and verifies they are bijective ring homomorphisms (i.e., field isomorphisms) by checking both
additive and multiplicative structure is preserved — the standard rigorous demonstration that
these 2-dimensional real subspaces are genuine subfields of $\mathbb{H}$ isomorphic to $\mathbb{C}$
[^1].

#### 1.2 Wikipedia confirms the general algebraic setting

Wikipedia's "Quaternion" article frames this within the broader structural fact (Frobenius'
theorem) that $\mathbb{H}$ is one of only two finite-dimensional associative division rings over $\mathbb{R}$
containing $\mathbb{R}$ as a proper subring, the complex numbers being the other:

> "According to the Frobenius theorem, the algebra $\mathbb{H}$ is one of only two finite-dimensional
> division rings containing a proper subring isomorphic to the real numbers; the other being
> the complex numbers."
[^2]

It also notes explicitly that although $\mathbb{H}$ as a whole is not a field (multiplication is
non-commutative), its 2-dimensional real subspaces spanned by 1 and a square root of −1 behave
exactly like $\mathbb{C}$.

#### 1.3 Stack Exchange discussion confirms the embedding and the general construction

A Math Stack Exchange thread confirms directly that restricting the quaternions to the subset
with the "j" and "k" coefficients set to zero yields a structure isomorphic to the complex
numbers:

> "If you restrict this set by setting a_j = a_k = 0 then you are left with something isomorphic
> to the complex numbers."
[^3]

### 2. The Embedding Holds for ANY Pure Unit Quaternion — a 2-Sphere of Copies of $\mathbb{C}$

#### 2.1 The key algebraic fact: infinitely many square roots of −1 in $\mathbb{H}$

Wikipedia's quaternion article states the crucial fact driving the whole phenomenon — that the
equation $z^{2}$ + 1 = 0 has far more solutions in $\mathbb{H}$ than in $\mathbb{C}$, and that these solutions sweep out a
2-sphere:

> "This non-commutativity has some unexpected consequences, among them that a polynomial
> equation over the quaternions can have more distinct solutions than the degree of the
> polynomial. For example, the equation z² + 1 = 0, has infinitely many quaternion solutions,
> which are the quaternions z = bi + cj + dk such that b² + c² + d² = 1. Thus these imaginary
> units form a unit sphere in the three-dimensional space of quaternion vectors."
[^2]

This is exactly the 2-sphere $S^2$ of pure unit quaternions (traditionally the set
S = {q ∈ H : q is purely imaginary, |q| = 1}) referenced in the objective: every point on it
is a square root of −1.

#### 2.2 Any pure unit quaternion generates a copy of $\mathbb{C}$ — explicit statement

A Quora answer on whether $\mathbb{C}$ is a subset of $\mathbb{H}$ states the general construction explicitly, for an
arbitrary pure unit quaternion q (not just i, j, or k):

> "So if we take any pure quaternion with |q| = 1 we have q² = −1, so q is a square root of −1.
> We can set R(q) = {x + yq : x, y ∈ R} and easily see that it is a subfield of H and isomorphic
> to C."
[^4]

This is precisely the general case the research objective asks about: span{1, u} for *any* pure
unit quaternion u with u² = −1, generalizing the i-, j-, k-specific ProofWiki statement to the
entire sphere of imaginary units.

#### 2.3 The "slice" formalism in quaternionic analysis: rigorous treatment of the whole S²-family

The modern theory of **slice regular (slice hyperholomorphic) functions**, developed by Gentili
and Struppa and used throughout quaternionic analysis, is built explicitly on this fact and
gives it precise, citable mathematical language. A paper on quaternionic Fock spaces states the
construction cleanly:

> "The set S = {q ∈ H : q = x₁i + x₂j + x₃k and x₁² + x₂² + x₃² = 1} denotes the two-dimensional
> unit sphere of purely imaginary quaternions. Any element I ∈ S is such that I² = −1. This
> implies that the elements of S are imaginary units. The quaternion is considered as the union
> of complex plane ℂ_I = R + RI (also called slices), each one is identified by an imaginary
> unit I ∈ S."
[^5]

This shows explicitly that:
- The pure unit quaternions form the 2-sphere $S^2$ (denoted S), confirming point (2) of the
  objective.
- Every I ∈ S satisfies I² = −1 (so every pure unit quaternion is a square root of −1).
- For every such I, the 2-dimensional real subalgebra ℂ_I = R + RI = span{1, I} is called a
  "slice" and is identified with (isomorphic to) the ordinary complex plane C.
- The whole algebra $\mathbb{H}$ is the union ⋃_{I∈S} ℂ_I of all these complex slices — i.e. there is a
  full 2-sphere's worth of embedded copies of $\mathbb{C}$, not just the three coordinate ones (i, j, k).

#### 2.4 Foundational papers in slice regular function theory

Multiple arXiv papers on this subject corroborate that slice-regular (quaternionic) function
theory is specifically built around arbitrary elements of this sphere of imaginary units, with
i, j, k being merely three particular (orthogonal) choices among infinitely many:

> "The theory of slice regular functions is an extension of the theory of one complex variable
> to quaternions, which is initiated by Gentili and Struppa."
[^6]

Another paper on quaternionic manifolds states the decomposition of $\mathbb{H}$ into complex slices
indexed by the sphere explicitly, using the notation L_I = R + RI:

> "where each L_I = R + RI is isomorphic to the complex plane C."
[^7]

And a differential-geometry application paper notes that this slice decomposition underlies the
classification of orthogonal complex structures on domains of $\mathbb{R}^4$:

> "Slice regular functions play a fundamental role in surprising applications: one of them
> appears in differential geometry, where slice regular functions can be used for the
> classification of Orthogonal Complex Structures in certain subdomains of the space of
> quaternions."
[^8]

This connects the algebraic fact (every pure unit quaternion u gives a subfield span{1,u} ≅ C)
to its geometric meaning: each such embedding corresponds to an orthogonal complex structure on
$\mathbb{R}^4$ ≅ $\mathbb{H}$, and the 2-sphere of choices of u parametrizes the family of such structures.

#### 2.5 Related "Hardy space" literature: three complex subfields explicitly named

A hypercomplex-mathematics reference from Stanford's SEP group states the i/j/k case plainly as
the standard illustrative instance of the general phenomenon:

> "Quaternions contain three complex subfields and, correspondingly, three phases that are the
> projections onto the i, j, or k-complex plane."
[^9]

While this source frames the point in terms of the three standard basis vectors, it is explicitly
a special case of the general sphere-indexed family documented in §2.3–2.4 above (i, j, k are
simply three mutually orthogonal points on the 2-sphere S of pure unit quaternions).

### 3. Standard Terminology

The research surfaced several pieces of standard, citable terminology for this phenomenon:

- **"Subfield of the quaternions isomorphic to C"** — the term used by ProofWiki and by the
  Stack Exchange/Quora discussions for the 2-dimensional real subalgebras span{1, i}, span{1, j},
  span{1, k}, and more generally span{1, u} for pure unit u
  [^1].
- **"Slice" / "complex slice" (ℂ_I = R + RI)** — the standard term in the quaternionic/slice
  regular function theory literature (Gentili–Struppa school) for the subfield generated by a
  particular imaginary unit I ∈ S
  [^5].
- **"Maximal subfield"** — the algebraic/number-theoretic term (used for general quaternion
  division algebras over a field K, not only H over R) for a subfield F ⊆ D of a quaternion
  algebra D that cannot be further enlarged; for H over R, each ℂ_u = span{1,u} is maximal
  because H has dimension 4 over R and any commutative subfield properly containing a non-real
  element already has R-dimension 2, the largest possible before commutativity fails
  [^10].
- **"Orthogonal complex structure"** — the differential-geometric counterpart term: choosing a
  pure unit quaternion u (equivalently a point of $S^2$) to define multiplication by u on the
  tangent space is the same data as choosing a complex structure on $\mathbb{R}^4$ compatible with the
  quaternionic structure
  [^8].
- **Quora's precise algebraic framing** — "subalgebra" is used as the precise term for the
  general embedding relationship in the Cayley–Dickson tower C ⊂ H ⊂ O ⊂ sedenions:

  > "The proper term for the embedding relationship of the complex numbers into the quaternions,
  > into the octonions, into the sedenions, and so on ad infinitum, is subalgebra."
  [^11]

### Summary

- **C embeds in H.** For any pure (purely imaginary) unit quaternion u (u² = −1), the
  2-dimensional real span span{1, u} = {a + bu : a, b ∈ R} is a subfield of H isomorphic to the
  field of complex numbers, via the map a + bu ↦ a + bi. ProofWiki gives a full, rigorous proof
  of this for the three standard cases u = i, j, k [^1].
- **This is not special to i, j, k — it holds for every point of a 2-sphere of choices.** The
  equation z² = −1 has infinitely many quaternion solutions, namely exactly the unit vectors in
  the 3-dimensional space of pure quaternions — i.e., the standard 2-sphere $S^2$ ⊂ R³ ≅ Im(H)
  [^2]. For every such solution I,
  span{1, I} is a subfield of H isomorphic to C [^4].
- **This family of embeddings is formalized rigorously in the theory of slice regular
  (slice-hyperholomorphic) quaternionic functions**, originated by Gentili and Struppa, where
  each copy of C is called a **"slice"** ℂ_I = R + RI, indexed by I ranging over the sphere S of
  imaginary units, and H itself decomposes as the union ⋃_{I∈S} ℂ_I
  [^5].
- **Standard terminology** for these objects includes: *subfield of H isomorphic to C*,
  *complex slice / slice*, *maximal subfield* (in the general quaternion-algebra sense), and
  *orthogonal complex structure* (in the differential-geometric interpretation on $\mathbb{R}^4$). The
  embedding relationship itself, viewed inside the Cayley–Dickson tower C ⊂ H ⊂ O ⊂ sedenions,
  is called a *subalgebra* embedding
  [^11].
- **Underlying structural fact.** Frobenius' theorem places H and C side by side as the only two
  finite-dimensional associative division rings over R properly containing R, which is the deep
  reason every pure unit quaternion generates its own internal copy of C inside H
  [^2].

## Does Quaternion Conjugation Restrict to Ordinary Complex Conjugation on Every Embedded Subfield ℂ_u?

### Research Question

For a unit pure imaginary quaternion u (i.e. u ∈ H with u² = −1), the set
ℂ_u = {a + bu : a, b ∈ R} is a subfield of the quaternions H isomorphic to the ordinary complex numbers C. The question investigated here: is it an established mathematical fact — stated explicitly or straightforwardly derivable from standard definitions — that the standard quaternion conjugation involution q ↦ q̄ (flipping the sign of the vector/imaginary part) restricts on any such ℂ_u to exactly ordinary complex conjugation, a + bu ↦ a − bu? A secondary goal is to check whether this fact is discussed in the literature using language like "universal" or "basis-independent" to describe quaternion conjugation across all such embeddings.

### 1. The Standard Definition of Quaternion Conjugation

Standard treatments define a quaternion as q = x₀ + x₁i + x₂j + x₃k with x₀,…,x₃∈R and basis elements 1,i,j,k satisfying i²=j²=k²=ijk=−1 [^2]. The conjugate is defined directly from this coordinate representation as flipping the sign of every imaginary component:

q̄ = x₀ − x₁i − x₂j − x₃k

This exact definition — "the conjugate of such a q is defined as q̄ = x0 − x1 i − x2 j − x3 k" — appears explicitly, along with the real/imaginary-part decomposition Re(q)=x0, Im(q) = x1 i+x2 j+x3 k, in Caterina Stoppato's paper on slice regular function theory, a standard reference restating the textbook definition of the quaternion algebra before developing its function theory [^12].

Because conjugation is defined purely as "fix the real part, negate the imaginary part" in the basis-free decomposition q = Re(q) + Im(q), the restriction of this map to any subset of the form {a + bu} (where a∈R is the real part and bu is the imaginary part) is immediate and forced by the definition itself: a+bu ↦ a − bu. This is not an additional theorem to be proved — it follows directly from how conjugation is defined on all of H.

### 2. Every ℂ_u Is a Genuine Embedded Copy of C Inside H

Standard sources confirm that for **any** unit vector (pure imaginary unit quaternion) u, the real span {a+bu} is a full subfield of H isomorphic to C, and that H is "full of" such copies.

A Math StackExchange answer, addressing exactly this embedding question, states the general geometric fact plainly: "Any plane through the origin within the quaternions is algebraically isomorphic to the complex numbers, which in turn may be thought of as a representation of the two dimensional rotations" [^13]. The same thread also states directly: "The ring of quaternions (it is not a field) contains infinitely many subrings that are fields and are isomorphic to the field of complex numbers," and "The field of complex numbers is isomorphic to a subfield of the division ring of the quaternions" [^13].

Wikipedia's quaternion article invokes the Frobenius theorem to state the underlying structural fact that makes these embeddings exist and be unique up to this form: "the algebra H is one of only two finite-dimensional division rings containing a proper subring isomorphic to the real numbers; the other being the complex numbers," noting that both H and C are "Euclidean Hurwitz algebras" [^2].

#### The rigorous formalization: "slices" L_I in quaternionic analysis literature

The clearest, most explicit and most rigorous treatment of exactly this embedding appears in the theory of **slice regular functions** of a quaternionic variable, founded by Gentili and Struppa and developed extensively since. In this literature, for every I in the 2-sphere of imaginary units S = {q ∈ H : q² = −1} (exactly the "u" in the research question), one defines

L_I = R + IR

and this is explicitly treated and used as "the complex plane through 1 and I," notationally identified with C. Stoppato's paper on slice regular functions defines the domain restricted to a slice as Ω_I = Ω ∩ L_I, and a "slice domain" is one where "for all I ∈ S, Ω_I = Ω ∩ L_I is a domain in L_I ≃ C" [^12]. The paper further works explicitly with complex coordinates induced on such a slice, writing "H=(R+IR)+(R+IR)J can be identified with C², setting z1 = x0+Ix1, ..., z̄1 = x0 − Ix1," directly showing that within the slice L_I, the quaternion conjugate of z1 = x0 + Ix1 is treated as and computed to be z̄1 = x0 − Ix1 — exactly ordinary complex conjugation within that plane [^12].

This slice-based theory is the subject of a large, well-established arXiv/journal literature. Related papers using the same L_I ≅ C formalism and applying quaternionic conjugation restricted to such slices include "S-regular functions which preserve a complex slice" [^14] and "Slice-Polynomial Functions and Twistor Geometry of Ruled Surfaces," which explicitly notes that such functions are "slice regular functions defined over the quaternions, outside the real axis, whose restriction to any complex half-plane is a polynomial" [^15]

Extension/representation-formula results in this theory routinely use q̄1, q̄2 (quaternion conjugates of points lying in a slice L_I) interchangeably with the ordinary complex conjugates those points would have as elements of L_I ≅ C: "the value of a slice regular function f at a point q = x+yI can be recovered by the values of f at the points q+yJ and q+yK for any choice of imaginary units I, J, K" [^16]

### 3. Direct Confirmation That the Restriction Equals Ordinary Complex Conjugation

Combining the two facts above (standard definition of q̄; and the slice/plane ℂ_u = R+uR as a genuine subfield isomorphic to C) gives the claim directly, and this is exactly how quaternionic-analysis literature treats it. In the quaternion algebra H = C×C construction (Cayley–Dickson doubling), a Math StackExchange answer shows the embedding z ↦ (z,0) and defines the quaternion product using the complex conjugate "*" explicitly as the mechanism carrying over from the complex layer: "the multiplication is defined as (z,t)(z',t') := (zz'−t*t', z*t'+tz'), where * means conjugation" [^17]. In this doubling construction, when a quaternion lies entirely in the first (t=0) complex factor — i.e., it lies in the embedded copy of C — its quaternionic conjugate coincides exactly with its ordinary complex conjugate z*, because the construction is built so the doubling conjugation restricted to the original algebra reduces to the original algebra's own conjugation (this is the general property of the Cayley–Dickson "conjugate construction," described generally as: "The crux of this construction is the 'conjugate' of an element, whose product with the element is the square of the norm of the element" [^18]).

Further, explicit discussion of quaternion conjugation as a map that specializes to ordinary complex conjugation when restricted to the embedded complex subfield is present in work explicitly studying "mappings of conjugation of quaternion algebra." That paper frames quaternion conjugation and ordinary complex conjugation side by side as the natural generalization/restriction pair, noting for instance "is conjugation of complex field. The identity map is linear homomorphism. Conjugation is antilinear homomorphism" when discussing how complex conjugation sits inside the broader quaternionic conjugation mapping structure [^19], and separately states the dimension mismatch that must be reconciled when expanding quaternion-linear maps in terms of complex-linear/antilinear pieces: "The dimension of complex field equals 2, however the dimension of quaternion algebra equals 4" [^20]. The companion "Quaternion Rhapsody" paper makes the same comparison, observing that "conjugation of complex number is linear over real field, however it is not linear map over complex field" — again treating complex conjugation as a special, structurally compatible case that quaternion conjugation generalizes [^21].

### 4. Is This Called "Universal" or "Basis-Independent" in the Literature?

The specific terms "universal" or "basis-independent" applied directly to describe quaternion conjugation's behavior across all ℂ_u embeddings did **not** turn up as an established, commonly-used label in the sources found. Searches for "basis-independent" or "coordinate-free" combined with quaternion conjugation returned general discussions of basis-independence in linear algebra and differential geometry, not a specific established terminology applied to quaternion conjugation's restriction property [^22] and [^23]

However, the underlying *property* that the research question gestures at — that quaternion conjugation is defined in a way that does not privilege any particular choice of imaginary unit i,j,k and instead treats Re(q) and Im(q) intrinsically — is implicit in every rigorous formulation found. The slice-regular-function literature is the clearest instantiation of this idea: it is built entirely on the premise that **for every** I ∈ S (every unit imaginary quaternion, i.e. every choice of u), the restriction to L_I = R+IR behaves uniformly like the complex plane, with no preferred choice of I singled out — the whole theory is quantified "for all I ∈ S" [^12]. This is conceptually the same as saying the construction (and conjugation's action on it) is "universal" across all such embeddings, even though that exact adjective was not found attached to conjugation in the sources retrieved. One StackExchange commenter captures the general real-algebra perspective on this uniformity without quite using "universal": "H is a non-commutative R-algebra with defining relations j²=−1, zj=jz̄, z∈C so it is not a C-algebra. In this sense it extends R, not C" [^13] — note here the identity zj = jz̄ for z ∈ C (embedded as a subfield), which already shows ordinary complex conjugation z̄ appearing as exactly the quaternion-algebraic operation that controls how an embedded complex number interacts with the orthogonal unit j, consistent with the restriction claim.

### 5. Related but Distinct Caveat Found in the Literature

It is worth flagging one nuance search results surfaced, to avoid overstating the claim: quaternionic-analysis sources are careful to distinguish the ordinary ("classical") quaternion conjugation q ↦ q̄ (which indeed restricts to ordinary complex conjugation on each slice, as shown above) from other, different auxiliary notions used in the theory of quaternionic functions, such as the "spherical derivative" operator which involves f(q0) − f(q̄0) rather than conjugating the variable itself [^12], and the general "quaternion involutions" literature notes that ordinary conjugation is just one of several self-inverse maps on H: "Quaternion conjugation is an obvious involution, but it is not the only quaternion involution" [^24] — reinforcing that the specific map in the research question (the "standard" one, flipping the vector part) is one well-defined, canonical choice, distinguished from other involutions that would not have the same restriction property.

### Summary

- **The core claim is an established and essentially definitional fact**, not merely a derived theorem requiring separate proof. Standard quaternion conjugation is defined as q̄ = Re(q) − Im(q) in basis-free terms (equivalently x0 − x1i − x2j − x3k in coordinates) [^12]. Since any ℂ_u = {a+bu} decomposes an element with real part a and imaginary part bu, applying this definition immediately yields a+bu ↦ a−bu — exactly ordinary complex conjugation on ℂ_u.

- **Every ℂ_u for a unit imaginary quaternion u is a genuine subfield of H isomorphic to C.** This is confirmed by multiple sources: the general statement that "any plane through the origin within the quaternions is algebraically isomorphic to the complex numbers" [^13], the Frobenius theorem fact cited by Wikipedia that H and C are the only finite-dimensional division rings properly extending R [^2], and the formal "slice" L_I = R+IR ≅ C construction central to the entire theory of slice regular quaternionic functions, defined "for all I ∈ S" with no privileged choice of I [^12].

- **The restriction property is implicitly used, computed with, and relied upon throughout the slice-regular-function literature**, where quaternionic conjugates of points within a slice are manipulated exactly as their ordinary complex conjugates would be (e.g., the explicit identification z1 = x0+Ix1, z̄1 = x0 − Ix1 within the induced complex coordinates of a slice) [^12].

- **No source found uses the exact words "universal" or "basis-independent" to describe this specific restriction property of quaternion conjugation.** Those terms are used elsewhere in mathematics for basis-independent/coordinate-free definitions of operators generally, but not attached specifically to quaternion conjugation in the sources retrieved. The *substance* of a "universal, basis-independent" claim is nonetheless present implicitly: the whole slice-regular-function formalism is built on quantifying "for every unit imaginary I" with no privileged direction, which is conceptually the same idea even though that specific adjective was not found in print attached to conjugation.

- **One nuance**: the broader "quaternion involutions" literature notes that classical conjugation is only one of several self-inverse (involution) maps on H — "Quaternion conjugation is an obvious involution, but it is not the only quaternion involution" [^24] — so the restriction-to-ordinary-complex-conjugation property specifically concerns the one standard conjugation defined by negating the full vector part, not any arbitrary involution on H.

## The Quaternion–Rotation Eigenvalue Correspondence: Unit Quaternions and the Complex-Conjugate Pair e^(±iθ)

### Research Objective

This research investigates the well-established mathematical connection between unit quaternions representing SO(3) rotations and the complex-conjugate eigenvalue pair e^(±iθ) of the corresponding 3×3 rotation matrix, mediated by the Spin(3) = SU(2) double cover of SO(3). The goal is to confirm this is standard textbook/paper material, verify the "half-angle" convention q = cos(θ/2) + sin(θ/2)u maps exactly onto the eigenvalue pair e^(±iθ) in the rotation plane, and check whether any source frames this explicitly as "a quaternion represents a complex-conjugate pair as a single vector."

### 1. The Standard Eigenvalue Structure of SO(3) Rotation Matrices

It is classical and well documented that every rotation matrix R ∈ SO(3) has a real eigenvalue of +1 (whose eigenvector is the rotation axis) together with a complex-conjugate pair of eigenvalues e^(+iθ) and e^(−iθ), where θ is the rotation angle. This is treated as elementary linear algebra across many sources.

- A widely cited explanation states plainly: "The complex eigenvalues of a Rotation matrix are e^{−iθ} and e^{iθ}. Corresponding to these we get complex eigenvectors." [^25]

- A detailed worked proof shows the mechanism directly: starting from orthogonality ($UU^t = U^tU = 1$), any eigenvalue has modulus 1, and if Ux = λx then also Ux̄ = λ̄x̄, so non-real eigenvalues necessarily come in conjugate pairs; in 3D exactly one eigenvalue must be real (±1), and restricting U to the orthogonal complement plane of the real eigenvector yields the 2×2 block with eigenvalues e^(iθ), e^(−iθ). [^26]

- The same structural fact — that non-real eigenvalues of a real matrix must occur in conjugate pairs, and for an orthogonal/rotation matrix these pairs lie exactly on the unit circle — is reiterated generally: "The complex (non-real) eigenvalues of a real matrix must come in conjugate pairs." [^27]

- A summary article frames the full 3D picture succinctly: a 3D rotation matrix's eigenvalues include 1 (the fixed rotation axis) plus a complex conjugate pair e^{iθ}, e^{−iθ}, which confirms the matrix's orthogonal structure and directly parallels the 2D case via Euler's formula. [^28]

- Even the simplest 2×2 planar case is used as the canonical illustration: "The rotation matrix [[cosθ, sinθ],[−sinθ, cosθ]] has complex eigenvalues {e^{±iθ}} corresponding to eigenvectors (1, i) and (1, −i)," with the real 3D axis eigenvector interpreted as the rotation axis, and the complex pair governing the orthogonal rotating plane. [^29]

### 2. The Unit Quaternion Encoding q = cos(θ/2) + sin(θ/2)u

The standard axis–angle quaternion parameterization — using *half* the rotation angle — is documented consistently across encyclopedic, academic, and software-reference sources as the canonical way to represent an SO(3) rotation.

- Wikipedia's dedicated article states the general construction directly: "A spatial rotation in the amount of θ radians about a fixed unit axis u... is given by the quaternion q = cos(θ/2) + sin(θ/2)u," and goes on to derive the full conjugation formula p' = qpq⁻¹ for rotating vectors, as well as the standard quaternion-to-rotation-matrix conversion. [^30]

- The same article explicitly connects the half-angle convention to the double-cover (2:1) map onto rotation matrices: a quaternion q and its negative −q yield the same rotation matrix because "the conjugation is quadratic in q, so the sign of q cancels, and does not affect the result," directly citing the "2:1 mapping of SU(2) to SO(3))." [^30]

- A Julia scientific-computing documentation page states the identical formula used in computational rotation libraries: "A θ rotation around a unit vector v = (vx, vy, vz) can be obtained as q = cos(θ/2) + sin(θ/2)(ivx + jvy + kvz)," confirming this is the standard operational convention, not merely a textbook abstraction. [^31]

- A TU Berlin lecture note on quaternions and the exponential map derives the same relation from the Lie-theoretic exponential map of SO(3): for rotation angle θ ∈ R and normalized axis $\hat{w}$, "q = exp(w) = (cos(θ/2), sin(θ/2) $\hat{w}$)," explicitly noting this is the quaternion analogue of e^{iα} parameterizing SO(2) via S¹. [^32]

- A math.stackexchange answer states the quaternion formula with explicit emphasis that this half-angle quaternion *is* the standard mapping onto the rotation matrix: "q(θ, n) = (cos(θ/2), n sin(θ/2)) produces the standard rotation matrix R(θ, n) for a rotation by θ in the plane perpendicular to n," and further notes the quaternion range 0 ≤ θ < 4π double-covers the rotation range 0 ≤ θ < 2π, which is exactly the Spin(3)/SO(3) double-cover structure. [^33]

### 3. The Lie-Theoretic / Textbook Framing via Stillwell's *Naive Lie Theory*

The most directly relevant textbook source located is John Stillwell's *Naive Lie Theory*, a standard introductory Lie theory text, which proves exactly the half-angle doubling relation between the quaternion parameter and the rotation angle, in the same conjugation-based formalism used to connect to eigenvalues.

- As documented in discussion of §1.5 of Stillwell's book: "the rotation by quaternion t = cos(θ) + u·sin(θ) is defined as conjugation by t: q ↦ t⁻¹qt and is said to rotate the set of pure imaginary quaternions Ri + Rj + Rk by angle 2θ." This is precisely the mechanism — doubling of the quaternion's internal angle parameter under the two-sided conjugation action — that produces the θ (not θ/2) appearing in the rotation matrix's eigenvalues e^{±iθ}. [^34]

- A second independent discussion of the same theorem confirms this reading of Stillwell's development: "John Stillwell proves the theorem that conjugation by cos θ + u sin θ, where u is a purely imaginary unit quaternion, results in a rotation of the purely imaginary quaternions by 2θ about u." [^35]

- A further Stillwell-focused discussion emphasizes that Stillwell treats a unit quaternion exactly as a complex-plane-like object with a real part and an imaginary part lying in Ri + Rj + Rk, writable as t = cos θ + u sin θ — directly the "quaternion as encoded angle" viewpoint from which the doubling to the rotation-matrix eigenvalues follows. [^36]

### 4. Spin(3) = SU(2) as the Double Cover of SO(3)

The identification of unit quaternions with SU(2), and of this group as the double cover Spin(3) of SO(3), is itself standard material in Lie theory, physics, and robotics references, and is the structural reason the quaternion's half-angle θ/2 becomes the full angle θ in the rotation matrix's eigenvalues.

- An undergraduate-level derivation states the core relationship directly: "One of the most interesting properties of SU(2) is its aforementioned relationship to SO(3), namely that the two are locally isomorphic... This manifests itself as an isomorphism of their Lie algebras," establishing the 2-to-1 covering homomorphism from SU(2) onto SO(3). [^37]

- A robotics/control-oriented discussion of attitude representation states the practical consequence of the double cover for quaternions directly: "Quaternions do not have singularities but, as the three-sphere double-covers the special orthogonal group, one attitude may be represented by two antipodal points on the three-sphere." [^38]

- A conceptual (non-technical) explanation of Spin(3) frames the double cover in group-theoretic terms matching the formal definition: "As for Spin(3), the theory of covering spaces tells us that SO(3) has what's called a double cover. That is, there exists a unique connected group with a map to SO(3) such that the map sends exactly two elements of the group to each rotation in SO(3). This group... is called Spin(3) by definition." [^39]

- A discussion thread on the relationship between these groups and unit quaternions confirms the three-way identification used throughout the literature: "SU(2) is isomorphic to the unit quaternions which are in turn a double cover of SO(3)." [^40]

- A quaternion-kinematics reference used in error-state Kalman filtering for robotics/navigation reinforces the structural analogy between unit complex numbers encoding 2D rotation and unit quaternions encoding 3D rotation, which is the generalization underlying why quaternion angle parameters relate to rotation-matrix eigenvalue angles: "regular complex numbers of unit length can encode rotations in the 2D plane (with one complex product)... 'extended complex numbers' or quaternions of unit length encode rotations in the 3D space (with a double quaternion product)." [^41]

### 5. Why the Half-Angle Produces the Eigenvalue Pair e^(±iθ): The Doubling Mechanism

The consistent explanation across sources for *why* the quaternion carries θ/2 while the rotation matrix eigenvalues carry the full θ is the two-sided (sandwich) conjugation action p ↦ qpq⁻¹, which applies the rotation "twice" — once from each side — so the half-angles combine additively into the full angle.

- A widely referenced explanation puts this plainly: "The actual rotation is defined by the map x ↦ qxq*. You get a θ/2 from q on the left, and another θ/2 from q* on the right, which adds up to a θ," and further notes the alternative would make a π rotation about any axis indistinguishable, which would break the parameterization. [^42]

- Stillwell's theorem (above) proves this doubling explicitly in the Lie-theory framing: conjugation by t = cos θ + u sin θ rotates the pure-imaginary quaternions by angle 2θ — i.e., if the quaternion parameter angle is written as θ/2 instead, the resulting rotation angle, and hence the rotation matrix's eigenvalue angle, is exactly θ. [^34]

- The Wikipedia article's worked rotation-identity derivation proves the same mechanism algebraically: expanding qpq⁻¹ for p decomposed into components parallel and perpendicular to the rotation axis, and applying "the trigonometric pythagorean and double-angle identities," yields exactly the rotation-by-θ formula (Rodrigues' rotation formula) from the quaternion's θ/2 parameters — the double-angle identities being the precise mathematical step that converts the quaternion's half-angle into the matrix's full rotation angle. [^30]

### 6. The "Single Vector Encoding a Conjugate Pair" Framing

No source found in this research frames the fact *verbatim* as "a quaternion represents a complex-conjugate pair as a single vector." The closest explicit treatments are of two kinds:

1. **Axis–angle as a single-vector encoding.** Multiple sources describe the quaternion (or related axis-angle/Rodrigues vector) as a single compact object encoding what the 2D complex-eigenvalue picture would otherwise require a conjugate pair of complex numbers (or equivalently a 2×2 rotation block) to express. For instance, the axis-angle/Rodrigues mapping is explicitly described as "a method that represents 3D rotations using an axis–angle pair encoded as a single vector." [^43]

2. **Quaternion as a 3D generalization of a unit complex number.** The TU Berlin lecture note and the error-state Kalman filter reference both frame the unit quaternion explicitly as playing the role that a single unit complex number e^{iα} plays for SO(2) — i.e., one algebraic object standing in for the oscillatory/rotational (conjugate-pair) structure that in the plane is captured by e^{±iα} — generalized to three dimensions. [^32]; [^41]

No textbook or paper located states the "complex-conjugate pair as a single vector" idea in those exact terms; this appears to be a useful *interpretive* description of the mathematics rather than a standard, verbatim phrase used in the literature. The literature instead consistently presents the relationship through: (a) the eigenvalue decomposition of the 3×3 rotation matrix showing a real eigenvalue 1 plus the conjugate pair e^{±iθ}, and (b) the separate, well-established quaternion axis–angle formula q = cos(θ/2) + u sin(θ/2), connected via the double-angle/double-cover mechanism in (5) above. The two facts are both classical and well documented, and their connection (that θ in the quaternion's half-angle formula is exactly the θ appearing in the matrix eigenvalues e^{±iθ}) is implicit in every source that derives the quaternion-to-rotation-matrix conversion and the Stillwell-style conjugation theorem, even though no single source phrases it with the specific "single vector = conjugate pair" language.

### Summary

- **Eigenvalue structure of SO(3):** It is classical linear algebra, documented across many academic sources, that a 3×3 rotation matrix R has eigenvalues {1, e^{iθ}, e^{−iθ}}, where θ is the angle of rotation and the eigenvalue-1 eigenvector is the rotation axis [^25] [^26]

- **Quaternion axis-angle formula:** The standard unit-quaternion representation of a rotation by angle θ about unit axis u is q = cos(θ/2) + sin(θ/2)u, documented identically in Wikipedia, computational-library documentation, and Lie-theory lecture notes [^30] [^31]

- **Spin(3) = SU(2) double cover mediates the θ/2 ↔ θ relationship:** Unit quaternions form SU(2), and the 2:1 covering homomorphism onto SO(3) is exactly why a quaternion built on θ/2 produces a rotation matrix with eigenvalue angle θ — proven in both the Wikipedia derivation (double-angle trigonometric identities) and in John Stillwell's *Naive Lie Theory*, which proves conjugation by cos θ + u sin θ rotates by 2θ [^37] [^34]

- **This is standard, classical material**, cross-confirmed by robotics/navigation references (quaternion kinematics for error-state Kalman filters, UAV attitude control), physics/Lie-theory sources (Stillwell, SU(2) double-cover derivations), and encyclopedic/computational references (Wikipedia, Quaternions.jl, TU Berlin lecture notes) — not an obscure or non-standard claim.

- **No source was found that uses the exact phrase "quaternions represent a complex-conjugate pair as a single vector."** The closest framings describe (a) axis-angle/Rodrigues vectors as "a single vector" encoding of rotation [^43], and (b) the unit quaternion as the 3D generalization of the unit complex number e^{iα} that encodes 2D rotation [^32]. The "conjugate pair as a single vector" framing appears to be a valid interpretive synthesis of these two well-documented facts rather than a verbatim claim already present in the literature.

## Novelty Check: "A Complex Conjugate Pair Can Be Represented by a Single Vector in Quaternion 4D Space"

### Objective

Determine whether the specific framing **"a complex conjugate pair can be represented by a single vector in quaternion 4D space"** (or close paraphrases) appears anywhere in the literature, math forums (MathOverflow, Math StackExchange), blog posts, or papers as an explicit, named theorem/result — versus being an unstated, straightforward corollary of standard facts that nobody bothers to formalize as a standalone theorem.

Seven targeted web searches were run, plus a direct read of John Baez's review of Conway & Smith's *On Quaternions and Octonions*, covering: direct phrasing searches, Cayley–Dickson construction literature, biquaternion/complex-quaternion literature, quaternionic eigenvalue literature, and site-restricted Math StackExchange searches.

### Search 1–2: Direct phrasing searches

Searching for "quaternion represents complex conjugate pair" and "quaternion encodes complex conjugate eigenvalues" turned up no matches using this framing. Results instead returned generic quaternion-conjugate definitional pages (quaternion conjugate = negate the vector part, used to reverse a rotation), not anything about a quaternion holding a *complex conjugate pair of numbers/eigenvalues* as its payload.

- The MathWorks documentation defines the quaternion conjugate purely as a rotation-reversal operator: if q = a+bi+cj+dk, then q* = a−bi−cj−dk, and "considered as a rotation operator, the conjugate performs the opposite rotation" [^44] — this is about quaternion self-conjugation, not about a quaternion packaging a pair of ordinary complex-conjugate numbers.
- A quaternionic-operator eigenvalue paper on arXiv states that "for quaternionic linear operators the eigenvalue spectrum consists of n complex values," for which the authors give diagonalization conditions [^45] — this is about the eigenvalues *of* a quaternionic operator being complex numbers, not about a quaternion encoding a complex-conjugate pair as its four real components.

### Search 3: Cayley–Dickson construction literature

The Cayley–Dickson construction is exactly the standard place where a quaternion is formally built as an ordered pair of complex numbers, q = (z, w), with conjugation defined as $\overline{(a,b)} = (\bar{a},-b)$ — but this pairs **two independent complex numbers** (z,w), not a complex number with its own conjugate.

- Wikipedia describes the construction generically: "The Cayley–Dickson construction defines a new algebra as a Cartesian product of an algebra with itself, with multiplication defined in a specific way... and an involution known as conjugation" [^46]
- Tevian Dray's online textbook *The Geometry of the Exceptional Lie Groups* makes the pairing explicit: a quaternion is written as q=(z,w) corresponding to q=z+wj, with z,w ∈ C being two *independent* complex numbers, and conjugation acting as $\overline{(a,b)} = (\bar{a},-b)$ [^47]
- An arXiv paper on the quaternionic R-transform for random matrices explicitly uses "the Cayley–Dickson pair of complex numbers forming a quaternion q=(z,w)≡z+wj" [^48]
- The "bicomplex number" article likewise defines a pair (w,z) of *independent* complex numbers via the Cayley–Dickson process, with its own conjugate and norm structure, again not a number paired with its own complex conjugate [^49]

**Key distinction found:** none of this literature frames the quaternion's pair (z,w) as being a complex number together with *its own* complex conjugate (z,z̄). The standard Cayley–Dickson pair is two generically independent complex numbers. The framing in the objective — packaging z and z̄ specifically as the two "halves" of one quaternion — is not how the construction is presented anywhere found.

### Search 4–5: Conway & Smith / quaternion-algebra textbook treatment

John Baez's detailed review of Conway & Smith's *On Quaternions and Octonions* was fetched and read in full. It covers quaternion conjugation (q̄=a−bi−cj−dk), the norm (qq̄=a²+b²+c²+d²), the double-cover relationships SU(2)→SO(3) and SU(2)×SU(2)→SO(4), Hurwitz/Lipschitz integers, and the Cayley–Dickson doubling used to build H from C and O from H — but nowhere does it mention a theorem about a complex-conjugate pair being represented as a single quaternion vector [^50]

Separately, the complex-conjugate-eigenvalue-pair ↔ rotation-angle correspondence is extremely well established in **matrix/rotation theory**, but always expressed as 2×2 real rotation blocks or Möbius-group elements, never packaged into a single quaternion as the stated mechanism:

- A paper on isometries of hyperbolic 5-space: "The rotation angles correspond to the complex conjugate eigenvalues of [the isometry]. For each pair of complex conjugate eigenvalues... we assign a rotation angle" [^51]
- A paper on Möbius-group conjugacy classes: "If the complex conjugate eigenvalues of T are given by {e^{i$\theta_j$}, e^{−i$\theta_j$}}... then {$\theta_1$,...,$\theta_k$} are called the rotation angles of T" [^52]
- A Math StackExchange answer on constructing rotation matrices from complex eigenvalues: "The diagonalized form has complex conjugate eigenvectors. The most natural way to get a real basis from them is to take the real part and the imaginary part of one of them as a new basis" [^53]

These are all standard 2×2/real-rotation-matrix facts, not quaternion-based, and not expressed as "a single quaternion vector represents the conjugate pair."

### Search 6: Biquaternion / complex-quaternion literature

Biquaternions (complexified quaternions, $\mathbb{C}\otimes_{\mathbb{R}}\mathbb{H}$) are the standard place where complex numbers and quaternion conjugation structurally interact, but again not in the framing sought:

- "The algebra of biquaternions can be considered as a tensor product $\mathbb{C}\otimes_{\mathbb{R}}\mathbb{H}$... the biquaternions are just the complexification of the quaternions" [^54]
- An arXiv survey on biquaternion representations covers scalar/vector parts, conjugates, semi-norms, and polar forms in detail, but frames "conjugate" purely as the algebra's own involution operator on a biquaternion, not as "this quaternion encodes a complex-conjugate pair of numbers" [^55]

### Search 7: Math StackExchange / forum check

A site-restricted search of math.stackexchange.com for this framing returned only generic quaternion-conjugate definitional threads (how to compute q*, why quaternion conjugation keeps the real part at 0, what a quaternion represents geometrically as a 4D vector) [^56] and a thread on encoding dot/cross products of 3D vectors via quaternion multiplication [^57]. No thread anywhere addresses "a complex conjugate pair represented as a single quaternion vector" as a question or an answer. No MathOverflow result surfaced on this framing either, across all seven searches.

### Assessment

Based on the full search set:

1. **No source states this as a named theorem.** No textbook, paper, or forum post anywhere uses language like "Theorem: a complex conjugate pair is represented by a single quaternion," or treats this as a labeled, citable result. The phrase and its close paraphrases return zero hits across direct searches, Cayley–Dickson literature, biquaternion literature, Conway & Smith (via Baez's detailed review), and Math StackExchange.

2. **It is not even clearly a standard corollary that's silently assumed**, because the standard Cayley–Dickson quaternion-as-complex-pair construction pairs **two independent complex numbers** (z,w), not a number and its own conjugate (z,z̄). To get the framing in the objective, one would need to additionally stipulate w=z̄ (or some similar conjugate relationship) — a special case of the general Cayley–Dickson pairing that none of the sources found singles out or names. The closest related, well-established facts are:
   - The Cayley–Dickson pairing of a quaternion as (z,w) with two complex numbers (general, not conjugate-related) — well documented.
   - Complex-conjugate eigenvalue pairs of real rotation matrices corresponding to a rotation angle — extremely well documented, but stated for 2×2/3×3/5×5 real matrices and Möbius-group elements, not for quaternions.
   - Biquaternion/complex-quaternion conjugation as an algebraic involution — well documented, but about conjugating a biquaternion itself, not about a quaternion holding a conjugate pair of plain complex numbers.

3. **Conclusion: category (c) leaning toward (b) only in a very weak, indirect sense.** The specific framing "a complex conjugate pair can be represented by a single vector in quaternion 4D space" was **not found anywhere** in the literature, forums, or textbooks searched — not as a named theorem, and not even as an informally stated corollary. The building blocks that would let someone construct this claim (general Cayley–Dickson pairing of two complex numbers into a quaternion; complex-conjugate eigenvalue pairs encoding a rotation angle) are each separately well known and heavily documented, but nobody in the sources found combines them into this specific statement about conjugate pairs and quaternions. If true, this specific framing would be best characterized as a *novel observation/restatement* built from standard facts, rather than existing "folklore" that is simply uncited.

### Summary

- **(a) Explicitly stated as a named theorem somewhere:** Not found. Zero hits across direct phrasing searches, Cayley–Dickson construction literature, biquaternion/complex-quaternion papers, quaternionic-eigenvalue papers, Conway & Smith's book (via Baez's full review), and Math StackExchange/MathOverflow.
- **(b) An easy corollary of standard facts, well known but rarely stated this way:** Partially true only in a loose sense — the *ingredients* (Cayley–Dickson pairing of a quaternion from two complex numbers; complex-conjugate eigenvalue pairs ↔ rotation angles) are standard and very well documented, but the specific combination — using the conjugate relationship w = z̄ to view a quaternion as literally *the* representation of a complex-conjugate pair — was not found stated or assumed anywhere, even informally.
- **(c) Not found anywhere in this framing:** This is the best-supported conclusion. The exact phrase and close paraphrases return no matches in academic papers, quaternion-algebra textbooks (Conway & Smith), Cayley–Dickson construction treatments, biquaternion literature, or math forums (Math StackExchange; no MathOverflow hits at all). The standard Cayley–Dickson quaternion-pair construction most resembles the target idea but pairs two generically independent complex numbers, not a number and its own conjugate, so even the closest textbook analogue does not match the framing.

## Section 5 — Implications for Complex Analytic Functions: The Zeta Function Investigation

### 5.0 Framing the question

Having established that the quaternionic representation of a complex-conjugate pair is mathematically sound (Sections 1–4 above) but a novel synthesis of standard results (Section 4's novelty check), the natural next question is whether this vantage point has any consequence for the analysis of complex functions — specifically, functions whose structure already involves conjugate pairs, such as the non-trivial zeros of the Riemann zeta function $\zeta(s)$.

### 5.1 The conjugate-pair structure of zeta's non-trivial zeros

The non-trivial zeros of $\zeta(s)$ occur, under the functional equation, in conjugate pairs $\rho = \sigma + it$ and $\bar\rho = \sigma - it$. A survey of this zero structure states this plainly:

> "Every zero in the upper half of the complex plane has a pair mirroring on the negative half plane."
[^58]

The Riemann Hypothesis is the statement that $\sigma = 1/2$ for every such pair. This is exactly the conjugate-pair structure this note's central assertion targets, which makes it the sharpest available test case for whether the quaternionic vantage point offers anything beyond restatement.

### 5.2 Does naively extending $\zeta(s)$ to a quaternion variable gain anything?

This precise question — extending the Riemann zeta function from a complex to a quaternion variable — has already been asked and answered directly and independently of this note's framing, in a Math StackExchange thread. The first, and most direct, answer is unambiguous:

> "You don't gain anything. To extend a holomorphic function $f(z)$ of a complex variable $z=x+yi$ to a function of a quaternion variable, if its series' coefficients are real then it's just defined by $f(x+y\mathbf{t})=u+v\mathbf{t}$ for unit vectors $\mathbf{t}$."
[^59]

The same answer explains the mechanism, which is precisely the subfield-embedding fact established in Section 1 of this note: because every pure unit quaternion $\mathbf{t}$ is algebraically a square root of $-1$, exactly like $i$ is in $\mathbb{C}$, "the equation $f(pzp^{-1})=pf(z)p^{-1}$" holds for complex $z$ and quaternion $p$, meaning the extension is literally the complex function re-evaluated on a rotated copy of the same complex plane — the identical answer carried to a different slice, not a new computation.

This same thread notes a second, independent reason complex analysis' machinery does not survive the lift to a quaternion variable: quaternionic differentiability is pathologically restrictive.

> "The only left or right differentiable quaternion functions are affine functions $f(q)=qa+b$ or $f(q)=aq+b$ respectively. It's a small miracle complex differentiable yields such a rich theory."
[^59]

This is a direct, independently-sourced confirmation of what this note's central assertion would predict: representing $z = a+bi$ as $Q = a+bu$ on a single slice $\mathbb{C}_u$ changes nothing about the values $\zeta$ takes, because the entire computation still happens inside one copy of $\mathbb{C}$. It is a relabeling of the same arithmetic in a larger ambient space, not new arithmetic — and the rich differential structure that makes $\zeta(s)$ tractable as a complex function does not generalize to a genuinely quaternion-valued differentiation at all.

### 5.3 Where the conjugate-pair-as-single-object idea does real work: matrix functional calculus

A second, independent answer on the same thread takes a more productive route, representing $\mathbb{H}$ as a subalgebra of $2\times2$ complex matrices and defining $\zeta$ of a quaternion via the standard matrix functional calculus:

> "$\mathbb{H}$ is just a sub-algebra of $M_2(\mathbb{C})$. For $A$ a matrix of complex numbers use the Jordan normal form to obtain $A = P J P^{-1} = P (D+N)P^{-1}$ where $D$ is diagonal... Note the obtained function $A \mapsto f(A)$ doesn't depend on the basepoint we chose to expand $f(s)$ in power series."
[^59]

This is the one place in the entire investigation where the conjugate-pair structure visibly does something analytically productive: a quaternion's $2\times2$ complex-matrix representation is diagonalized by exactly a conjugate pair of complex eigenvalues, and a function like $\zeta$ is applied *to that pair*, not to the quaternion directly, then reassembled. In the language of this note's central assertion (Section 2 below), this is applying $\zeta$ componentwise to $\{z,\bar z\}$ and reconstructing the quaternion result from it — precisely what the conjugation-orbit framing describes, arrived at here independently through matrix functional calculus rather than through slice embeddings.

### 5.4 A cautionary note on more ambitious claims found during the search

The search also surfaced a small set of recent, non-peer-reviewed preprints claiming to extend $\zeta(s)$ to a "quaternionic zeta function" as part of a claimed proof of the Riemann Hypothesis:

> "In particular, the λ-regularized quaternionic zeta function governs thermodynamic properties and phase transitions in Bose-Einstein condensates. This quaternionic extension of the zeta function encodes oscillatory behavior and introduces critical hypersurfaces that serve as higher-dimensional analogues of the classical critical line."
[^60]

These are hosted on a preprint server, not published in a peer-reviewed venue, and claimed elementary proofs of the Riemann Hypothesis are a long-standing, usually unsuccessful genre within the mathematical community. They are recorded here only as evidence that quaternionic extensions of $\zeta$ are an active, speculative line of inquiry — not as a validated result, and nothing in them was relied upon for this note's conclusions. Separately, additional preprints on arXiv addressing the admissible domain and symmetry of $\zeta$'s non-trivial zeros were reviewed as background on the conjugate-pair structure of the zeros themselves, independent of any quaternionic claims:

> "We find that the admissible domain of complex zeros excluding the trivial zeros is the critical line given by $\Re(s) = \frac{1}{2}$ as stated in the Riemann hypothesis."
[^61]

### 5.5 Net assessment

The honest conclusion from this investigation is that the quaternionic vantage point does **not** simplify $\zeta(s)$, and should not be expected to simplify any complex analytic function defined by a real-coefficient power series or Dirichlet series: the extension to a quaternion slice is a relabeling with no new differentiability and no new values (§5.2). Where the conjugate-pair-as-a-single-object framing has genuine descriptive value is in exactly the settings that already manipulate conjugate pairs together as a unit — matrix functional calculus (§5.3) and the rotation–eigenvalue correspondence (established earlier in this note) — where it offers a cleaner way to describe what is already being done, rather than a new computation or a new theorem.

## Section 6 — What Kind of Contribution This Is, and Disclaimer

### 6.1 Characterizing the contribution

Put together, the preceding sections point to a specific, modest, and defensible characterization: this document is a **correct restatement**, not a new theorem and not a new technique. The mathematics in Section 0 (and in the proofs of Sections 1–3 below) is entirely standard; the packaging of that mathematics into the stated assertion appears to be new only in the narrow sense that the literature search in Section 4 found nobody had written it down this way before; and Section 5 shows that the one natural place to test it for computational payoff — extending a classical complex function such as $\zeta(s)$ to a quaternion variable — delivers exactly the "nothing new" result the restatement itself predicts, with one small positive exception (the matrix functional-calculus route in §5.3) that already implicitly uses the same idea.

### 6.2 Disclaimer

**This is not new mathematics.** Every structural fact used in this document — the embedding of $\mathbb{C}$ into $\mathbb{H}$ along any axis, the restriction of quaternion conjugation to ordinary complex conjugation, the rotation–eigenvalue correspondence, and the behavior of complex-coefficient functions extended to a quaternion variable — is independently documented in the mathematical literature and has been for some time, as established with full citations in Sections 1 through 5.

What this document contributes is a **vantage point**: a way of looking at a familiar object (the complex-conjugate pair) that makes its underlying unity explicit, by moving it into a space where "the pair" and "a single point plus a flip" are literally the same statement. That vantage point may be useful for conceptual clarity and possibly pedagogy. It is **not** a new proof technique, it does **not** simplify the Riemann zeta function or functions like it, and no claim anywhere in this document should be read as asserting otherwise. It is, in short, a different vantage point on existing mathematics — not new mathematics.

### 6.3 Scope and limitations of the underlying research

This document reflects a literature verification exercise, not an exhaustive survey of every quaternion algebra textbook, every paper using quaternions in physics or signal processing, or every forum post in existence. The research covered encyclopedic references (Wikipedia, ProofWiki), a graduate-level review of the standard quaternion/octonion reference text (Conway & Smith, via Baez's review), the primary slice-regular-function research literature (Gentili–Struppa and successors), Cayley–Dickson and biquaternion construction papers, targeted Math StackExchange and MathOverflow queries, and a focused follow-up search on complex-analytic implications (zeta zero structure, quaternionic analytic continuation, and matrix functional calculus for quaternions).

A narrower or more obscure prior statement of the exact synthesis in this document's formal assertion cannot be ruled out with absolute certainty — only that it did not surface across this search. The clearest direction for anyone wanting to extend this work further would be the literature on orthogonal complex structures on $\mathbb{R}^4$ and twistor-theoretic treatments of quaternionic structures, where the sphere of embeddings $\mathbb{C}_u$ already plays a central geometric role and a conjugate-pair framing might appear under differential-geometric rather than algebraic language.

---

### Tips and Donations

If you enjoyed this research, consider supporting the project with a tip in **Sats**. It's a simple, global way to support independent research.

<!-- SOCIALS_START -->

<center>
<lightning-widget
  name="Thanks for supporting the publication"
  accent="#f9ce00"
  to="shutosha@primal.net"
  image="https://nostrcheck.me/media/5af0794606a15b5641e25aa23d04af4cb0d7d5e68b11cacb47e56a4698fca8c4/49ff6d00cb5bc819cd19f77783d4815fbd46a5b99b6fbdead1eaecfab798187b.webp"
></lightning-widget>
</center>

<center><a href="https://open.spotify.com/show/7doWf0GON9JsG6r8igc7RE" target="_blank" style="background-color: #2E2E2E; color: white; padding: 10px 20px; text-align: center; text-decoration: none; display: inline-block; border-radius: 5px; margin-top: 10px; margin-right: 10px;">Spotify</a><a href="https://podcasts.apple.com/us/podcast/deep-dive-with-gemini/id1844532251" target="_blank" style="background-color: #2E2E2E; color: white; padding: 10px 20px; text-align: center; text-decoration: none; display: inline-block; border-radius: 5px; margin-top: 10px; margin-right: 10px;">Apple Podcasts</a><a href="https://fountain.fm/show/7LBvZT6ffpGyubvk8aSF" target="_blank" style="background-color: #2E2E2E; color: white; padding: 10px 20px; text-align: center; text-decoration: none; display: inline-block; border-radius: 5px; margin-top: 10px;">Fountain.fm</a></center>

<!-- SOCIALS_END -->

To send Sats, you'll need a [lightning wallet](https://lightningaddress.com/).

---

## Works Cited

[^1]: [ProofWiki, Complex Numbers form Subfield of Quaternions, n.d.](https://proofwiki.org/wiki/Complex_Numbers_form_Subfield_of_Quaternions)
[^2]: [Wikipedia contributors, Quaternion, 2026](https://en.wikipedia.org/wiki/Quaternion)
[^3]: [Math Stack Exchange contributors, Is the i unit in quaternions the same as i in complex numbers?, 2025](https://math.stackexchange.com/questions/5101568/is-the-i-unit-in-quaternions-the-same-as-i-in-complex-numbers)
[^4]: [Quora contributors, Is the set of complex numbers a subset of that of the quaternion numbers?, n.d.](https://www.quora.com/Is-the-set-of-complex-numbers-a-subset-of-that-of-the-quaternion-numbers?top_ans=1477743906200507)
[^5]: [arXiv (ar5iv) authors, Quaternionic Fock space in an Euclidean unit ball, arXiv:1612.00932, n.d.](https://ar5iv.labs.arxiv.org/html/1612.00932)
[^6]: [arXiv authors, Riemann Slice-Domains Over Quaternions I, arXiv:1808.06994, n.d.](https://arxiv.org/pdf/1808.06994v1)
[^7]: [arXiv authors, A Direct Approach to Quaternionic Manifolds, arXiv:1612.03685, n.d.](https://arxiv.org/pdf/1612.03685)
[^8]: [arXiv authors, A Direct Approach to Quaternionic Manifolds (v1), arXiv:1612.03685v1, n.d.](https://arxiv.org/pdf/1612.03685v1.pdf)
[^9]: [Stanford SEP, Hypercomplex Mathematics, n.d.](https://sepwww.stanford.edu/data/media/public/docs/sep124/ben1/paper_html/node2.html)
[^10]: [Open Scholar / UvA, On division algebras having the same maximal subfields, n.d.](https://uva.theopenscholar.com/files/ixqrlw/files/quaternions_manuscr_8.pdf)
[^11]: [Quora contributors, Is it correct to say that the field of Complex numbers is Isomorphic to a subfield of the quaternions..., 2025](https://www.quora.com/Is-it-correct-to-say-that-the-field-of-Complex-numbers-is-Isomorphic-to-a-subfield-of-the-quaternions-and-so-are-the-quaternions-in-relative-to-the-octonions-and-the-octonions-relatively-to-the-sedenions-and-etc-1)
[^12]: [Caterina Stoppato, A new series expansion for slice regular functions, arXiv:1110.4227, n.d.](https://ar5iv.labs.arxiv.org/html/1110.4227)
[^13]: [Math Stack Exchange contributors, Is it correct to say the field of complex numbers is contained in the field of quaternions?, 2019](https://math.stackexchange.com/questions/3075526/is-it-correct-to-say-the-field-of-complex-numbers-is-contained-in-the-field-of-q)
[^14]: [arXiv (ar5iv) authors, S-Regular functions which preserve a complex slice, arXiv:1801.01318, n.d.](https://ar5iv.labs.arxiv.org/html/1801.01318)
[^15]: [arXiv authors, Slice-Polynomial Functions and Twistor Geometry of Ruled Surfaces, arXiv:1712.09946, n.d.](https://arxiv.org/html/1712.09946v1)
[^16]: [arXiv authors, Extension results for slice regular functions of a quaternionic variable, arXiv:0905.1861, n.d.](https://arxiv.org/pdf/0905.1861.pdf)
[^17]: [Math Stack Exchange contributors, Is it correct to say the field of complex numbers is contained in the field of quaternions? (revisions), 2019](https://math.stackexchange.com/posts/3075588/revisions)
[^18]: [S. White, Conjugate Construction of Quaternions, Octonions, etc., n.d.](https://zipcon.net/~swhite/docs/math/quaternions/Cayley-Dickson.html)
[^19]: [arXiv authors, Mappings of Conjugation of Quaternion Algebra, arXiv:1202.6021, n.d.](https://arxiv.org/html/1202.6021v2)
[^20]: [arXiv (ar5iv) authors, Mappings of Conjugation of Quaternion Algebra, arXiv:1202.6021, n.d.](https://ar5iv.labs.arxiv.org/html/1202.6021)
[^21]: [arXiv (ar5iv) authors, Quaternion Rhapsody, arXiv:0909.0855, n.d.](https://ar5iv.labs.arxiv.org/html/0909.0855)
[^22]: [arXiv authors, Interpretations and Representations of Classical Tensors, arXiv:1401.0900, n.d.](https://arxiv.org/html/1401.0900v1)
[^23]: [Math Stack Exchange contributors, What does it mean to work without a basis?, n.d.](https://math.stackexchange.com/questions/2399937/what-does-it-mean-to-work-without-a-basis)
[^24]: [arXiv authors, Quaternion Involutions, arXiv:math/0506034, n.d.](https://arxiv.org/html/math/0506034v1)
[^25]: [Math Stack Exchange contributors, Angle of rotation from complex eigenvalues of Rotation matrix, n.d.](https://math.stackexchange.com/questions/1201486/angle-of-rotation-from-complex-eigenvalues-of-rotation-matrix)
[^26]: [Math Stack Exchange contributors, How to prove that eigenvalues of a rotation matrix in SO(3) are e^(iθ), e^(−iθ)?, n.d.](https://math.stackexchange.com/questions/1892957/how-to-prove-that-eigenvalues-of-a-rotation-matrix-in-textso3-are-ei)
[^27]: [Math Stack Exchange contributors, Spectrum of rotation matrices, n.d.](https://math.stackexchange.com/questions/2842105/spectrum-of-rotation-matrices)
[^28]: [CopyProgramming, Eigenvalues of Rotation Matrices: 2D and 3D Insights, n.d.](https://copyprogramming.com/howto/eigenvalues-of-3d-rotation-matrix)
[^29]: [Math Stack Exchange contributors, Geometric interpretation for complex eigenvectors of a 2×2 rotation matrix, n.d.](https://math.stackexchange.com/questions/241097/geometric-interpretation-for-complex-eigenvectors-of-a-2%C3%972-rotation-matrix)
[^30]: [Wikipedia contributors, Quaternions and spatial rotation, n.d.](https://en.wikipedia.org/wiki/Quaternions_and_spatial_rotation)
[^31]: [Quaternions.jl documentation, Rotations with quaternions, n.d.](https://juliageometry.github.io/Quaternions.jl/stable/examples/rotations/)
[^32]: [Marc Toussaint (TU Berlin), Quaternions, Exponential Map, and Quaternion Jacobians, n.d.](https://www.user.tu-berlin.de/mtoussai/notes/quaternions.pdf)
[^33]: [Math Stack Exchange contributors, Unit Quaternions on the 3-sphere, S³ as orthogonal transformations, n.d.](https://math.stackexchange.com/questions/2339805/unit-quaternions-on-the-3-sphere-s3-as-orthogonal-transformations)
[^34]: [Math Stack Exchange contributors, 1.5 Stillwell's Naive Lie Theory rotation by conjugation theorem, n.d.](https://math.stackexchange.com/questions/4560465/1-5-stillwells-naive-lie-theory-rotation-by-conjugation-theorem-order-of-multi)
[^35]: [Math Stack Exchange contributors, Correspondence between rotations and pairs of antipodal unit quaternions, n.d.](https://math.stackexchange.com/questions/1237261/correspondence-between-rotations-and-pairs-of-antipodal-unit-quaternions)
[^36]: [Math Stack Exchange contributors, Why is it so that a unit quaternion t can be written as t = cos(θ) + u sin(θ)?, n.d.](https://math.stackexchange.com/questions/1354627/why-is-it-so-that-a-unit-quaternion-t-can-be-written-as-t-cos-thetau-sin)
[^37]: [University of Rochester (undergraduate physics), SU(2)'s Double-Covering of SO(3), n.d.](https://www.sas.rochester.edu/pas/assets/pdf/undergraduate/su-2s_double_covering_of_so-3.pdf)
[^38]: [Math Stack Exchange contributors, Quaternions disadvantages in Quadrotor UAV control on SE(3), n.d.](https://math.stackexchange.com/questions/2304543/quaternions-disadvantages-in-quadrotor-uav-control-on-se3)
[^39]: [Quora contributors, In plain language, what are the relationships and differences between SU(2), SO(3), and Spin(3)?, n.d.](https://www.quora.com/In-plain-language-what-are-the-relationships-and-differences-between-SU-2-SO-3-and-Spin-3-What-do-each-generalize)
[^40]: [Math Stack Exchange contributors, Relationship between Spin(3), SU(2), unit quaternions, and SO(3), n.d.](https://math.stackexchange.com/questions/2218186/relationship-between-spin3-su2-unit-quaternions-and-so3)
[^41]: [arXiv authors, Quaternion kinematics for the error-state Kalman filter, arXiv:1711.02508, n.d.](https://arxiv.org/html/1711.02508)
[^42]: [Math Stack Exchange contributors, Concise description of why rotation quaternions use half the angle, n.d.](https://math.stackexchange.com/questions/1385028/concise-description-of-why-rotation-quaternions-use-half-the-angle)
[^43]: [Emergent Mind, Rodrigues Rotation Mapping, n.d.](https://www.emergentmind.com/topics/rodrigues-rotation-mapping)
[^44]: [MathWorks, Complex conjugate of quaternion (quaternion.conj documentation), n.d.](https://it.mathworks.com/help/nav/ref/quaternion.conj.html)
[^45]: [arXiv authors, arXiv:math-ph/0002051 — quaternionic linear operator eigenvalue spectrum, n.d.](https://arxiv.org/pdf/math-ph/0002051v2)
[^46]: [Wikipedia contributors, Cayley–Dickson construction, n.d.](https://en.wikipedia.org/wiki/Cayley%E2%80%93Dickson_construction)
[^47]: [Tevian Dray, The Cayley–Dickson Process (The Geometry of the Exceptional Lie Groups), n.d.](https://books.physics.oregonstate.edu/GELG/cd.html)
[^48]: [arXiv authors, Quaternionic R transform and non-hermitian random matrices, arXiv:1505.03089, n.d.](https://arxiv.org/abs/1505.03089)
[^49]: [Wikipedia contributors, Bicomplex number, n.d.](https://en.wikipedia.org/wiki/Bicomplex_number)
[^50]: [John Baez (review of Conway & Smith), On Quaternions and Octonions, by John Conway and Derek Smith, n.d.](https://math.ucr.edu/home/baez/octonions/conway_smith/conway_smith.pdf)
[^51]: [arXiv authors, Algebraic characterization of the dynamical types of isometries of the hyperbolic 5-space, arXiv:0808.3169, n.d.](https://arxiv.org/html/0808.3169v1)
[^52]: [arXiv authors, Conjugacy classes in Möbius groups, arXiv:0910.1909, n.d.](https://arxiv.org/pdf/0910.1909v4)
[^53]: [Math Stack Exchange contributors, Constructing a rotation matrix from complex eigenvalues, n.d.](https://math.stackexchange.com/questions/614508/constructing-a-rotation-matrix-from-complex-eigenvalues)
[^54]: [Wikipedia contributors, Biquaternion, n.d.](https://en.wikipedia.org/wiki/Biquaternion)
[^55]: [arXiv authors, Fundamental representations and algebraic properties of biquaternions or complexified quaternions, arXiv:1001.0240, n.d.](https://arxiv.org/pdf/1001.0240)
[^56]: [Math Stack Exchange contributors, What exactly does a quaternion represent?, n.d.](https://math.stackexchange.com/questions/1784092/what-exactly-does-a-quaternion-represent)
[^57]: [Math Stack Exchange contributors, Expressing common vector operations in terms of quaternions, n.d.](https://math.stackexchange.com/questions/3666341/expressing-common-vector-operations-in-terms-of-quaternions)
[^58]: [arXiv authors, An investigation of the non-trivial zeros of the Riemann zeta function, arXiv:1806.01148, n.d.](https://arxiv.org/pdf/1806.01148.pdf)
[^59]: [Math Stack Exchange contributors, Analytic continuation of Riemann zeta ζ(s) from the complex C to quaternion H?, 2019](https://math.stackexchange.com/questions/3290380/analytic-continuation-of-riemann-zeta-zetas-from-the-complex-mathbbc-t)
[^60]: [Preprints.org authors, From Complex to Quaternions: Proof of the Riemann Hypothesis and Applications to Bose-Einstein Condensates, 2025](https://www.preprints.org/manuscript/202502.1458/v3)
[^61]: [arXiv authors, The admissible domain of the non-trivial zeros of the Riemann zeta function, arXiv:1804.04700, 2024](https://arxiv.org/pdf/1804.04700v6)
