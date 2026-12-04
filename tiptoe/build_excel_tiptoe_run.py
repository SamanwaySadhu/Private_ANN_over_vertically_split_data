"""Excel: performance breakdown of the Tiptoe baseline, Deep1M, 4-bit, m=4, LAN (10 Gbps, 0.1 ms).
Two core configs: server 64 / client 8 (default) and 448/448 (as the other workbooks)."""
import json, math, os, sys
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
import _path  # noqa: F401
from tcost import Cfg, evaluate, load_cal

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1]  # RUN_TAG env = json base tag
_unused =  os.path.join(os.path.dirname(HERE), "Deep1M_tiptoe_baseline_breakdown.xlsx")
CFGS = {"srv64_cl8": Cfg(0.1, 10000), "srv448_cl448": Cfg(0.1, 10000, server_cores=448, client_cores=448), "srv448_cl448_WAN50ms_320Mbps": Cfg(50, 320, server_cores=448, client_cores=448)}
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

def MB(x): return round(x / 1e6, 3)

runs = {}
for m in (4,):
    r = json.load(open(os.path.join(HERE, "results", os.environ["RUN_TAG"] + ".json")))
    for cn, cfg in CFGS.items():
        runs[(m, cn)] = (r, evaluate(r, he, gc, cfg))

# ---- Summary
rows = []
for (m, cn), (r, x) in runs.items():
    o = x["offline"]; b = r["server_build"]["times"]
    rows.append([m, cn, round(r["accuracy"]["recall_secure_vs_float_gt"], 4), round(b["total"], 1), round(o["setup_hint_server_s"], 2),
                 round(o["offline_server_s"], 3), round(o["offline_client_s"], 3), round(o["offline_total_latency_s"], 3),
                 MB(o["gc_table_bytes"]), MB(o["offline_bytes_client"]),
                 round(x["latency_compute_server_s"], 4), round(x["latency_compute_client_s"], 4), round(x["latency_s"], 4),
                 MB(x["online_bytes_server"]), MB(max(x["online_bytes_client"])), int(x["flights"]), math.ceil(x["rtts"])])
sheet("Summary", ["m clients", "cores config", "recall@10", "Preprocessing: server build k-means+matrices (s)", "Preprocessing: hint H=M*A (s)",
                  "Offline server compute / query (s)", "Offline compute / client (s)", "Offline latency / query (s, incl. transfers)",
                  "Offline GC tables server->client1 (MB)", "Offline comm / client excl. GC tables (MB)",
                  "Online server compute (s)", "Online client-1 compute (s)", "Online latency / query (s)",
                  "Online comm server (MB)", "Online comm / client, max (MB)", "Online flights", "Online round trips"], rows)

# ---- Compute per phase / party
rows = []
for (m, cn), (r, x) in runs.items():
    o = x["offline"]; b = r["server_build"]["times"]
    rows.append([m, cn, "Preprocessing (one-time)", "Server", "k-means clustering + quantisation + build M, M_id (measured, wall)", round(b["total"], 2)])
    rows.append([m, cn, "Preprocessing (one-time)", "Server", f"  of which k-means", round(b["kmeans"], 2)])
    rows.append([m, cn, "Preprocessing (one-time)", "Server", "hint H = M*A (modelled, 64-bit MACs)", o["setup_hint_server_s"]])
    rows.append([m, cn, "Preprocessing (one-time)", "Each client", "download public centroids (no compute)", 0])
    for lab, v in (("RLWE query tokens (m clients' tokens)", o["token_server_s"]), ("GC garbling", o["gc_garble_server_s"]),
                   ("OT correlations for GC inputs", o["rot_gen_s_server"]), ("Beaver triple (threshold HE, server side)", o["triple_server_s"])):
        rows.append([m, cn, "Offline (per query)", "Server", lab, v])
    for lab, v in (("RLWE token: encrypt s_i + decrypt", o["token_client_s"]), ("LWE mask A*s_i", o["lwe_mask_client_s"]),
                   ("OT correlations for GC inputs", o["rot_gen_s_client"]), ("Beaver triple (threshold HE, client side)", o["triple_client_s"])):
        rows.append([m, cn, "Offline (per query)", "Each client", lab, v])
    rows.append([m, cn, "Offline (per query)", "Client 1 (extra)", "receives GC tables (compute: none)", 0])
    for k, v in x["t_server_parts"].items():
        rows.append([m, cn, "Online (per query)", "Server", k, v])
    for k, v in x["t_c1_parts"].items():
        rows.append([m, cn, "Online (per query)", "Client 1 (GC evaluator)", k, v])
    for k, v in x["t_cl_parts"].items():
        rows.append([m, cn, "Online (per query)", "Clients 2..m (each)", k, v])
    rows.append([m, cn, "Online (per query)", "Server total", "sum", x["latency_compute_server_s"]])
    rows.append([m, cn, "Online (per query)", "Client 1 total", "sum", x["latency_compute_client_s"]])
    rows.append([m, cn, "Online (per query)", "Network", "rounds (RTT/2 per flight)", x["latency_rounds_s"]])
    rows.append([m, cn, "Online (per query)", "Network", "transfer (max-party bytes / BW)", x["latency_transfer_s"]])
    rows.append([m, cn, "Online (per query)", "End-to-end", "online latency (no overlap)", x["latency_s"]])
    rows.append([m, cn, "Offline (per query)", "End-to-end", "offline latency (tokens+GC+OT+triples+transfers)", o["offline_total_latency_s"]])
rows = [r[:5] + [round(r[5], 6)] for r in rows]
sheet("Compute time (s)", ["m clients", "cores config", "Phase", "Party", "Step", "Time (s)"], rows, {5: 62, 3: 24, 4: 28})

