# Grade 10 Mathematics — Official DBE CAPS Curriculum Standard

**Status:** Stage 0 Audit Complete (Ready for Stage 1–5 Batch Execution)
**Grade & Subject:** Grade 10 Mathematics (South Africa — FET Phase, DBE CAPS)

---

## 1. Official DBE Sources Audited (`education.gov.za`)
- **DBE CAPS Policy Statement — Mathematics Grades 10–12 (FET Phase):** Content scope, cognitive-level weightings, and grade progression boundaries.
- **DBE Grade 10 Mathematics Annual Teaching Plan (ATP):** Term 1–4 teaching & assessment sequence.
- **DBE Grade 10 Examination Framework & Exemplars / Common Papers (Paper 1 & Paper 2):** Mark allocations, official question phrasing, notation, and step-by-step marking guidelines.

---

## 2. Official Examination Structure, Mark Weightings & API Topic Mapping

Each final paper is **100 marks (2 hours)** in the CAPS FET Grade 10 examination model:

### Paper 1 — Algebra, Patterns, Finance, Functions & Probability (100 Marks)

| DBE Content Area | DBE Weighting | ATP Term(s) | API `topic_id` | Target Bank (E / M / H) |
| :--- | :---: | :---: | :--- | :---: |
| **Algebra, Exponents, Equations & Inequalities** | `30 ± 3` marks | Term 1 | `algebra`, `exponents`, `equations_inequalities` | 300 / 500 / 200 each |
| **Number Patterns** | `15 ± 3` marks | Term 4 | `number_patterns` | 300 / 500 / 200 |
| **Finance, Growth and Decay** | `10 ± 3` marks | Term 3 | `finance` | 300 / 500 / 200 |
| **Functions and Graphs** | `30 ± 3` marks | Term 2 | `functions` | 300 / 500 / 200 |
| **Probability** | `15 ± 3` marks | Term 3 | `probability` | 300 / 500 / 200 |

### Paper 2 — Statistics, Analytical Geometry, Trigonometry, Euclidean Geometry & Measurement (100 Marks)

| DBE Content Area | DBE Weighting | ATP Term(s) | API `topic_id` | Target Bank (E / M / H) |
| :--- | :---: | :---: | :--- | :---: |
| **Trigonometry** *(incl. 2D & trig graphs)* | `40 ± 3` marks | Term 1, 2, 3 | `trigonometry` | 300 / 500 / 200 |
| **Euclidean Geometry & Measurement** | `30 ± 3` marks | Term 2, 4 | `euclidean_geometry`, `measurement` | 300 / 500 / 200 each |
| **Analytical Geometry** | `15 ± 3` marks | Term 2 | `analytical_geometry` | 300 / 500 / 200 |
| **Statistics (Data Handling)** | `15 ± 3` marks | Term 3 | `statistics` | 300 / 500 / 200 |

---

## 3. Official DBE Cognitive Levels -> API Difficulty Calibration

DBE CAPS defines 4 mandatory cognitive levels across all Grades 10–12 Mathematics assessments (`20% / 35% / 30% / 15%`):

| DBE Cognitive Level | DBE Share | API `difficulty` Mapping | Concrete Grade 10 Maths Criteria |
| :--- | :---: | :---: | :--- |
| **Level 1: Knowledge** | 20% | `easy` (300) | Recall definitions & properties (number systems, special quad rules, congruence criteria), read coordinates/asymptotes/range/mean/median/IQR directly, 1-step SOHCAHTOA, basic exponent/algebra laws, basic simple interest & prism volume. |
| **Level 2: Routine Procedures** | 35% | `easy` (upper) / `medium` (500) | Well-trained multi-step procedures: non-monic & cube factorisation, algebraic fractions, prime-base simplification, quadratic equations by factorisation, simultaneous equations, linear inequalities, finding $T_n$, parabola/hyperbola/exponential intercepts & reflections, compound interest/hire purchase, Venn/addition rule probabilities, acute trig equations, midpoint/distance/perpendicular line equations, quadrilateral angle equations, grouped mean/five-number summary, cones/spheres/pyramids. |
| **Level 3: Complex Procedures** | 30% | `medium` (upper) / `hard` (200) | Connecting representations & deeper algebraic/geometric steps: factorising by grouping & rational simplifications, exponential equations requiring common-factor factoring, compound inequalities, finding $a$ & $q$ or $f(x) = g(x)$ intersections, function sign intervals ($f(x) \ge 0$), vertical distance between graphs, solving for compound rate/principal, unknown $x$ in Venn diagrams, CAST quadrant synthesis, unknown vertex of parallelogram, nested Midpoint Theorem, combined weighted means. |
| **Level 4: Problem-Solving** | 15% | `hard` (200) | Non-routine & contextual synthesis: unfamiliar SA modelling word problems, 2D two-triangle elevation problems, multi-step coordinate perpendicularity/triangle proofs, geometric proof/reason chains, dimension scaling ($k^2, k^3$) & inverse 3D measurement problems. |

