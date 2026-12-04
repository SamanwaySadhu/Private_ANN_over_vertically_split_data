"""Campaign driver (idempotent: every step is skipped when its output exists).
  python campaign.py DS N --main "M,efc,E,s,Tg,nperf;..." --panther "u;..." --tiptoe "C,dup,bits;..." [--ks]
Registers every finished run in results/campaign/index.json (read by build_master_excel.py)."""
import argparse, json, os, re, subprocess, sys, time
NOKS = "--noks" in sys.argv
PY = os.path.expanduser("~/miniconda3/envs/ann/bin/python")
ROOT = os.path.dirname(os.path.abspath(__file__))
IDX = os.path.join(ROOT, "results/campaign/index.json")
os.makedirs(os.path.dirname(IDX), exist_ok=True)


def sh(cmd, cwd=ROOT, log=None):
    t0 = time.time(); print("[run]", cmd, flush=True)
    r = subprocess.run(cmd, shell=True, cwd=cwd, stdout=open(log, "w") if log else None, stderr=subprocess.STDOUT)
    print(f"[done] rc={r.returncode} {time.time() - t0:.0f}s", flush=True)
    return r.returncode


def register(rec):
    idx = json.load(open(IDX)) if os.path.exists(IDX) else []
    idx = [r for r in idx if r["tag"] != rec["tag"]] + [rec]
    json.dump(idx, open(IDX, "w"), indent=1)


def recall_sweep(kind, ds, N, extra, ks, outp):
    if NOKS:
        return {}
    """accuracy-only runs at k = 10,20,50,100 (baselines return exactly k results)"""
    res = json.load(open(outp)) if os.path.exists(outp) else {}
    for k in ks:
        if str(k) in res:
            continue
        d = "panther" if kind == "panther" else "tiptoe"
        script = "pbench.py" if kind == "panther" else "tbench.py"
        log = f"{ROOT}/results/campaign/sweep_{kind}_{ds}_{N}_k{k}.log"
        sh(f"{PY} {script} --dataset {ds} --N {N} --m 4 --k {k} --nq 1000 {extra}", cwd=f"{ROOT}/{d}", log=log)
        mm = re.findall(r"recall@\d+ = ([0-9.]+)", open(log).read())
        if mm:
            res[str(k)] = float(mm[-1])
            json.dump(res, open(outp, "w"))
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ds"); ap.add_argument("N", type=int)
    ap.add_argument("--main", default=""); ap.add_argument("--panther", default=""); ap.add_argument("--tiptoe", default="")
    ap.add_argument("--nq", type=int, default=1000)
    ap.add_argument("--noks", action="store_true", help="skip the recall@20/50/100 sweeps of the baselines (recall@10 only)")
    a = ap.parse_args(); ds, N = a.ds, a.N
    R = f"{ROOT}/results"
    for spec in filter(None, a.main.split(";")):
        M, efc, E, s, Tg, nperf = [int(x) for x in spec.split(",")]
        base = f"{ds}_N{N}_m4_E{E}_pub"
        tag = base if (M, efc, s, Tg) == (8, 100, 6, 12) else f"{ds}_N{N}_m4_M{M}_efc{efc}_s{s}_Tg{Tg}_E{E}_pub"
        if not os.path.exists(f"{R}/{tag}.json"):
            sh(f"{PY} bench.py --dataset {ds} --N {N} --nq {a.nq} --nperf {nperf} --m 4 --M {M} --efc {efc} --E {E} --s {s} --Tg {Tg} --mode pub --threads '' --tag {tag}", log=f"{R}/log_{tag}.txt")
        if os.path.exists(f"{R}/{tag}.json"):
            if not os.path.exists(f"{R}/detail_{tag}.json"):
                sh(f"{PY} detail_bench.py {tag}", log=f"{R}/log_detail_{tag}.txt")
            if not os.path.exists(f"{R}/breakdown_{tag}.json"):
                sh(f"{PY} mask_model.py {tag}", log=f"{R}/log_mask_{tag}.txt")
            register(dict(ds=ds, N=N, proto="main", variant=f"M={M},efc={efc},E={E},s={s},Tg={Tg}", tag=tag, path=f"results/{tag}.json",
                          params=dict(M=M, efc=efc, E=E, s=s, Tg=Tg)))
    for spec in filter(None, a.panther.split(";")):
        u = int(spec)
        for mode in ("reveal", "shared"):
            tag = f"panther{'_shared' if mode == 'shared' else ''}_{ds}_N{N}_m4_u{u}"
            if not os.path.exists(f"{ROOT}/panther/results/{tag}.json"):
                sh(f"{PY} pbench.py --dataset {ds} --N {N} --m 4 --u {u} --nq {a.nq} --nperf 8 --mode {mode} --tag {tag}", cwd=f"{ROOT}/panther", log=f"{ROOT}/panther/results/log_{tag}.txt")
            if os.path.exists(f"{ROOT}/panther/results/{tag}.json"):
                ks = recall_sweep("panther", ds, N, f"--sweep_u {u}", (20, 50, 100), f"{R}/campaign/ks_{tag}.json")
                register(dict(ds=ds, N=N, proto="panther-" + mode, variant=f"u={u}", tag=tag, path=f"panther/results/{tag}.json", params=dict(u=u), ks=ks))
    for spec in filter(None, a.tiptoe.split(";")):
        C, dup, bits = spec.split(","); C = int(C); dup = float(dup); bits = int(bits)
        for mode in ("gc", "gmw"):
            tag = f"tiptoe{'mpc' if mode == 'gmw' else ''}_{ds}_N{N}_m4_C{C}_dup{dup}_b{bits}"
            if not os.path.exists(f"{ROOT}/tiptoe/results/{tag}.json"):
                sh(f"{PY} tbench.py --dataset {ds} --N {N} --m 4 --C {C} --dup {dup} --bits {bits} --nq {a.nq} --nperf 8 --mode {mode} --tag {tag}", cwd=f"{ROOT}/tiptoe", log=f"{ROOT}/tiptoe/results/log_{tag}.txt")
            if os.path.exists(f"{ROOT}/tiptoe/results/{tag}.json"):
                ks = recall_sweep("tiptoe", ds, N, f"--C {C} --dup {dup} --sweep_bits {bits}", (20, 50, 100), f"{R}/campaign/ks_{tag}.json")
                register(dict(ds=ds, N=N, proto="tiptoe-" + mode, variant=f"C={C},dup={dup},bits={bits}", tag=tag, path=f"tiptoe/results/{tag}.json", params=dict(C=C, dup=dup, bits=bits), ks=ks))


if __name__ == "__main__":
    main()