# ---- Communication
rows = []
for (m, cn), (r, x) in runs.items():
    if cn != "srv64_cl8": continue
    o = x["offline"]
    rows.append([m, "Preprocessing (one-time)", "public centroids download (server -> each client)", MB(o["setup_centroid_download_bytes"] * m), MB(o["setup_centroid_download_bytes"]), 0])
    rows.append([m, "Offline (per query)", "RLWE token upload+download (per client)", MB(o["token_bytes_client"] * m), MB(o["token_bytes_client"]), 0])
    rows.append([m, "Offline (per query)", "Beaver triple (threshold HE)", "", MB(o["triple_bytes_client"]), 0])
    rows.append([m, "Offline (per query)", "gc_tables (server -> client 1)", MB(o["gc_table_bytes"]), MB(o["gc_table_bytes"]), 0])
    rows.append([m, "Offline (per query)", "OT correlations for GC inputs", "", MB(o["rot_bytes_per_client"]), 0])
    for k, v in sorted(x["bytes_by_cat"].items()):
        rows.append([m, "Online (per query)", k, MB(v[0]), MB(max(v[1:])), x["flights_by_cat"].get(k, 0)])
    rows.append([m, "Online (per query)", "TOTAL", MB(x["online_bytes_server"]), MB(max(x["online_bytes_client"])), int(x["flights"])])
sheet("Communication (MB)", ["m clients", "Phase", "Category", "Server sent+recv (MB)", "Each client, max sent+recv (MB)", "Flights"], rows, {3: 48})

# ---- Rounds
rows = []
for m in (4,):
    x = runs[(m, "srv64_cl8")][1]
    for k, v in sorted(x["flights_by_cat"].items()):
        rows.append([m, k, v])
    rows.append([m, "TOTAL online flights", x["flights"]]); rows.append([m, "Online round trips (= flights/2)", math.ceil(x["rtts"])])
    rows.append([m, "Offline rounds", "tokens, Beaver triples, GC tables + OT setup: bulk transfers, query independent (not on the critical path)"])
sheet("Rounds", ["m clients", "Category", "Flights"], rows, {2: 36, 3: 20})

# ---- GC / config
rows = []
for m in (4,):
    r, x = runs[(m, "srv64_cl8")]; sh = x["shape"]; sz = r["server_build"]["sizes"]
    for k, v in sz.items(): rows.append([m, "server_build", k, v])
    for k, v in sh.items(): rows.append([m, "shape", k, v])
    for k, v in x["gc_by_circuit"].items(): rows.append([m, "GC circuit " + k, "calls / ANDs", f"{v['calls']:.0f} / {v['ands']:,.0f}"])
    rows.append([m, "GC", "total ANDs", x["ands"]])
    rows.append([m, "accuracy", "recall@10", r["accuracy"]["recall_secure_vs_float_gt"]])
    rows.append([m, "accuracy", "secure==plain on sample", f"{r['secure']['identical']}/{r['secure']['nperf']}"])
sheet("Config & GC", ["m clients", "Group", "Item", "Value"], rows, {3: 30, 4: 28})
# ---- Server vs client cost breakdown (per party, per phase)
rows = []
for (m, cn), (r, x) in runs.items():
    o = x["offline"]; b = r["server_build"]["times"]
    on_b = {}  # per-party online bytes
    for k, v in x["bytes_by_cat"].items():
        for i, bv in enumerate(v): on_b[i] = on_b.get(i, 0) + bv
    def add(phase, party, comp, comm, note=""):
        rows.append([m, cn, phase, party, round(comp, 6), MB(comm), note])
    # one-time
    add("Preprocessing (one-time)", "Server", b["total"] + o["setup_hint_server_s"], m * o["setup_centroid_download_bytes"], "build %.1fs + hint %.1fs; hint (118 MB) stays on server" % (b["total"], o["setup_hint_server_s"]))
    for i in range(1, m + 1):
        add("Preprocessing (one-time)", f"Client {i}", 0, o["setup_centroid_download_bytes"], "downloads public centroids" if i == 1 else "")
    # offline
    off_srv_comm = m * (o["token_bytes_client"] + o["rot_bytes_per_client"] + o["triple_bytes_client"]) + o["gc_table_bytes"]
    add("Offline (per query)", "Server", o["offline_server_s"], off_srv_comm, "tokens + GC garbling + OT + Beaver triples; comm = all clients' offline traffic + GC tables")
    per_cl = o["offline_bytes_client"]
    for i in range(1, m + 1):
        add("Offline (per query)", f"Client {i}", o["offline_client_s"], per_cl + (o["gc_table_bytes"] if i == 1 else 0),
            "token enc/dec + A*s_i + OT + triples" + ("; + receives GC tables" if i == 1 else ""))
    # online
    add("Online (per query)", "Server", x["latency_compute_server_s"], on_b[0], "scan M, scan M_id, OT send")
    add("Online (per query)", "Client 1", x["latency_compute_client_s"], on_b[1], "GC evaluator + OT receive + local ring ops")
    for i in range(2, m + 1):
        add("Online (per query)", f"Client {i}", sum(x["t_cl_parts"].values()), on_b[i], "OT receive + local ring ops")
    add("Online (per query)", "Network", x["latency_comm_s"], 0, "%d flights = %d round trips; rounds %.4fs + transfer %.4fs" % (x["flights"], math.ceil(x["rtts"]), x["latency_rounds_s"], x["latency_transfer_s"]))
sheet("Server vs Client", ["m clients", "cores config", "Phase", "Party", "Compute time (s)", "Communication sent+recv (MB)", "Notes"], rows, {3: 24, 4: 14, 7: 80})
wb.move_sheet("Server vs Client", offset=-(len(wb.sheetnames) - 2))
wb.save(OUT); print(OUT)
