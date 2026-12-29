"""Write a DIMACS CNF for a local structure test in the k-subsets of [2k], radius r around B = {0..k-1}.
mode 'two': two disjoint classes, B in neither, nbrs of B: class0 = (i -> k+i), class1 = (i -> k+pi(i)), pi of given cycle type on [k].
mode 'one': one class, B not in it, nbrs (i -> k+i), and the slice rho on {2..k-1} (B-{0,x}+{k+1,k+rho(x)} in class) of given type.
Full cliques: exactly one per class. Partial cliques (some member outside the ball): at most one. No dependencies.
usage: genpar.py mode k r type out.cnf"""
import sys, itertools
mode, k, r, ty, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5]
ct = [int(a) for a in ty.split(',')]; n = 2 * k
nc = 2 if mode == 'two' else 1
perm = {}; s = 0 if mode == 'two' else 2
for L in ct:
    for j in range(L): perm[s + j] = s + (j + 1) % L
    s += L
assert s == k and min(ct) >= 2
B = frozenset(range(k)); Bc = list(range(k, n)); full = frozenset(range(n))
verts = []
for j in range(1, r + 1):
    for R in itertools.combinations(range(k), j):
        for A in itertools.combinations(Bc, j): verts.append((B - set(R)) | set(A))
idx = {v: i for i, v in enumerate(verts)}
nv = [len(verts) * nc]
def var(v, c): return idx[v] * nc + c + 1
def new():
    nv[0] += 1; return nv[0]
clauses = []
def amo(l):
    if len(l) <= 1: return
    if len(l) <= 6:
        for a in range(len(l)):
            for b in range(a + 1, len(l)): clauses.append((-l[a], -l[b]))
        return
    s = [new() for _ in range(len(l) - 1)]
    clauses.append((-l[0], s[0]))
    for i in range(1, len(l) - 1):
        clauses.append((-l[i], s[i])); clauses.append((-s[i - 1], s[i])); clauses.append((-l[i], -s[i - 1]))
    clauses.append((-l[-1], -s[-1]))
if nc == 2:
    for v in verts: clauses.append((-var(v, 0), -var(v, 1)))
seen = set()
for v in verts:
    for x in v:
        T = v - {x}
        if ('T', T) not in seen: seen.add(('T', T))
    for y in full - v:
        U = v | {y}
        if ('U', U) not in seen: seen.add(('U', U))
for kind, st in seen:
    mem = [st | {z} for z in full - st] if kind == 'T' else [st - {z} for z in st]
    full_in = all(m in idx or m == B for m in mem)
    inb = [m for m in mem if m in idx]
    for c in range(nc):
        lits = [var(m, c) for m in inb]
        amo(lits)
        if full_in: clauses.append(tuple(lits))
for i in range(k): clauses.append((var((B - {i}) | {k + i}, 0),))
if mode == 'two':
    for i in range(k): clauses.append((var((B - {i}) | {k + perm[i]}, 1),))
else:
    for x, j in perm.items(): clauses.append((var((B - {0, x}) | {k + 1, k + j}, 0),))
with open(out, 'w') as f:
    f.write(f"p cnf {nv[0]} {len(clauses)}\n")
    for cl in clauses: f.write(' '.join(map(str, cl)) + ' 0\n')
par = 'even' if (len(ct) - (k if mode == 'two' else k - 2)) % 2 == 0 else 'odd'
print(f"mode={mode} k={k} r={r} type={ty} ({par}) verts={len(verts)} vars={nv[0]} clauses={len(clauses)}")
