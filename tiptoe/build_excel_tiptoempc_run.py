"""Excel: Tiptoe baseline with symmetric MPC (GMW among the m clients; no client sees the cluster / scores; ids opened to all),
Deep1M, 4-bit, m=4, plus a side-by-side with the garbled-circuit variant (client 1 = evaluator)."""
import json, math, os, sys
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
import _path  # noqa: F401
from tcost import Cfg, evaluate, load_cal
from tcost_mpc import evaluate_mpc, AND_NS

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1]  # RUN_TAG env = tiptoempc json tag (GC twin = tag without "mpc")
_unused =  os.path.join(os.path.dirname(HERE), "Deep1M_tiptoe_mpc_breakdown.xlsx")
CFGS = {"srv64_cl8": Cfg(0.1, 10000), "srv448_cl448": Cfg(0.1, 10000, server_cores=448, client_cores=448), "srv448_cl448_WAN50ms_320Mbps": Cfg(50, 320, server_cores=448, client_cores=448)}
WAN = Cfg(40, 1000)
he, gc = load_cal()
HDR = PatternFill("solid", fgColor="DDE6F3")
wb = Workbook(); first = [True]

def sheet(name, header, rows, widths=None):
    ws = wb.active if first[0] else wb.create_sheet()
    first[0] = False; ws.title = name
    ws.append(header)
    for c in ws[1]:
        c.font = Font(bold=True); c.fill = HDR; c.alignment = Alignment(wrap_text=True, vertical="top")
    for r in rows: ws.append(r)
    for i in range(1, len(header) + 1):
        ws.column_dimensions[get_column_letter(i)].width = (widths or {}).get(i, 16)
    ws.freeze_panes = "A2"

MB = lambda x: round(x / 1e6, 3)
ld = lambda p: json.load(open(os.path.join(HERE, "results", p)))
runs, gcruns = {}, {}
for m in (4,):
    r = ld(os.environ["RUN_TAG"] + ".json"); g = ld(os.environ["RUN_TAG"].replace("tiptoempc_", "tiptoe_", 1) + ".json")
    for cn, cfg in CFGS.items():
        runs[(m, cn)] = (r, evaluate_mpc(r, he, gc, cfg)); gcruns[(m, cn)] = (g, evaluate(g, he, gc, cfg))
    runs[(m, "WAN")] = (r, evaluate_mpc(r, he, gc, WAN)); gcruns[(m, "WAN")] = (g, evaluate(g, he, gc, WAN))

# ---- Summary
rows = []
for (m, cn), (r, x) in runs.items():
    if cn == "WAN": continue
    o = x["offline"]; b = r["server_build"]["times"]
    rows.append([m, cn, round(r["accuracy"]["recall_secure_vs_float_gt"], 4), round(b["total"], 1), round(o["setup_hint_server_s"], 2),
                 round(o["offline_server_s"], 3), round(o["offline_client_s"], 3), round(o["offline_total_latency_s"], 3), MB(o["offline_bytes_client"]),
                 round(x["latency_compute_server_s"], 4), round(x["latency_compute_client_s"], 4), round(x["latency_s"], 4),
                 MB(x["online_bytes_server"]), MB(max(x["online_bytes_client"])), int(x["flights"]), math.ceil(x["rtts"]), int(x["and_depth"])])
sheet("Summary", ["m clients", "cores config", "recall@10", "Preprocessing: server build (s)", "Preprocessing: hint H=M*A (s)",
                  "Offline server compute / query (s)", "Offline compute / client (s)", "Offline latency / query (s)", "Offline comm / client (MB)",
                  "Online server compute (s)", "Online compute / client (s) (all clients identical)", "Online latency / query (s) [LAN 10Gbps, 0.1ms]",
                  "Online comm server (MB)", "Online comm / client (MB)", "Online flights", "Online round trips", "GMW AND depth (total)"], rows)

