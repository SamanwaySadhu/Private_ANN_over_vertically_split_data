"""Upper-layer (public) LSH variants on SIFT subset, paired over builds (seeds). Plain emulation == secure protocol.
usage: python sift_lsh_study.py N nq seeds(comma) out.json"""
import dataclasses, json, multiprocessing as mp, os, sys, time
import numpy as np
import vsann as V
import recall_study as R
from datasets import load
from server_pub import ServerPublic

N, nq, seeds, outp = int(sys.argv[1]), int(sys.argv[2]), [int(x) for x in sys.argv[3].split(",")], sys.argv[4]
M_CL, E = 4, 64
EPS = [0, 1]                                     # probe offsets relative to quantised key (mutable global, set per variant)


def matches_pub(srv, prm, ireq, hh):
    pub = srv.pub
    out = []
    for r in range(prm.s):
        K, off = pub["K"][r], pub["off"][r]
        for eps in EPS:
            col = int(hh[r]) + eps - pub["kmin"][r]
            if 0 <= col < K and srv.theta[off + col, ireq] == 1:
                out.append((int(srv.theta[off + K + col, ireq]), int(srv.theta[off + 2 * K + col, ireq])))
    return out, int(srv.theta[2, ireq])


R.matches_pub = matches_pub
LAD = lambda n, f: tuple(0.5 * f ** r for r in range(n))
# name, prm overrides, var, eps list, needs-own-build (None = shared base build)
VARIANTS = [
    ("base (s=6, x2 radii, first radius)", None, {}, [0, 1]),
    ("all-radii", None, dict(allr=1), [0, 1]),
    ("all-radii, probes -1..2", None, dict(allr=1), [-1, 0, 1, 2]),
    ("all-radii, probes -2..3", None, dict(allr=1), [-2, -1, 0, 1, 2, 3]),
    ("oracle entry (upper bound)", None, dict(entry="oracle"), [0, 1]),
    ("s=12 x1.41 radii, first", dict(s=12, rho=LAD(12, 2 ** .5)), {}, [0, 1]),
    ("s=12 x1.41 radii, all-radii", dict(s=12, rho=LAD(12, 2 ** .5)), dict(allr=1), [0, 1]),
    ("s=12 two tables/scale, all-radii", dict(s=12, rho=LAD(6, 2) + LAD(6, 2)), dict(allr=1), [0, 1]),
    ("s=6 radii starting x2 larger, all-radii", dict(s=6, rho=tuple(1.0 * 2 ** r for r in range(6))), dict(allr=1), [0, 1]),
    ("s=6 radii x3 spacing, all-radii", dict(s=6, rho=LAD(6, 3)), dict(allr=1), [0, 1]),
]
D = load("sift", N, nq, 10, 0)
res = []
for sd in seeds:
    builds = {}
    for name, po, var, eps in VARIANTS:
        key = json.dumps(po, default=str)
        if key not in builds:
            kw = dict(N=D["N"], d=D["d"], m=M_CL, M=8, efc=100, k=10, E=E, s=6, Tg=12, Tb=2 * E, rho=LAD(6, 2), seed=sd)
            kw.update(po or {})
            builds.clear() if False else None
            prm = V.Params(**kw)
            t0 = time.time(); builds[key] = ServerPublic(D["X"], prm, procs=os.cpu_count()); print(f"[build] seed {sd} {key[:50]} {time.time()-t0:.0f}s", flush=True)
        srv = builds[key]
        EPS[:] = eps
        R.G.update(srv=srv, D=D)
        cfg = dict(mode="pub", prm=dict(E=E, Tb=2 * E, m=M_CL), var=var)
        with mp.get_context("fork").Pool(os.cpu_count()) as pool:
            r = R.evaluate(pool, srv, D, cfg, nq)
        srv.hnswlib_index.set_ef(E)
        lab, _ = srv.hnswlib_index.knn_query(D["Q"][:nq].astype(np.float32), k=10)
        lib = float(np.mean([len(set(l.tolist()) & set(g.tolist())) / 10 for l, g in zip(lab, D["gt_q"])]))
        res.append(dict(seed=sd, name=name, recall10=r["recall"][10], plain_hnswlib=lib, stats=r["stats"], secs=r["secs"]))
        print(f"seed {sd} {name:<42} recall@10={r['recall'][10]:.4f} (plain {lib:.4f}) empty={r['stats'].get('empty',0):.2f}", flush=True)
        json.dump(res, open(outp, "w"))
