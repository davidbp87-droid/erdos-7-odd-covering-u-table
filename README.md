# Erdős Problem #7 — exact u(M) for odd M = 413,…,801 (OEIS A399152, n = 206,…,400)

## Problem

Erdős Problem #7 (https://www.erdosproblems.com/7), the Erdős–Selfridge
question: does there exist a covering system with distinct odd moduli?
For odd M, let u(M) be the minimum, over choices of one residue class
r_d mod d for each divisor d > 1 of M, of the number of residues mod M
covered by none of the classes (OEIS A399152: a(n) = u(2n+1)). An odd
covering system with moduli dividing M exists iff u(M) = 0. The problem
is open; a $25 prize is listed for a verifiable resolution (a
counterexample would be such a system). This package is a **finite
partial result** and claims no prize: every u(M) below is positive.


## Correction (27 Dec 2026, reviewer verdict sbyabr)

**Novelty withdrawn.** This range is not new: teorth/erdosproblems
issue #797 (24 Dec 2026) had already listed u(M) for every odd
M ≤ 9007. The Erdős Problem a Day reviewer corrected their earlier
review on this point; the verdict stays **VERIFIED** (sbyabr) and all
195 values here agree with issue #797. We re-checked that agreement
adversarially on 27 Dec 2026: `check_issue797.py` reconstructs the
issue's values from its search-free bound T(M) plus its 398 listed
exceptions and matches every row of `u_values.csv` (see
`check_issue797.log`). This package is therefore an independent
recomputation with witnesses, not an extension of the known table.
The conditional Fang rows (495, 585, 693, 765) also agree with the
issue's exception list, but that list rests on unreviewed exhaustive
branch and bound there, so the conditionality stated below is kept.

## Result (exact, 24 Dec 2026)

`u_values.csv` gives u(M) for all 195 odd M with 413 ≤ M ≤ 801
(n = 206,…,400 in A399152), with a witnessing choice of residues for
each M in `witnesses.jsonl`. Originally presented as extending the
OEIS page values (n ≤ 64, M ≤ 129) and Bendkule's December 2026 table
(aiXiv:2612.03873, n = 65,…,205, M ≤ 411); see the correction above:
issue #797 had already listed this range. Spot values:
u(441) = 173 (agreeing with the value in the OEIS comments),
u(495) = 138, u(525) = 155, u(567) = 206, u(675) = 188,
u(735) = 231, u(801) = 436. The smallest ratio u(M)/M in the range is
188/675 ≈ 0.2785 at M = 675. In particular there is no odd covering
system all of whose moduli divide some M ≤ 801.

## Method, by factorisation type

Counts: 80 values M = pq, 62 prime powers, 21 values M = pqr,
4 values M = 3^a·q·r, 28 remaining values by MILP.

- **Prime power p^a:** u = p^a − (p^a−1)/(p−1) (OEIS A399152 formula;
  the classes mod p, p², …, p^a can be chosen pairwise disjoint and
  no choice covers more, since Σ_{j=1}^a p^{a−j} = (p^a−1)/(p−1)).
- **M = pq, distinct primes:** u = φ(M) − 1 (OEIS formula; witness
  r_d = 0 for d < M covers every non-unit, r_M covers one unit).
- **M = pqr, distinct primes p<q<r:** u = φ(M) − p − q − r + 2.
  Proof: translating all chosen classes by a common amount does not
  change the number of uncovered residues. Given arbitrary prime
  classes r_p mod p, r_q mod q, r_r mod r, choose a translation t by
  CRT with t ≡ −r_p (mod p), t ≡ −r_q (mod q), t ≡ −r_r (mod r);
  after this translation the three prime classes are all 0, i.e.
  0 mod p, 0 mod q and 0 mod r. Hence (after translation, which is
  harmless) the prime classes cover exactly the non-units and no
  units, so only the classes mod pq, pr, qr, M can cover units; they
  cover at most r−1, q−1, p−1 and 1 units respectively, so at least
  φ(M) − (p+q+r) + 2 residues (all units) stay uncovered. For the
  construction take r_p = r_q = r_r = 0 (covering all non-units),
  r_{pq} ≡ (1,1), r_{pr} ≡ (2 mod p, 1 mod r),
  r_{qr} ≡ (2 mod q, 2 mod r) via CRT: the three unit sets are pairwise
  disjoint (separated by the residue mod p, mod q and mod r
  respectively; p, q, r are odd, so 1 ≠ 2 modulo each), of
  sizes r−1, q−1, p−1, and r_M covers one further unit. ∎
  (Checks: u(105) = 35, u(165) = 63, u(195) = 77, as in OEIS.)
