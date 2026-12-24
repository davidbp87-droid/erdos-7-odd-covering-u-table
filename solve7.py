#!/usr/bin/env python3
"""Exact u(M) for odd M in [413,801] (OEIS A399152 n=206..400), Erdős problem #7.

u(M) = min over choices of one residue class r_d mod d for each divisor d>1 of M
of the number of residues mod M covered by none of the classes.

Methods by factorisation type:
- prime / prime power / product of two distinct primes: elementary formulas
  (OEIS A399152 comments), with explicit witnesses constructed here.
- product of three distinct primes p<q<r: u = phi(M)-p-q-r+2, proved in README;
  witness constructed here.
- M = 3^a q r (a>=2, distinct primes q,r>=5): formula of Fang (aiXiv:2611.03542,
  Nov 2026, not peer reviewed); witness found by simulated annealing attaining it.
  Exactness of these rows is conditional on Fang's lower bound.
- all other M: MILP (HiGHS via scipy) with translation+scaling symmetry breaking;
  optimality is solver-trusted (no dual certificate exported), witness checked.
Checkpoint: rows appended to u_values.csv / witnesses.jsonl as completed.
"""
import json, math, os, random, sys, time
import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import lil_matrix

OUT = os.path.dirname(os.path.abspath(__file__))

def factor(M):
    f = {}; m = M
    for p in range(2, M + 1):
        if p * p > m: break
        while m % p == 0:
            f[p] = f.get(p, 0) + 1; m //= p
    if m > 1: f[m] = 1
    return f

def divisors(M):
    return [d for d in range(2, M + 1) if M % d == 0]

def uncovered(M, residues):
    return sum(1 for x in range(M)
               if all(x % d != r for d, r in residues.items()))

def crt(a1, m1, a2, m2):
    # x = a1 (mod m1), x = a2 (mod m2), coprime moduli
    for x in range(m1 * m2):
        if x % m1 == a1 % m1 and x % m2 == a2 % m2:
            return x
    raise ValueError

def witness_prime_power(p, a):
    M = p ** a; residues = {}; covered = set()
    for j in range(1, a + 1):
        d = p ** j
        for r in range(d):
            cls = set(range(r, M, d))
            if not (cls & covered):
                residues[d] = r; covered |= cls; break
        else:
            raise AssertionError("no disjoint class")
    return residues

def witness_pqr(p, q, r):
    M = p * q * r
    residues = {p: 0, q: 0, r: 0,
                p * q: crt(1, p, 1, q),
                p * r: crt(2, p, 1, r),
                q * r: crt(2, q, 2, r)}
    # choose r_M a unit not already covered
    for x in range(M):
        if math.gcd(x, M) == 1 and all(x % d != rr for d, rr in residues.items()):
            residues[M] = x; break
    return residues


def anneal_witness(M, target, seconds=60):
    """Simulated-annealing search for residues attaining `target` uncovered.
    Used only to exhibit a witness for the Fang formula rows; optimality
    there rests on Fang's lower bound, not on this search."""
    ds = divisors(M)
    for seed in range(1, 101):
        rng = random.Random(1000 * M + seed)
        res = {d: rng.randrange(d) for d in ds}
        cov = [0] * M
        for d in ds:
            for x in range(res[d], M, d):
                cov[x] += 1
        unc = sum(1 for c in cov if c == 0)
        best, bestres = unc, dict(res)
        t0 = time.time()
        while time.time() - t0 < seconds / 10 and best > target:
            T = 3.0 * (1 - (time.time() - t0) / (seconds / 10)) + 0.05
            d = rng.choice(ds); old = res[d]; new = rng.randrange(d)
            if new == old:
                continue
            delta = 0
            for x in range(old, M, d):
                if cov[x] == 1:
                    delta += 1
            for x in range(new, M, d):
                if cov[x] == 0 or (cov[x] == 1 and x % d == old):
                    delta -= 1
            if delta <= 0 or rng.random() < math.exp(-delta / T):
                for x in range(old, M, d):
                    cov[x] -= 1
                for x in range(new, M, d):
                    cov[x] += 1
                res[d] = new; unc += delta
                if unc < best:
                    best, bestres = unc, dict(res)
        if best == target:
            return bestres
    raise AssertionError(f'annealing witness not found M={M} target={target}')

