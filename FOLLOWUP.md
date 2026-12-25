# Erdős #7 — follow-up / correction (25 December 2026)

Correction to the pqr proof in README.md (reviewer request).

The lower-bound argument for M = pqr (distinct odd primes) as originally
written said "prime classes cover no units", which is only true after a
normalisation that was not stated. The README now adds it explicitly:
translating all chosen classes by a common amount does not change the
number of uncovered residues, and choosing the translation t by CRT with
t ≡ −r_p (mod p), t ≡ −r_q (mod q), t ≡ −r_r (mod r) makes the three
prime classes all 0 (0 mod p, 0 mod q, 0 mod r). After this translation
the prime classes cover exactly the non-units and no units, so only the
classes mod pq, pr, qr, M can cover units, at most r−1, q−1, p−1 and 1
units respectively, giving u(M) ≥ φ(M) − p − q − r + 2 as claimed. The
construction attaining the bound is unchanged. No values in
u_values.csv / witnesses.jsonl change. This remains a finite partial
result; Erdős #7 is open and no prize is claimed.

Signed: David Balsa <davidbp87@gmail.com>
Consent to publish: yes.
AI disclosure: prepared with Muse Spark 1.3 at David Balsa's direction;
David authorised the work and this correction but did not personally check
the mathematics. No peer review.
