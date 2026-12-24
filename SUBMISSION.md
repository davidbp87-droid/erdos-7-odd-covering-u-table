Subject: Erdős Problem #7 — PARTIAL — exact u(M) for odd M=413..801 (OEIS A399152 n=206..400)

Dear Erdős Problem a Day team,

I submit a finite partial result on Erdős Problem #7 (Erdős–Selfridge
odd covering systems). The problem remains open; this is not a complete
solution and claims no prize (all values are positive).

Result: exact u(M) for all 195 odd M with 413<=M<=801, with witnessing
residue choices, extending OEIS A399152 (n<=64) and Bendkule's Dec 2026
table (n<=205). Spot values u(441)=173 (matches OEIS comment),
u(675)=188 (smallest ratio u/M in range), u(801)=436.

Package (code, data, logs, verification): local package publish-7/
(GitHub repository creation was rate-limited on 24 Dec 2026; repo
davidbp87-droid/erdos-7-odd-covering-u-table to be created and this
line updated before sending.)

Method: elementary formulas for prime powers and pq; proved formula
u(pqr)=phi(M)-p-q-r+2; Fang's formula (aiXiv:2611.03542, unrefereed)
for 4 values M=3^a*q*r with exhibited witnesses, so those rows are
conditional on Fang's lower bound; exact MILP (HiGHS) for the remaining
28 values, optimality solver-trusted with no dual certificate.
Independent stdlib verifier checks all witnesses and formulas and
reproduces OEIS by brute force to M<=75; solver reproduces all 64 OEIS
terms. Negative control included.

Outcome class: PARTIAL (finite table).
Consent to publish this submission and the package: yes.

Disclosure: this work was prepared with AI assistance (Muse, Meta,
Spark 1.3) at my direction. I authorised the work and this submission
but did not personally check the mathematics. It has not been peer
reviewed.

David Balsa <davidbp87@gmail.com>