- **M = 3^a·q·r (a ≥ 2, distinct primes q,r ≥ 5; M = 495, 585, 693, 765):**
  formula of Fang (aiXiv:2611.03542, Nov 2026, **not peer reviewed**)
  u = ((3^a+1)/2)qr − 3^a(q+r) + (3^a−1)/2 + D_a with D_2 = 3,
  D_a = 4·3^{a−2} for a ≥ 3; a witnessing residue choice attaining it
  is exhibited (found by MILP incumbent for 495, 585 and by simulated
  annealing for 693, 765). **Exactness of these 4 rows is conditional
  on Fang's lower bound.**
- **Remaining 28 values:** exact MILP (HiGHS via scipy), minimising
  uncovered residues over divisors d < M (then u = optimum − 1, the
  class mod M covering one more residue), with translation symmetry
  (r_{d_0} = 0) and unit-scaling symmetry (r_p ∈ {0,1} for prime
  divisors p ≠ d_0, simultaneously valid by CRT) used to break
  symmetry. **Optimality is solver-trusted**: no dual/DRAT certificate
  is exported. Witnesses (upper bounds) are checked independently.

## Verification

`verify7.py` (stdlib only): brute-force DFS recomputes u(M) for odd
M ≤ 75 and matches OEIS A399152; checks completeness of the range,
recomputes uncovered residues from every witness, checks all formula
rows against the formulas above, u(M) > 0 throughout, and rejects a
perturbed value (negative control). Additionally the solver itself was
run on M = 3,…,129 and reproduced all 64 OEIS terms exactly, including
the MILP rows in that range. See `verify.log` and `solve.log`.
MILP optimality for the 28 hard rows and Fang's lower bound for 4 rows
are the two trust assumptions; everything else is proved or
brute-force checked.

## Novelty check (24 Dec 2026)

Searched erdosproblems.com #7, OEIS A399152 (64 terms on the page, no
b-file shown; further values u(225) = 71, u(441) = 173, u(1225) = 731
in comments), Zenodo/arXiv/aiXiv for December 2026 tables: Bendkule
(aiXiv:2612.03873 / Zenodo 10.5281/zenodo.25102078) computed
n = 65,…,205; Fang (aiXiv:2611.03542) gave the 3^a·q·r formula. An
August 2026 social-media post claimed 246 terms computed but no data
or OEIS entry was found; our range n = 206,…,400 exceeds that claim
in any case. Search result, not a proof of priority. **Superseded 27 Dec 2026:**
the search missed teorth/erdosproblems issue #797 (24 Dec 2026),
which listed every odd M ≤ 9007; novelty is withdrawn (see above).
Check that repository's issues before extending any u(M) table.

## Caveats

- Finite table only; the Erdős–Selfridge question remains open.
- 28 rows solver-trusted (HiGHS optimality, no certificate);
  4 rows conditional on Fang's unrefereed formula.

## Reproduce

```
python3 solve7.py 413 801   # needs scipy; checkpoints into u_values.csv
python3 verify7.py          # stdlib only
python3 check_issue797.py   # cross-check vs issue #797, stdlib only
```

## Disclosure

Prepared with AI assistance (Muse, Meta, Spark 1.3) at the direction of
David Balsa, who authorised the work and the submission but did not
personally check the mathematics. No peer review.
