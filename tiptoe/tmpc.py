"""Symmetric-MPC variant of the Tiptoe baseline: NO garbler, NO designated evaluator, nobody (not even client 1) holds more than its share.

Why: in the garbled-circuit version (tengine.py) the server garbles and client 1 evaluates.  Server + client 1 together know every wire
label, i.e. every intermediate value (the cluster, the scores): the security statement then needs "server and client 1 do not collude",
and client 1 receives the output.  Here the secret state (cluster one-hot e, the decrypted scores) lives only as XOR / additive shares
among ALL m clients and is processed by an m-party GMW protocol among the clients:

  * inputs: every client XOR-shares its input bits to the other clients (no OT needed).  The server's LWE result c (Z_{2^64}) is split
    by the server into m random additive shares r_i (sum = c), client i inputs v_i = r_i - H s_i; the circuit adds the m values.  The
    server takes no part in the MPC.
  * AND gates: Beaver bit triples among m parties from silent correlated OT (Ferret, calibrated in ../calib): m(m-1) COTs per AND, offline.
    Online: one broadcast round per AND layer (each party sends its two opened bits to the m-1 others).
  * argmin_cluster output = XOR-shared one-hot bits, converted by B2A (OT-based multiplications) into additive shares in Z_{2^lt} for
    the Beaver outer product; rank_topk output = k ids as XOR shares, opened to ALL clients.
  Trust: semi-honest, any m-1 clients (+ the server) learn nothing beyond the k ids.  (Same all-clients-collude caveat as tiptoe/README.)
  Price: GMW needs one round per AND layer; the circuit depth is computed here exactly for ripple-carry adders/comparators, the
  tournament argmin and a merge-tree top-k, and checked by really running GMW on toy sizes (tmpc_check.py)."""
import math
import time

import _path  # noqa: F401
from gc_model import bits
from tgc import TGC, topk_network_comparators
from tengine import TSecure, TMeter

COT_BYTES = 0.1917 + 0.125      # Ferret silent COT (calibrated) + 1-bit correction per bit-triple cross term
B2A_OT_ONLINE_BYTES = 7         # per chosen-message OT of an lt<=24-bit payload from a preprocessed ROT (2 payloads + choice correction)


def ceil_log2(x):
    return 0 if x <= 1 else (x - 1).bit_length()


def sort_layers(n):
    p = ceil_log2(n)
    return p * (p + 1) // 2


class MGC(TGC):
    """AND count and AND depth of the two circuits when run by m-party GMW (no wrapper, no output masks, boolean inputs)."""

    def topk_layers(self):
        R, k = self.R, self.prm.k
        g = math.ceil(R / k)
        return sort_layers(k) + ceil_log2(g) * (1 + ceil_log2(k))      # sort groups of k, then a binary merge tree (top-k of two sorted k-lists)

    def cost(self, name, n_open_out):
        p, m = self.prm, self.m
        if name == "argmin_cluster":
            adds = p.C * (m - 1) * (self.l1 - 1)                        # sum of the m shares of every distance (ripple adder: l-1 ANDs mod 2^l)
            core = (p.C - 1) * (2 * self.l1 + self.lidx) + p.C * self.lidx
            depth = ceil_log2(p.C) * (self.l1 + 1) + 2 * ceil_log2(m) + ceil_log2(self.lidx)   # adder carries pipeline into the first compare (toy-verified)
            in_cl = p.C * self.l1
            b2a_ots = 2 * p.C * (m - 1)
        else:
            adds = self.R * self.E * (m - 1) * 63                       # sum of the m 64-bit values v_i = r_i - H s_i
            core = self.R * self.ls + topk_network_comparators(self.R, p.k) * self.cas(self.lid)
            depth = 64 + 2 * ceil_log2(m) + self.ls + self.topk_layers() * (self.ls + 1)
            in_cl = self.R * self.E * 64
            b2a_ots = 0
        return dict(ands=adds + core, core=core, io=adds, depth=depth, in_bits_per_client=in_cl, b2a_ots=b2a_ots, open_out=n_open_out)


class TSecureMPC(TSecure):
    def __init__(self, srv, seed):
        super().__init__(srv, seed)
        self.mgc = MGC(self.prm, srv)

    def meter_gc(self, name, n_open_out):          # same call sites as the GC variant; here it meters the GMW execution
        mt, m, prm, srv = self.mt, self.m, self.prm, self.srv
        c = self.mgc.cost(name, n_open_out)
        g = mt.gc[name]
        g["calls"] += 1
        for k in ("ands", "core", "io", "depth", "in_bits_per_client", "b2a_ots"):
            g[k] += c[k]
        pairs = [(i, j) for i in range(1, m + 1) for j in range(1, m + 1) if i != j]
        if name == "rank_topk":                    # server splits c into m additive shares, one per client
            for i in range(1, m + 1):
                mt.send("srv_share", 0, i, srv.mc * self.mgc.E * 8)
            mt.flights("srv_share", 1)
        for i, j in pairs:
            mt.send("mpc_input", i, j, c["in_bits_per_client"] / 8)           # XOR shares of the inputs
            mt.send("mpc_and", i, j, c["ands"] * 2 / 8)                       # opened (d, e) bits of every AND gate
            mt.send("mpc_triple", i, j, c["ands"] * COT_BYTES)                # offline: one bit-COT per ordered pair per AND
            if c["b2a_ots"]:
                mt.send("mpc_b2a", i, j, c["b2a_ots"] * B2A_OT_ONLINE_BYTES / len(pairs))
                mt.send("mpc_b2a_rot", i, j, c["b2a_ots"] * COT_BYTES / len(pairs))
        mt.flights("mpc_input", 1)
        mt.flights("mpc_and", c["depth"])
        if c["b2a_ots"]:
            mt.flights("mpc_b2a", 2 * ceil_log2(m))
        mt.cnt["cot"] += c["ands"] * m * (m - 1)
        mt.cnt["b2a_ots"] += c["b2a_ots"]
        mt.cnt["and_depth"] += c["depth"]

    def finish_output(self):
        """the k ids come out as XOR shares and are opened to ALL clients (nobody forwards)"""
        m, prm = self.m, self.prm
        for i in range(1, m + 1):
            for j in range(1, m + 1):
                if i != j:
                    self.mt.send("output", i, j, math.ceil(prm.k * self.mgc.lid / 8))
        self.mt.flights("output", 1)
        for i in range(1, m + 1):
            self.learned[i].append(("top-k ids", prm.k))


def run_query_mpc(srv, q, seed):
    sec = TSecureMPC(srv, seed)
    t0 = time.perf_counter()
    res = sec.search(q)
    return res, sec.mt, time.perf_counter() - t0
