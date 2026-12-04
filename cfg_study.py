"""GIST subset: secure-protocol emulation (pub LSH, base vs all-radii) vs plain hnswlib over (M,efc,E). usage: N nq out.json dataset"""
import json, multiprocessing as mp, os, sys, time
import numpy as np
import vsann as V, recall_study as R
from datasets import load
from server_pub import ServerPublic
N, nq, outp = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
D = load(sys.argv[4], N, nq, 10, 0)
CF = json.loads(os.environ.get("CF", "[[8,100],[16,100],[16,200],[32,200],[32,400],[64,400]]"))
Es = [64,128,256]
res = []
for M, efc in CF:
    prm = V.Params(N=D["N"], d=D["d"], m=4, M=M, efc=efc, k=10, E=64, s=6, Tg=12, Tb=128, rho=tuple(0.5*2**r for r in range(6)), seed=0)
    t0 = time.time(); srv = ServerPublic(D["X"], prm, procs=os.cpu_count()); bt = time.time()-t0
    R.G.update(srv=srv, D=D)
    for E in Es:
        for name, var in (("base", {}), ("all-radii", dict(allr=1))):
            cfg = dict(mode="pub", prm=dict(E=E, Tb=2*E, m=4), var=var)
            with mp.get_context("fork").Pool(os.cpu_count()) as pool:
                r = R.evaluate(pool, srv, D, cfg, nq)
            srv.hnswlib_index.set_ef(E)
            lab,_ = srv.hnswlib_index.knn_query(D["Q"][:nq].astype(np.float32), k=10)
            lib = float(np.mean([len(set(l.tolist()) & set(g.tolist()))/10 for l,g in zip(lab, D["gt_q"])]))
            res.append(dict(M=M, efc=efc, E=E, variant=name, secure=r["recall"][10], plain=lib, build_s=bt))
            print(M, efc, E, name, round(r["recall"][10],4), round(lib,4), flush=True)
            json.dump(res, open(outp,"w"))