def milp_solve(M, time_limit=600):
    """Minimise uncovered residues over divisors d<M; u = obj-1 (class mod M
    then covers one further residue). Symmetry: translation fixes r_{d0}=0;
    scaling by units (CRT-independent per prime) fixes r_p in {0,1} for prime
    divisors p != d0. Returns (u, residues, status)."""
    ds = [d for d in divisors(M) if d < M]
    ps = sorted(factor(M))
    idx = {}; n = 0
    for d in ds:
        if d == ds[0]: rs = [0]
        elif d in ps: rs = [0, 1]
        else: rs = range(d)
        for r in rs:
            idx[(d, r)] = n; n += 1
    y0 = n; n += M
    c = np.zeros(n); c[y0:] = 1
    A = lil_matrix((len(ds) + M, n)); lo = []; hi = []
    for i, d in enumerate(ds):
        for (dd, r), j in idx.items():
            if dd == d: A[i, j] = 1
        lo.append(1); hi.append(1)
    for x in range(M):
        i = len(ds) + x; A[i, y0 + x] = 1
        for d in ds:
            if (d, x % d) in idx: A[i, idx[(d, x % d)]] += 1
        lo.append(1); hi.append(np.inf)
    res = milp(c, integrality=np.ones(n), bounds=Bounds(0, 1),
               constraints=LinearConstraint(A.tocsr(), lo, hi),
               options={'time_limit': time_limit, 'mip_rel_gap': 0})
    if res.x is None:
        return None, None, res.status
    residues = {}
    for d in ds:
        for (dd, r), j in idx.items():
            if dd == d and res.x[j] > 0.5:
                residues[d] = r
    # class mod M: cover one uncovered residue
    for x in range(M):
        if all(x % d != r for d, r in residues.items()):
            residues[M] = x; break
    u = uncovered(M, residues)
    return u, residues, res.status

def solve_one(M):
    f = factor(M); ps = sorted(f); ex = [f[p] for p in ps]
    phi = M
    for p in ps: phi = phi // p * (p - 1)
    if len(ps) == 1:
        p, a = ps[0], ex[0]
        u = M - (M - 1) // (p - 1)
        return u, witness_prime_power(p, a), 'prime-power formula'
    if len(ps) == 2 and ex == [1, 1]:
        residues = {d: 0 for d in divisors(M) if d < M}; residues[M] = 1
        return phi - 1, residues, 'pq formula'
    if len(ps) == 3 and ex == [1, 1, 1]:
        p, q, r = ps
        return phi - p - q - r + 2, witness_pqr(p, q, r), 'pqr formula (proved in README)'
    if len(ps) == 3 and ps[0] == 3 and ex[1] == ex[2] == 1 and ex[0] >= 2:
        a, q, r = ex[0], ps[1], ps[2]; n3 = 3 ** a
        D = 3 if a == 2 else 4 * 3 ** (a - 2)
        u = (n3 + 1) // 2 * q * r - n3 * (q + r) + (n3 - 1) // 2 + D
        residues = anneal_witness(M, u)
        return u, residues, 'Fang formula (aiXiv:2611.03542) + annealing witness'
    u, residues, status = milp_solve(M, time_limit=900)
    if status != 0:
        raise AssertionError(f'MILP not optimal M={M} status={status} incumbent={u}')
    return u, residues, 'MILP exact (HiGHS, solver-trusted optimality)'

def main():
    lo, hi = int(sys.argv[1]), int(sys.argv[2])
    csv_path = os.path.join(OUT, 'u_values.csv')
    wit_path = os.path.join(OUT, 'witnesses.jsonl')
    done = set()
    if os.path.exists(csv_path):
        for line in open(csv_path):
            if line and not line.startswith('M,'):
                done.add(int(line.split(',')[0]))
    mode = 'a' if done else 'w'
    with open(csv_path, mode) as fc, open(wit_path, mode) as fw:
        if not done:
            fc.write('M,n,u,method\n')
        for M in range(lo, hi + 1, 2):
            if M in done: continue
            t = time.time()
            u, residues, method = solve_one(M)
            assert uncovered(M, residues) == u, (M, u)
            assert u > 0
            fc.write(f'{M},{(M-1)//2},{u},{method}\n'); fc.flush()
            fw.write(json.dumps({'M': M, 'u': u, 'method': method,
                                 'residues': {str(d): r for d, r in sorted(residues.items())}}) + '\n')
            fw.flush()
            print(M, u, method, round(time.time() - t, 2), flush=True)

if __name__ == '__main__':
    main()