---

## 4. Strict Grade 10 IN-SCOPE vs. OUT-OF-SCOPE Guardrails

Every Grade 10 generator MUST stay strictly inside DBE Grade 10 CAPS scope and **exclude** Grade 11/12 material:

| Topic | Strictly IN-SCOPE (Grade 10 CAPS) | Strictly EXCLUDED (Grade 11 / 12 Leakage) |
| :--- | :--- | :--- |
| **Algebra & Equations** | Real/non-real/surds, binomial × trinomial, factorisation (HCF, DOTS, grouping, trinomials, sum/diff of cubes $a^3 \pm b^3$), algebraic fractions, linear/factorable quadratic/simultaneous/literal equations, linear & compound inequalities. | **NO** quadratic formula, **NO** completing the square, **NO** quadratic inequalities ($ax^2+bx+c > 0$), **NO** $\Delta = b^2 - 4ac$ nature of roots, **NO** surd/rational-exponent fractional-power equations ($x^{2/3}$). |
| **Exponents** | Integer exponent laws, prime-base simplification, common-power factorising ($2^{x+1}+2^x$), basic exponential equations. | **NO** logarithms, **NO** Grade 11 surd equations ($\sqrt{x+2} = x$). |
| **Number Patterns** | Linear number patterns only ($T_n = dn + c$), constant first difference, algebraic $x$ in 3 consecutive terms, visual/contextual linear patterns. | **NO** quadratic sequences (constant second difference), **NO** arithmetic/geometric series formulas ($S_n = \frac{n}{2}[2a+(n-1)d]$). |
| **Functions** | $y = mx + c$, $y = ax^2 + q$, $y = \frac{a}{x} + q$, $y = a \cdot b^x + q$ (**vertical shift $q$ only**), reflections in $x$/$y$-axes, $f(x) \ge 0$ / vertical length interpretations, intersections with lines. | **NO** horizontal shift $p$ in $a(x-p)^2+q$, $\frac{a}{x-p}+q$, or $a\cdot b^{x-p}+q$; **NO** logarithmic graphs or inverses $f^{-1}(x)$. |
| **Finance** | Simple & compound growth ($A = P(1+in)$, $A = P(1+i)^n$), hire purchase, inflation, population growth, ZAR forex. | **NO** straight-line or reducing-balance depreciation, **NO** nominal vs effective rates ($i_{\text{eff}}$), **NO** $n$-finding with logs, **NO** $F_v$/$P_v$ annuities. |
| **Probability** | Sample space, theoretical prob, relative frequency, complements, mutually exclusive, $P(A \cup B) = P(A)+P(B)-P(A\cap B)$, 2-circle Venn diagrams. | **NO** dependent/independent tree diagrams ($P(A \cap B)=P(A)\cdot P(B)$), **NO** contingency tables, **NO** Grade 12 counting principles/permutations. |
| **Trigonometry** | Right-triangle SOHCAHTOA + $\csc/\sec/\cot$, exact special angles ($0^\circ, 30^\circ, 45^\circ, 60^\circ, 90^\circ$), Cartesian $(x; y)$ & CAST signs, equations in $[0^\circ; 90^\circ]$, 2D right-triangle elevation/depression, trig graphs $a\sin x + q$, $a\cos x + q$, $a\tan x + q$. | **NO** Sine Rule, Cosine Rule, or Area Rule in non-right triangles; **NO** reduction identities $\sin(180^\circ \pm \theta)$, $\cos^2\theta+\sin^2\theta=1$ proofs, general solutions, compound/double angles, or phase/period shifts $k x$ or $(x - p)$. |
| **Analytical Geometry** | Distance, midpoint, gradient, collinearity, parallel/perpendicular gradients, line equations, triangles & quadrilaterals via coordinates. | **NO** angle of inclination ($\tan\theta = m$), **NO** circle equations $(x-a)^2 + (y-b)^2 = r^2$ or tangents to circles. |
| **Euclidean Geometry** | Parallel lines & transversals, triangles, congruence (SSS/SAS/AAS/RHS) & similarity ratios, quadrilateral properties & equations (parm, rectangle, rhombus, square, kite, trapezium), Midpoint Theorem & converse. | **NO** Grade 11 circle geometry theorems, **NO** Grade 12 proportionality theorem ($AD/DB = AE/EC$ general case beyond midpoint $1:1$) or equiangular similarity proofs on circles. |
| **Statistics** | Ungrouped mean/median/mode/range, grouped frequency midpoint mean/modal/median interval, 5-number summary, IQR/semi-IQR, percentiles, box-and-whisker & histograms. | **NO** cumulative frequency ogives, **NO** variance or standard deviation ($\sigma$), **NO** skewness formulas or scatter regression/correlation $r$. |
| **Measurement** | Volume & surface area of rectangular/triangular prisms, cylinders, right pyramids, cones, spheres, hemispheres; $k^2$/$k^3$ scaling effect; inverse radius/height. | **NO** calculus optimization of surface area/volume ($dV/dr = 0$). |