# ---- Server vs Client
rows = []
for (m, cn), (r, x) in runs.items():
    if cn == "WAN": continue
    o = x["offline"]; b = r["server_build"]["times"]
    on_b = {}
    for k, v in x["bytes_by_cat"].items():
        for i, bv in enumerate(v): on_b[i] = on_b.get(i, 0) + bv
    def add(phase, party, comp, comm, note=""): rows.append([m, cn, phase, party, round(comp, 6), MB(comm), note])
    add("Preprocessing (one-time)", "Server", b["total"] + o["setup_hint_server_s"], m * o["setup_centroid_download_bytes"], "build %.1fs + hint %.1fs" % (b["total"], o["setup_hint_server_s"]))
    for i in range(1, m + 1): add("Preprocessing (one-time)", f"Client {i}", 0, o["setup_centroid_download_bytes"], "downloads public centroids")
    add("Offline (per query)", "Server", o["offline_server_s"], m * (o["token_bytes_client"] + o["triple_bytes_client"]), "RLWE tokens (m clients) + HE Beaver-triple evaluation; no garbling, no GC tables")
    for i in range(1, m + 1):
        add("Offline (per query)", f"Client {i}", o["offline_client_s"], o["offline_bytes_client"], "token enc/dec + A*s_i + HE triple share + GMW bit-triples (silent COT) -- identical for every client")
    add("Online (per query)", "Server", x["latency_compute_server_s"], on_b[0], "scan M, scan M_id; sends one additive share of c to each client; NOT a party of the MPC")
    for i in range(1, m + 1):
        add("Online (per query)", f"Client {i}", x["latency_compute_client_s"], on_b[i], "GMW (argmin, decrypt+top-k), B2A, local ops -- identical for every client")
    add("Online (per query)", "Network", x["latency_comm_s"], 0, "%d flights = %d round trips; rounds %.4fs + transfer %.4fs" % (x["flights"], math.ceil(x["rtts"]), x["latency_rounds_s"], x["latency_transfer_s"]))
sheet("Server vs Client", ["m clients", "cores config", "Phase", "Party", "Compute time (s)", "Communication sent+recv (MB)", "Notes"], rows, {3: 24, 4: 14, 7: 90})

# ---- Compute detail
rows = []
for (m, cn), (r, x) in runs.items():
    if cn == "WAN": continue
    o = x["offline"]; b = r["server_build"]["times"]
    rows += [[m, cn, "Preprocessing (one-time)", "Server", "k-means + quantisation + build M, M_id (measured)", b["total"]],
             [m, cn, "Preprocessing (one-time)", "Server", "hint H = M*A (modelled)", o["setup_hint_server_s"]]]
    rows += [[m, cn, "Offline (per query)", "Server", "RLWE query tokens (m clients' tokens)", o["token_server_s"]],
             [m, cn, "Offline (per query)", "Server", "Beaver outer-product triple (threshold HE, server side)", o["triple_server_s"]],
             [m, cn, "Offline (per query)", "Each client", "RLWE token: encrypt s_i + decrypt", o["token_client_s"]],
             [m, cn, "Offline (per query)", "Each client", "LWE mask A*s_i", o["lwe_mask_client_s"]],
             [m, cn, "Offline (per query)", "Each client", "Beaver outer-product triple (threshold HE, client side)", o["triple_client_s"]],
             [m, cn, "Offline (per query)", "Each client", "GMW bit-triples + B2A ROTs (Ferret silent COT, 2(m-1) roles per AND)", o["gmw_triple_client_s"]]]
    for k, v in x["t_server_parts"].items(): rows.append([m, cn, "Online (per query)", "Server", k, v])
    for k, v in x["t_client_parts"].items(): rows.append([m, cn, "Online (per query)", "Each client (all identical)", k, v])
    rows += [[m, cn, "Online (per query)", "Network", "rounds (RTT/2 per flight)", x["latency_rounds_s"]],
             [m, cn, "Online (per query)", "Network", "transfer (max-party bytes / BW)", x["latency_transfer_s"]],
             [m, cn, "Online (per query)", "End-to-end", "online latency (no overlap)", x["latency_s"]],
             [m, cn, "Offline (per query)", "End-to-end", "offline latency (tokens+triples+GMW triples+transfers)", o["offline_total_latency_s"]]]
rows = [r[:5] + [round(r[5], 6)] for r in rows]
sheet("Compute time (s)", ["m clients", "cores config", "Phase", "Party", "Step", "Time (s)"], rows, {5: 66, 3: 24, 4: 28})

# ---- Communication
rows = []
for (m, cn), (r, x) in runs.items():
    if cn != "srv64_cl8": continue
    o = x["offline"]
    rows.append([m, "Preprocessing (one-time)", "public centroids download", MB(o["setup_centroid_download_bytes"] * m), MB(o["setup_centroid_download_bytes"]), 0])
    rows.append([m, "Offline (per query)", "RLWE token upload+download", MB(o["token_bytes_client"] * m), MB(o["token_bytes_client"]), 0])
    rows.append([m, "Offline (per query)", "Beaver outer-product triple (threshold HE)", "", MB(o["triple_bytes_client"]), 0])
    rows.append([m, "Offline (per query)", "GMW bit-triples + B2A ROTs (silent COT, client<->client)", 0, MB(o["gmw_triple_bytes_client"]), 0])
    for k, v in sorted(x["bytes_by_cat"].items()):
        rows.append([m, "Online (per query)", k, MB(v[0]), MB(max(v[1:])), x["flights_by_cat"].get(k, 0)])
    rows.append([m, "Online (per query)", "TOTAL", MB(x["online_bytes_server"]), MB(max(x["online_bytes_client"])), int(x["flights"])])
