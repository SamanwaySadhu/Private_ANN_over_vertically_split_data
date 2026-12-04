"""Real ANN benchmark datasets (TEXMEX SIFT1M / GIST1M) as integer-valued vectors for the
fixed-point MPC protocol, with exact ground truth for recall@k."""
import os
import numpy as np

DATA_ROOT = os.environ.get("ANN_DATA", os.path.expanduser("~/ann_data"))
SHM_ROOT = os.environ.get("ANN_SHM", "/dev/shm/ann_data")     # RAM-backed copy for the big subsets (root disk is nearly full)
FILES = {
    "sift": ("sift/sift/sift_base.fvecs", "sift/sift/sift_query.fvecs"),
    "gist": ("gist/gist/gist_base.fvecs", "gist/gist/gist_query.fvecs"),
    # Deep1B (Yandex .fbin: int32 n, int32 d, float32 data). Only the first 1M base vectors are stored locally (Deep1M).
    "deep": ("deep/base.1M.fbin", "deep/query.public.10K.fbin"),
    "bigann": ("bigann/base.10M.u8bin", "bigann/query.public.10K.u8bin"),     # BIGANN SIFT descriptors, uint8, d=128
    "mnist": ("mnist/train-images-idx3-ubyte", "mnist/t10k-images-idx3-ubyte"),  # 60k x 784, uint8
}
# larger Deep subsets are stored in SHM_ROOT; the biggest file present is used (read_fbin(n=N) takes the first N vectors)
for _n in ("100M", "50M", "20M", "10M", "5M", "2M"):
    if os.path.exists(os.path.join(SHM_ROOT, f"deep/base.{_n}.fbin")):
        FILES["deep"] = (f"deep/base.{_n}.fbin", "deep/query.public.10K.fbin"); break
for _n in ("100M", "50M", "20M", "10M", "5M", "2M"):
    if os.path.exists(os.path.join(SHM_ROOT, f"bigann/base.{_n}.u8bin")):
        FILES["bigann"] = (f"bigann/base.{_n}.u8bin", "bigann/query.public.10K.u8bin"); break


def _path(rel):
    for root in (SHM_ROOT, DATA_ROOT):
        p = os.path.join(root, rel)
        if os.path.exists(p):
            return p
    return os.path.join(DATA_ROOT, rel)


def read_u8bin(path, n=None):
    d = int(np.fromfile(path, dtype=np.int32, count=2)[1])
    cnt = -1 if n is None else n * d
    return np.fromfile(path, dtype=np.uint8, count=cnt, offset=8).reshape(-1, d).astype(np.float32)


def read_idx(path, n=None):
    """MNIST idx3-ubyte images -> (n, 784) float32."""
    a = np.fromfile(path, dtype=np.uint8, offset=16)
    a = a.reshape(-1, 784)
    return (a if n is None else a[:n]).astype(np.float32)


def read_fbin(path, n=None):
    d = int(np.fromfile(path, dtype=np.int32, count=2)[1])
    cnt = None if n is None else n * d
    return np.fromfile(path, dtype=np.float32, count=-1 if cnt is None else cnt, offset=8).reshape(-1, d)


def read_fvecs(path, n=None):
    raw = np.memmap(path, dtype=np.int32, mode="r")
    d = int(raw[0])
    mat = raw.reshape(-1, d + 1)
    if n is not None:
        mat = mat[:n]
    return np.ascontiguousarray(mat[:, 1:]).view(np.float32)


def exact_knn(X, Q, k, chunk=100, block=2_000_000):
    """Exact k-NN ids (0-based, ascending distance): BLAS float64 over base blocks, running top-k merge (works for N=1e8)."""
    N = len(X)
    out = np.empty((len(Q), k), np.int64)
    Qd = Q.astype(np.float64)
    bd = np.full((len(Q), k), np.inf); bi = np.zeros((len(Q), k), np.int64)
    for b0 in range(0, N, block):
        Xb = X[b0:b0 + block].astype(np.float64)
        xn = (Xb ** 2).sum(1)
        for s in range(0, len(Q), chunk):
            dd = xn[None, :] - 2 * Qd[s:s + chunk] @ Xb.T
            kk = min(k, dd.shape[1])
            idx = np.argpartition(dd, kk - 1, axis=1)[:, :kk]
            cd = np.take_along_axis(dd, idx, 1)
            alld = np.concatenate([bd[s:s + chunk], cd], 1); alli = np.concatenate([bi[s:s + chunk], idx + b0], 1)
            o = np.argsort(alld, 1, kind="stable")[:, :k]
            bd[s:s + chunk] = np.take_along_axis(alld, o, 1); bi[s:s + chunk] = np.take_along_axis(alli, o, 1)
    return bi


def load(name, N, nq, k=10, seed=0, subsample="first"):
    """Returns dict with
         Xf, Qf : original float32 vectors (what the literature measures recall against)
         X, Q   : int64 vectors in [0,255] used by the protocol (SIFT: as is; GIST: global 8-bit quantisation)
         gt_f, gt_q : exact top-k ids (0-based) w.r.t. float / quantised data."""
    bpath, qpath = (_path(f) for f in FILES[name])
    rd = {"deep": read_fbin, "bigann": read_u8bin, "mnist": read_idx}.get(name, read_fvecs)
    Xf = rd(bpath, None if subsample != "first" else N)
    if subsample == "random":
        rng = np.random.default_rng(seed)
        Xf = Xf[np.sort(rng.choice(len(Xf), N, replace=False))]
    Qf = rd(qpath, nq)
    if name in ("sift", "bigann", "mnist"):
        X, Q, scale = Xf.astype(np.int64), Qf.astype(np.int64), 1.0
    elif name == "deep":                       # signed floats: global affine map to [0,255] (distances scale uniformly)
        lo = float(Xf.min())
        scale = 255.0 / (float(Xf.max()) - lo)
        X = np.clip(np.rint((Xf - lo) * scale), 0, 255).astype(np.int64)
        Q = np.clip(np.rint((Qf - lo) * scale), 0, 255).astype(np.int64)
    else:
        scale = 255.0 / float(Xf.max())
        X = np.clip(np.rint(Xf * scale), 0, 255).astype(np.int64)
        Q = np.clip(np.rint(Qf * scale), 0, 255).astype(np.int64)
    # exact ground truth is expensive for large N: cache it (RAM-backed dir) keyed by everything it depends on
    cdir = os.path.join(SHM_ROOT, "gt_cache"); cf = os.path.join(cdir, f"{name}_N{len(X)}_nq{len(Q)}_k{k}_{subsample}_s{seed}.npz")
    try:
        z = np.load(cf); gt_f, gt_q = z["gt_f"], z["gt_q"]
    except Exception:
        gt_f, gt_q = exact_knn(Xf, Qf, k), exact_knn(X, Q, k)
        try:
            os.makedirs(cdir, exist_ok=True); np.savez(cf, gt_f=gt_f, gt_q=gt_q)
        except Exception:
            pass
    return dict(name=name, N=len(X), d=X.shape[1], Xf=Xf, Qf=Qf, X=X, Q=Q, scale=scale, gt_f=gt_f, gt_q=gt_q)
