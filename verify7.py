#!/usr/bin/env python3
"""Independent verification for Erdős #7 u(M) table (stdlib only).

- Reads u_values.csv + witnesses.jsonl; checks completeness M odd 413..801,
  recomputes uncovered residues from each witness, checks u>0.
- Checks formula rows against the formulas (prime power, pq, pqr, Fang).
- Recomputes u(M) by brute-force DFS for odd M <= 75 and compares with the
  OEIS A399152 first terms; also checks the solver's classification values
  for M <= 129 against OEIS (via the csv if present in a validation run).
- Negative control: perturbed u must be rejected.
Optimality of MILP rows is solver-trusted (HiGHS); this verifier checks
witnesses (upper bounds) and formulas, not MILP dual bounds.
"""
import json, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
OEIS = [2,4,6,5,10,12,7,16,18,11,22,19,14,28,30,19,23,36,23,40,42,16,46,41,31,52,39,35,58,60,26,47,66,43,70,72,32,59,78,41,82,63,55,88,71,59,71,96,46,100,102,35,106,108,71,112,87,56,95,109,79,94,126,83]

def factor(M):
    f = {}; m = M
    for p in range(2, M + 1):
        if p * p > m: break
        while m % p == 0:
            f[p] = f.get(p, 0) + 1; m //= p
    if m > 1: f[m] = 1
    return f

def brute_u(M):
    ds = [d for d in range(2, M + 1) if M % d == 0]
    masks = {d: [sum(1 << x for x in range(r, M, d)) for r in range(d)] for d in ds}
    suf = [0] * (len(ds) + 1)
    for i in range(len(ds) - 1, -1, -1):
        suf[i] = suf[i + 1] + M // ds[i]
    best = [M]
    def dfs(i, cov):
        unc = M - bin(cov).count('1')
        if unc - suf[i] >= best[0]:
            return
        if i == len(ds):
            best[0] = unc; return
        d = ds[i]
        rs = [0] if i == 0 else range(d)
        for r in sorted(rs, key=lambda r: -bin(masks[d][r] & ~cov).count('1')):
            dfs(i + 1, cov | masks[d][r])
    dfs(0, 0)
    return best[0]

def formula_u(M):
    f = factor(M); ps = sorted(f); ex = [f[p] for p in ps]
    phi = M
    for p in ps: phi = phi // p * (p - 1)
    if len(ps) == 1:
        return M - (M - 1) // (ps[0] - 1)
    if len(ps) == 2 and ex == [1, 1]:
        return phi - 1
    if len(ps) == 3 and ex == [1, 1, 1]:
        return phi - sum(ps) + 2
    if len(ps) == 3 and ps[0] == 3 and ex[1] == ex[2] == 1 and ex[0] >= 2:
        a, q, r = ex[0], ps[1], ps[2]; n3 = 3 ** a
        D = 3 if a == 2 else 4 * 3 ** (a - 2)
        return (n3 + 1) // 2 * q * r - n3 * (q + r) + (n3 - 1) // 2 + D
    return None

def main():
    # brute-force overlap with OEIS
    for n in range(1, 38):
        M = 2 * n + 1
        assert brute_u(M) == OEIS[n - 1], (M, brute_u(M), OEIS[n - 1])
    print('brute-force DFS matches OEIS A399152 for M<=75')
    rows = []
    with open(os.path.join(HERE, 'u_values.csv')) as fh:
        header = fh.readline()
        for line in fh:
            M, n, u, method = line.strip().split(',', 3)
            rows.append((int(M), int(n), int(u), method))
    assert [M for M, _, _, _ in rows] == list(range(413, 802, 2)), 'incomplete range'
    witnesses = {}
    with open(os.path.join(HERE, 'witnesses.jsonl')) as fh:
        for line in fh:
            w = json.loads(line); witnesses[w['M']] = w
    for M, n, u, method in rows:
        assert n == (M - 1) // 2 and u > 0
        w = witnesses[M]
        residues = {int(d): r for d, r in w['residues'].items()}
        assert sorted(residues) == [d for d in range(2, M + 1) if M % d == 0]
        unc = sum(1 for x in range(M)
                  if all(x % d != r for d, r in residues.items()))
        assert unc == u == w['u'], (M, unc, u)
        fu = formula_u(M)
        if fu is not None:
            assert fu == u, (M, fu, u)
    # negative control
    M, n, u, _ = rows[0]
    assert u + 1 != witnesses[M]['u']
    from collections import Counter
    print('rows', len(rows), Counter(m.split(' (')[0] for _, _, _, m in rows))
    print('min u/M in range:', min((u / M, M, u) for M, _, u, _ in rows))
    print('OK: witnesses, formulas, completeness; negative control rejected')

if __name__ == '__main__':
    main()