sheet("Communication (MB)", ["m clients", "Phase", "Category", "Server sent+recv (MB)", "Each client sent+recv (MB)", "Flights"], rows, {3: 56})

# ---- Rounds
rows = []
for m in (4,):
    x = runs[(m, "srv64_cl8")][1]
    for k, v in sorted(x["flights_by_cat"].items()): rows.append([m, k, v])
    rows.append([m, "TOTAL online flights", x["flights"]]); rows.append([m, "Online round trips (= flights/2)", math.ceil(x["rtts"])])
    for k, g in x["gc_by_circuit"].items(): rows.append([m, f"AND depth of {k}", g["depth"]])
    rows.append([m, "Offline rounds", "tokens, HE triples, silent-COT triple generation: bulk transfers, query independent (not on the critical path)"])
sheet("Rounds", ["m clients", "Category", "Flights / depth"], rows, {2: 40, 3: 20})

# ---- Config
rows = []
for m in (4,):
    r, x = runs[(m, "srv64_cl8")]
    for k, v in x["shape"].items(): rows.append([m, "shape", k, v])
    for k, v in x["gc_by_circuit"].items(): rows.append([m, "GMW circuit " + k, "calls / ANDs / AND depth", f"{v['calls']:.0f} / {v['ands']:,.0f} / {v['depth']:.0f}"])
    rows.append([m, "GMW", "total ANDs", x["ands"]]); rows.append([m, "GMW", "COTs for bit-triples (m(m-1) per AND)", x["offline"]["cot_total"]])
    rows.append([m, "GMW", "assumed local time per AND per core (ns), NOT calibrated", AND_NS])
    rows.append([m, "accuracy", "recall@10", r["accuracy"]["recall_secure_vs_float_gt"]])
    rows.append([m, "accuracy", "secure==plain on sample", f"{r['secure']['identical']}/{r['secure']['nperf']}"])
sheet("Config & MPC", ["m clients", "Group", "Item", "Value"], rows, {3: 52, 4: 28})

# ---- GC (client-1 evaluator) vs MPC (symmetric)
rows = []
for m in (4,):
    for cn, lab in (("srv64_cl8", "LAN srv64/cl8"), ("WAN", "WAN 1Gbps 40ms srv64/cl8")):
        g, xg = gcruns[(m, cn)]; r, xm = runs[(m, cn)]
        og, om = xg["offline"], xm["offline"]
        for name, fg, fm in (
                ("online latency (s)", xg["latency_s"], xm["latency_s"]),
                ("online round trips", math.ceil(xg["rtts"]), math.ceil(xm["rtts"])),
                ("online comm / server (MB)", MB(xg["online_bytes_server"]), MB(xm["online_bytes_server"])),
                ("online comm / busiest client (MB)", MB(max(xg["online_bytes_client"])), MB(max(xm["online_bytes_client"]))),
                ("online compute / busiest client (s)", xg["latency_compute_client_s"], xm["latency_compute_client_s"]),
                ("offline latency (s)", og["offline_total_latency_s"], om["offline_total_latency_s"]),
                ("offline comm / busiest client (MB)", MB(og["offline_bytes_client"] + og["gc_table_bytes"]), MB(om["offline_bytes_client"])),
                ("offline compute / server (s)", og["offline_server_s"], om["offline_server_s"]),
                ("offline compute / client (s)", og["offline_client_s"], om["offline_client_s"])):
            rows.append([m, lab, name, round(fg, 4) if isinstance(fg, float) else fg, round(fm, 4) if isinstance(fm, float) else fm])
rows += [["", "", "", "", ""],
         ["all", "design", "who evaluates the circuits", "server garbles, client 1 evaluates", "all m clients (GMW); server only sends additive shares of c"],
         ["all", "design", "view of the cluster / scores if server + client 1 collude", "ALL wire values (garbler+evaluator know every label)", "nothing (need all m clients)"],
         ["all", "design", "who learns the k ids", "client 1, forwards to the rest", "every client directly (shares opened to all)"],
         ["all", "design", "round complexity", "constant (GC)", "one broadcast round per AND layer (circuit depth)"]]
sheet("GC(client1) vs MPC", ["m clients", "Setting", "Metric", "GC variant (client 1 evaluates)", "MPC variant (symmetric GMW)"], rows, {2: 30, 3: 56, 4: 44, 5: 60})
wb.save(OUT); print(OUT)
