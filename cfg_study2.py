"""Hyper-parameter study (accuracy only; plain emulation == secure protocol): recall@{10,20,50,100} of the full final beam.
usage: cfg_study2.py DATASET N NQ OUT.json     env CF='[[M,efc,s,Tg],...]'  ES='[64,128,256]'
Recall is vs exact float kNN (paper style) and vs exact kNN of the 8-bit data."""
import dataclasses, json, multiprocessing as mp, os, sys, time
import numpy as np
import vsann as V, recall_study as R
from datasets import load
from server_pub import ServerPublic
name, N, nq, outp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
D = load(name, N, nq, 100, 0)
CF = json.loads(os.environ.get("CF", "[[8,100,6,12],[16,200,6,12],[32,200,6,12],[16,200,8,12],[16,200,10,20]]"))
Es = json.loads(os.environ.get("ES", "[64,128,256]"))
KS = (10, 20, 50, 100)
res = []
if os.path.exists(outp):
    res = json.load(open(outp))
done = {(r["M"], r["efc"], r["s"], r["Tg"], r["E"]) for r in res}
for M, efc, s, Tg in CF:
    if all((M, efc, s, Tg, E) in done for E in Es):
        continue
    prm = V.Params(N=D["N"], d=D["d"], m=4, M=M, efc=efc, k=10, E=64, s=s, Tg=Tg, Tb=128,
                   rho=tuple(0.5 * 2 ** r for r in range(s)), seed=0)
    t0 = time.time(); srv = ServerPublic(D["X"], prm, procs=os.cpu_count()); bt = time.time() - t0
    R.G.update(srv=srv, D=D)
    print(f"[build] M={M} efc={efc} s={s} Tg={Tg} {bt:.0f}s U={srv.U}", flush=True)
    for E in Es:
        cfg = dict(mode="pub", prm=dict(E=E, Tb=2 * E, m=4), var={})
        with mp.get_context("fork").Pool(min(256, os.cpu_count())) as pool:
            out = pool.map(R._work, [(qi, cfg) for qi in range(nq)], chunksize=2)
        beams = [o[1][0] for o in out]
        rec = {}
        for k in KS:
            if k > E:
                continue
            rec[f"f{k}"] = float(np.mean([len(set(x - 1 for x in beams[i][:k]) & set(D["gt_f"][i][:k].tolist())) / k for i in range(nq)]))
            rec[f"q{k}"] = float(np.mean([len(set(x - 1 for x in beams[i][:k]) & set(D["gt_q"][i][:k].tolist())) / k for i in range(nq)]))
        srv.hnswlib_index.set_ef(E)
        lab, _ = srv.hnswlib_index.knn_query(D["Q"][:nq].astype(np.float32), k=min(E, 100))
        for k in KS:
            if k <= E:
                rec[f"plain{k}"] = float(np.mean([len(set(lab[i][:k].tolist()) & set(D["gt_q"][i][:k].tolist())) / k for i in range(nq)]))
        res.append(dict(M=M, efc=efc, s=s, Tg=Tg, E=E, build_s=bt, **rec))
        print(f"  E={E} " + " ".join(f"f{k}={rec.get(f'f{k}', float('nan')):.3f}" for k in KS) + f" | plain10={rec['plain10']:.3f}", flush=True)
        json.dump(res, open(outp, "w"))
