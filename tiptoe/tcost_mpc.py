"""Cost model of the symmetric-MPC (GMW among the m clients) Tiptoe variant.  Same calibrations / conventions as tcost.py.
ONLINE : local distances -> GMW argmin among clients -> B2A -> Beaver outer-product opening -> upload of LWE ciphertext shares ->
         server scan -> server sends one additive share of c to each client -> GMW decrypt+top-k -> ids opened to all clients.
         latency = server compute + client compute (all clients identical, in parallel) + flights*RTT/2 + max-party bytes / BW.
OFFLINE: RLWE tokens, A*s_i, outer-product Beaver triples (as before) + GMW bit-triples from silent COT (Ferret, calibrated):
         m(m-1) COTs per AND gate, i.e. 2(m-1) COT roles per AND per client; no garbling, no GC tables.
Assumption (not calibrated): local GMW work per AND gate = AND_NS ns per party per core (bit-packed AND/XOR on opened words)."""
import math

import numpy as np

import _path  # noqa: F401
from tcost import he_for, scan_cal, scaled, mean_meters, ferret, Cfg, load_cal   # noqa: F401

AND_NS = 2.0


def evaluate_mpc(res, he, gc, cfg):
    m = res["args"]["m"]; n = m + 1
    mt = mean_meters(res); sh = mt["shape"]
    S, C = cfg.S, cfg.C
    K = scan_cal(); f_rate, f_bytes = ferret()
    Hr, Hm = he_for(he, 2), he_for(he, n)
    sR = scaled(Hr, sh["rlwe_n"], sh["rlwe_logq"]); slots = Hm["slots"]
    ands = sum(g["ands"] for g in mt["gc"].values())
    b2a = mt["cnt"]["b2a_ots"]
    Cc, d, Rr, limbs = sh["C"], sh["d"], sh["mc"], sh["limbs"]
    # ---- bytes (online by party/category; offline by party) --------------------------------------------------------------
    on, off = np.zeros(n), np.zeros(n)
    bycat = {}; offcat = {}
    for k in set(mt["sent"]) | set(mt["recv"]):
        ph, cat = k.split("|")
        tot = np.array(mt["sent"].get(k, np.zeros(n))) + np.array(mt["recv"].get(k, np.zeros(n)))
        if ph == "online":
            bycat[cat] = tot; on += tot
        else:
            offcat[cat] = tot
    # ---- online compute --------------------------------------------------------------------------------------------------
    scan_rank_B = Cc * Rr * d + m * (Cc * d + Cc) * 8
    scan_id_B = (limbs + 1) * Rr * Cc * 2
    t_srv = {"scan_rank": scan_rank_B / K["int8_Bps"] / S, "scan_id": scan_id_B / K["int16_Bps"] / S}
    t_loc = (3 * Cc * d + Cc * d) / 1e9 / C
    t_cl = {"gmw_local_and_xor": ands * AND_NS * 1e-9 / C, "b2a_ot": b2a / gc["ot_per_s"] / C, "local_ring_ops": t_loc}
    on_srv, on_cl = sum(t_srv.values()), sum(t_cl.values())
    flights = sum(v for k, v in mt["fl"].items() if k.startswith("online|"))
    t_rounds = flights * cfg.rtt / 2
    t_bw = max(on[0] / cfg.sbw, float(np.max(on[1:])) / cfg.bw)
    R = dict(latency_s=on_srv + on_cl + t_rounds + t_bw, latency_compute_server_s=on_srv, latency_compute_client_s=on_cl,
             latency_rounds_s=t_rounds, latency_transfer_s=t_bw, latency_comm_s=t_rounds + t_bw, flights=flights, rtts=flights / 2,
             online_bytes_server=float(on[0]), online_bytes_client=[float(x) for x in on[1:]],
             bytes_by_cat={k: [float(x) for x in v] for k, v in bycat.items()},
             ands=float(ands), and_depth=mt["cnt"]["and_depth"], t_server_parts=t_srv, t_client_parts=t_cl,
             gc_by_circuit={k: dict(calls=g["calls"], ands=g["ands"], core=g["core"], io=g["io"], depth=g["depth"]) for k, g in mt["gc"].items()},
             flights_by_cat={k.split("|")[1]: v for k, v in mt["fl"].items() if k.startswith("online|")}, shape=sh)
    # ---- offline ---------------------------------------------------------------------------------------------------------
    o = {}
    keep = 0.5 if sh["drop_low"] else 1.0
    tok_cts = sh["tok_cts_rank"] + sh["tok_cts_id"]
    ops = tok_cts * sh["lwe_n"] * keep
    o["token_server_s"] = m * ops * (sR["ct_pt"] + sR["add"]) / S
    o["token_client_s"] = (sh["lwe_n"] * sR["enc"] + tok_cts * keep * sR["dec"]) / C
    o["lwe_mask_client_s"] = (Cc * d + Cc) * sh["lwe_n"] / K["mac_ps"] / C
    tok_up = sh["lwe_n"] * sh["ct_bytes"]; tok_dn = tok_cts * sh["ct_bytes"] * keep
    o["token_bytes_client"] = tok_up + tok_dn
    o["token_transfer_s"] = max(m * (tok_up + tok_dn) / cfg.sbw, (tok_up + tok_dn) / cfg.bw)
    cot_roles_client = 2 * (m - 1) * ands + (2 * b2a / m)           # bit-COT roles per client (GMW triples + B2A ROTs)
    o["cot_total"] = ands * m * (m - 1)
    o["gmw_triple_client_s"] = cot_roles_client / f_rate / C
    o["gmw_triple_bytes_client"] = float(max((offcat.get("mpc_triple", np.zeros(n)) + offcat.get("mpc_b2a_rot", np.zeros(n)))[1:]))
    o["gmw_triple_transfer_s"] = o["gmw_triple_bytes_client"] / cfg.bw
    tri = mt["cnt"]["triples"]; nb = math.ceil(tri / slots)
    o["triples"] = tri
    o["triple_server_s"] = nb * (Hm["t_ct_ct"] + 2 * (n - 1) * Hm["t_add"]) / S
    o["triple_client_s"] = nb * (3 * Hm["t_enc"] + Hm["t_pdec_main"]) / C
    o["triple_bytes_client"] = nb * (3 * Hm["ct_bytes"] + Hm["ct_mult_bytes"] + Hm["pdec_bytes"])
    o["offline_server_s"] = o["token_server_s"] + o["triple_server_s"]
    o["offline_client_s"] = o["token_client_s"] + o["lwe_mask_client_s"] + o["gmw_triple_client_s"] + o["triple_client_s"]
    o["offline_bytes_client"] = o["token_bytes_client"] + o["gmw_triple_bytes_client"] + o["triple_bytes_client"]
    o["offline_total_latency_s"] = (o["token_server_s"] + o["token_client_s"] + o["lwe_mask_client_s"] + o["token_transfer_s"] +
                                    o["triple_server_s"] + o["triple_client_s"] + o["gmw_triple_client_s"] + o["gmw_triple_transfer_s"])
    Rr_, lw = Rr, sh["lwe_n"]
    o["setup_hint_macs"] = (Rr_ * Cc * d + (limbs + 1) * Rr_ * Cc) * lw
    o["setup_hint_server_s"] = o["setup_hint_macs"] / K["mac_ps"] / S
    o["setup_hint_bytes"] = (Rr_ + (limbs + 1) * Rr_) * lw * 8
    o["setup_centroid_download_bytes"] = Cc * d
    R["offline"] = o
    return R
