"""Toy-size REAL execution of m-party GMW (XOR shares, Beaver bit triples, layer-by-layer openings) running the building blocks of the
two circuits (ripple adder over m shares, comparator, mux, tournament argmin).  Checks (1) correct results, (2) measured AND count and
AND depth against the formulas of tmpc.MGC."""
import math
import random

from tmpc import ceil_log2


class Wire:
    __slots__ = ("sh", "d")
    def __init__(self, sh, d=0): self.sh, self.d = sh, d


class GMW:
    def __init__(self, m, rng):
        self.m, self.rng, self.ands, self.maxd = m, rng, 0, 0

    def inp(self, bit):                         # a party XOR-shares its input bit
        s = [self.rng.randint(0, 1) for _ in range(self.m - 1)]
        s.append(bit ^ (sum(s) & 1))
        return Wire(s)

    def const(self, b):
        return Wire([b] + [0] * (self.m - 1))

    def xor(self, a, b):
        return Wire([x ^ y for x, y in zip(a.sh, b.sh)], max(a.d, b.d))

    def AND(self, a, b):                        # Beaver triple (u, v, w=uv) XOR-shared; open d = a^u, e = b^v
        m = self.m
        u = [self.rng.randint(0, 1) for _ in range(m)]; v = [self.rng.randint(0, 1) for _ in range(m)]
        U, V = sum(u) & 1, sum(v) & 1
        w = [self.rng.randint(0, 1) for _ in range(m - 1)]; w.append((U & V) ^ (sum(w) & 1))
        d = sum(x ^ y for x, y in zip(a.sh, u)) & 1
        e = sum(x ^ y for x, y in zip(b.sh, v)) & 1
        z = [w[i] ^ (d & v[i]) ^ (e & u[i]) for i in range(m)]
        z[0] ^= d & e
        self.ands += 1
        dep = max(a.d, b.d) + 1
        self.maxd = max(self.maxd, dep)
        return Wire(z, dep)

    def open(self, a):
        return sum(a.sh) & 1


def add(g, x, y):                               # ripple-carry adder mod 2^l: l ANDs, depth l (the last carry is not needed)
    out, c = [], g.const(0)
    for i, (a, b) in enumerate(zip(x, y)):
        s = g.xor(g.xor(a, b), c)
        out.append(s)
        if i < len(x) - 1:
            c = g.xor(c, g.AND(g.xor(a, c), g.xor(b, c)))
    return out


def less(g, x, y):                              # x < y: l ANDs, depth l
    lt = g.const(0)
    for a, b in zip(x, y):                      # LSB -> MSB
        lt = g.xor(lt, g.AND(g.xor(a, b), g.xor(b, lt)))   # = (a^b) ? b : lt
    return lt


def mux(g, s, x, y):                            # s ? x : y   (|x| ANDs, depth 1 after s)
    return [g.xor(b, g.AND(s, g.xor(a, b))) for a, b in zip(x, y)]


def num(g, v, l): return [g.inp((v >> i) & 1) for i in range(l)]
def val(g, ws): return sum(g.open(w) << i for i, w in enumerate(ws))


def main():
    rng = random.Random(1)
    for m, C, l1 in ((3, 7, 8), (4, 16, 9), (5, 11, 8)):
        lidx = max(1, math.ceil(math.log2(C)))
        g = GMW(m, rng)
        shares = [[rng.randrange(1 << l1) for _ in range(m)] for _ in range(C)]
        # 1. sum the m shares of each distance with a balanced adder tree, 2. tournament argmin, 3. one-hot decode
        items = []
        for c in range(C):
            parts = [num(g, s, l1) for s in shares[c]]
            while len(parts) > 1:
                nxt = [add(g, parts[i], parts[i + 1]) for i in range(0, len(parts) - 1, 2)]
                if len(parts) % 2: nxt.append(parts[-1])
                parts = nxt
            items.append((parts[0], [g.const((c >> i) & 1) for i in range(lidx)]))
        after_sum = g.ands
        while len(items) > 1:
            nxt = []
            for i in range(0, len(items) - 1, 2):
                (dx, ix), (dy, iy) = items[i], items[i + 1]
                s = less(g, dy, dx)             # y strictly smaller -> take y (ties keep lowest index)
                nxt.append((mux(g, s, dy, dx), mux(g, s, iy, ix)))
            if len(items) % 2: nxt.append(items[-1])
            items = nxt
        d_best, i_best = items[0]
        D = [sum(shares[c]) % (1 << l1) for c in range(C)]
        assert val(g, i_best) == min(range(C), key=lambda c: (D[c], c)), "argmin wrong"
        assert val(g, d_best) == min(D)
        formula_core = (C - 1) * (2 * l1 + lidx)
        got = g.ands
        print(f"m={m} C={C} l1={l1}: argmin correct; ANDs measured {got} vs model (adds {C*(m-1)*(l1-1)} + tournament {formula_core}) = {C*(m-1)*(l1-1)+formula_core}; "
              f"depth measured {g.maxd} vs model {ceil_log2(C)*(l1+1) + 2*ceil_log2(m)}")
        assert got == C * (m - 1) * (l1 - 1) + formula_core
        assert g.maxd <= ceil_log2(C) * (l1 + 1) + 2 * ceil_log2(m)
    print("OK: GMW toy execution matches the AND-count / depth model (AND count exact, depth is an upper bound)")


if __name__ == "__main__":
    main()
