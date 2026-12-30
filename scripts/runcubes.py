"""Split the cyclic large-set instance (gencyc) into cubes and solve each.
Symmetry left after the unit {0,A,B,C}: multipliers of Z_p and S3 on {A,B,C}.  Block of {0,1,A} is {0,1,A,x},
block of {0,1,B} is {0,1,B,y} with x,y in Z_p-{0,1}, x!=y: (p-2)(p-3) cubes covering every case.
usage: runcubes.py v I N seconds   (solve cubes i with i % N == I)."""
import sys, os, itertools, subprocess, time
v, I, N, T = map(int, sys.argv[1:5]); p = v - 3; A, B = p, p + 1
here = os.path.dirname(os.path.abspath(__file__))
subprocess.run([sys.executable, os.path.join(here, 'gencyc.py'), 'cyc', str(v), 'x', 'base.cnf'], check=True)
head, *body = open('base.cnf').read().split('\n', 1); nvars, ncls = map(int, head.split()[2:4]); body = body[0]
idx = {Q: i + 1 for i, Q in enumerate(itertools.combinations(range(v), 4))}
cubes = [(x, y) for x in range(2, p) for y in range(2, p) if x != y]
mine = [c for i, c in enumerate(cubes) if i % N == I]
print(f'v={v} cubes={len(cubes)} slice {I}/{N}: {len(mine)}', flush=True)
local = os.environ.get('LOCAL') == '1'
for x, y in mine:
    units = [idx[tuple(sorted((0, 1, A, x)))], idx[tuple(sorted((0, 1, B, y)))]]
    t0 = time.time()
    if local:
        from pysat.formula import CNF; from pysat.solvers import Solver
        with Solver(name='cadical153', bootstrap_with=CNF(from_file='base.cnf').clauses) as s:
            r = 'SAT' if s.solve(assumptions=units) else 'UNSAT'
    else:
        with open('cube.cnf', 'w') as f:
            f.write(f'p cnf {nvars} {ncls + 2}\n'); f.write(body)
            for u in units: f.write(f'{u} 0\n')
        procs = {'cadical': subprocess.Popen(['./cadical/build/cadical', '-q', '-t', str(T), 'cube.cnf'], stdout=subprocess.PIPE, text=True),
                 'kissat': subprocess.Popen(['./kissat/build/kissat', '-q', f'--time={T}', 'cube.cnf'], stdout=subprocess.PIPE, text=True)}
        r = 'UNKNOWN'
        while procs:
            for k, pr in list(procs.items()):
                if pr.poll() is not None:
                    out = pr.stdout.read(); del procs[k]
                    if 's UNSATISFIABLE' in out: r = 'UNSAT'
                    elif 's SATISFIABLE' in out: r = 'SAT'
                    if r != 'UNKNOWN':
                        for q in procs.values(): q.kill()
                        procs = {}
                        break
            time.sleep(0.5)
    print(f'CUBE v={v} x={x} y={y}: {r} {time.time()-t0:.0f}s', flush=True)