---

## 5. Official DBE Exam Notation, Phrasing & Memo Standards
- Use **semicolon coordinates**: `$(2; -5)$`, never `$(2, -5)$`.
- Explicitly state rounding per DBE rubrics: `"correct to TWO decimal places"` / `"rounded to ONE decimal place"` or `"without the use of a calculator"`.
- Write worked explanations as **multi-step DBE marking guidelines** (`Step 1: ... -> Step 2: ... -> Final answer`) instead of single terse lines.
- Include classic DBE exam prompts missing from generic templates:
  - **Functions:** `"For which values of x is f(x) >= 0?"`, `"Determine the vertical length AB between f(x) and g(x) at x = k"`.
  - **Euclidean Geometry:** Reason-matching prompts alongside numeric riders (`"alt angles; AB || CD"`, `"opp sides of parm"`, `"Midpoint Theorem"`).
  - **Equations & Algebra:** Strict non-calculator exact values & combined DOTS + common factor / grouping + DOTS.

---

## 6. Exact-Data SVG Diagram Inventory (`dtech_diagrams.js`)

| Diagram Type | Status | Used In Grade 10 Topics | Upgrade Needed |
| :--- | :--- | :--- | :--- |
| `cartesian_graph` | Exists | `functions` ($y = ax^2 + q$) | Pass `vertex_x: 0, vertex_y: q, a_sign` |
| `hyperbola_graph` | Exists | `functions` ($y = a/x + q$) | Pass `a, p: 0, q` |
| `exponential_log_graph` | Exists | `functions` ($y = a\cdot b^x + q$) | `only_exp: True` |
| `trig_graph` | Exists | `trigonometry` | Pass `func, a` |
| `analytical_geometry` | Exists | `analytical_geometry` | Pass `p1, p2, midpoint` |
| `venn_diagram` | Exists | `probability` | Pass `only_a, both, only_b, neither` |
| `proportionality_triangle` | Exists | `euclidean_geometry` (Midpoint) | Pass `DE || BC`, midpoint labels |
| `box_and_whisker` | Exists | `statistics` (0–100 scale) | Pass exact `min, q1, med, q3, max` |
| `histogram_frequency` | Exists | `statistics` | — |
| `right_triangle_trig` | **New (Stage 1)** | `trigonometry` | Exact opposite / adjacent / hypotenuse & $\theta$ labels |
| `quadrilateral_angles` | **New (Stage 1)** | `euclidean_geometry` | Exact parallelogram / rhombus / kite / trapezium vertex & angle labels |
| `solid_3d_measurement` | **New (Stage 1)** | `measurement` | Cylinder / cone / pyramid / sphere with exact $r, h, l$ labels |
| `number_line_inequality` | **New (Stage 1)** | `equations_inequalities` | Exact open/closed circles & interval shading |

---

## 7. Gap Audit on Local Draft & 3-Batch Rollout Plan for Grade 10 Mathematics

Current local drafts in `generators/grade10/mathematics/` provide a strong base (4/12 already pass 300/500/200), with specific DBE upgrades queued across **3 batches**:

1. **Batch 1 — Foundation, SVG Renderers & Paper 1 (7 topics):**
   - Upgrade `math10_common.py` with `term` tags + 4 official DBE cognitive levels (`Knowledge`, `Routine Procedures`, `Complex Procedures`, `Problem-Solving`).
   - Add the 4 new exact-labelled SVG builders (`right_triangle_trig`, `quadrilateral_angles`, `solid_3d_measurement`, `number_line_inequality`) to `dtech_diagrams.js`.
   - Finalize & upgrade all 7 Paper 1 topics (`algebra`, `exponents`, `number_patterns`, `equations_inequalities`, `functions`, `finance`, `probability`) with `term` tags, DBE phrasing staples (`f(x) >= 0`, vertical length $AB$), number-line SVGs, and multi-step DBE memos -> Audit + Spot-check.
2. **Batch 2 — Paper 2 Completion & Upgrade (5 topics):**
   - Finalize & upgrade all 5 Paper 2 topics (`trigonometry`, `analytical_geometry`, `euclidean_geometry`, `statistics`, `measurement`) with `term` tags, exact-data right-triangle / quadrilateral / 3D solid SVGs, DBE reason-matching geometry prompts, and multi-step memos -> Audit + Spot-check.
3. **Batch 3 — Integration, CI Gate, Frontend & Live Launch:**
   - Update `.github/workflows/ci_verify.yml` (`total_topics == 120`) + `frontend/docs.html`, `frontend/dashboard.html`, `frontend/playground.html`.
   - Deploy `generators/grade10/` + `dtech_diagrams.js` to Oracle VM `/opt/dtech-question-api/`, restart `dtech-api`, verify live endpoints, sync & push both repos, confirm CI green.
