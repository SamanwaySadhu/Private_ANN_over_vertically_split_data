"""Excel: performance breakdown of the Panther baseline, Deep1M, u=12, m=4, LAN (10 Gbps, 0.1 ms).
Two core configs: server 64 / client 8 (Panther default) and 448/448 (as the other workbooks)."""
import json, os, sys
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
import _path  # noqa: F401
from pcost import Cfg, evaluate, load_cal

HERE = os.path.dirname(os.path.abspath(__file__))
MODE = "shared" if "panther_shared_" in os.environ["RUN_TAG"] else "reveal"          # "shared": client 1 learns no cluster, selectors built from secret-shared positions
PFX = "panther_shared" if MODE == "shared" else "panther"
OUT = sys.argv[1]  # RUN_TAG env = json base tag
_unused =  os.path.join(os.path.dirname(HERE), "Deep1M_%s_breakdown.xlsx" % ("panther_shared_selection" if MODE == "shared" else "panther_baseline"))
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
    ws.column_dimensions["A"].width = 44; ws.column_dimensions["B"].width = 20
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
    rows.append([m, cn, round(r["accuracy"]["recall_secure_vs_float_gt"], 4),
                 round(b["total"], 1), round(o["offline_total_latency_s"], 3), round(x["latency_s"], 3),
                 MB(o["gc_table_bytes"]), MB(o["offline_bytes_client"]), MB(x["online_bytes_server"]), MB(max(x["online_bytes_client"])),
                 int(x["flights"]), int(x["rtts"])])
sheet("Summary", ["m clients", "cores config", "recall@10", "Preprocessing: server one-time build (s)", "Offline latency / query (s)",
                  "Online latency / query (s)", "Offline GC tables server->client1 (MB)", "Offline comm / client excl. tables (MB)",
                  "Online comm server (MB)", "Online comm / client, max (MB)", "Online flights", "Online round trips"], rows)

# ---- Compute per phase / party
rows = []
for (m, cn), (r, x) in runs.items():
    o = x["offline"]; b = r["server_build"]["times"]
    rows.append([m, cn, "Preprocessing (one-time)", "Server", "k-means clustering + capacity balancing + batch-code buckets (measured, wall)", round(b["total"], 2)])
    rows.append([m, cn, "Preprocessing (one-time)", "Each client", "none charged (HE threshold keygen not charged)", 0])
    for lab, v in (("GC garbling", o["gc_garble_server_s"]), ("OT correlations for GC inputs", o["rot_gen_s_server"]), ("Silent COT for wrap-bit OTs", o["wrap_cot_s_server"])):
        rows.append([m, cn, "Offline (per query)", "Server", lab, v])
    for lab, v in (("OT correlations for GC inputs", o["rot_gen_s_client"]), ("Silent COT for wrap-bit OTs", o["wrap_cot_s_client"])):
        rows.append([m, cn, "Offline (per query)", "Each client", lab, v])
    rows.append([m, cn, "Offline (per query)", "Client 1 (extra)", "receives GC tables (compute: none)", 0])
    for k, v in x["t_server_parts"].items():
        rows.append([m, cn, "Online (per query)", "Server", k, v])
    for k, v in x["t_c1_parts"].items():
        rows.append([m, cn, "Online (per query)", "Client 1 (PIR querier, fuser, GC evaluator)", k, v])
    for k, v in x["t_cl_parts"].items():
        rows.append([m, cn, "Online (per query)", "Clients 2..m (each)", k, v])
    rows.append([m, cn, "Online (per query)", "Server total", "sum", x["latency_compute_server_s"]])
    rows.append([m, cn, "Online (per query)", "Client 1 total", "sum", x["latency_compute_client_s"]])
    rows.append([m, cn, "Online (per query)", "Network", "rounds (RTT/2 per flight)", x["latency_rounds_s"]])
    rows.append([m, cn, "Online (per query)", "Network", "transfer (max-party bytes / BW)", x["latency_transfer_s"]])
    rows.append([m, cn, "Online (per query)", "End-to-end", "online latency (no overlap)", x["latency_s"]])
    rows.append([m, cn, "Offline (per query)", "End-to-end", "offline latency (garble+OT+table transfer)", o["offline_total_latency_s"]])
rows = [r[:5] + [round(r[5], 6)] for r in rows]
sheet("Compute time (s)", ["m clients", "cores config", "Phase", "Party", "Step", "Time (s)"], rows, {5: 60, 3: 24, 4: 40})

# ---- Communication
rows = []
for (m, cn), (r, x) in runs.items():
    if cn != "srv64_cl8": continue
    o = x["offline"]
    rows.append([m, "Offline (per query)", "gc_tables (server -> client 1)", MB(o["gc_table_bytes"]), MB(o["gc_table_bytes"]), 0])
    rows.append([m, "Offline (per query)", "OT correlations for GC inputs", "", MB(o["rot_bytes_per_client"]), 0])
    rows.append([m, "Offline (per query)", "silent COT wrap OTs", "", MB(o["wrap_cot_bytes_per_client"]), 0])
    for k, v in sorted(x["bytes_by_cat"].items()):
        rows.append([m, "Online (per query)", k, MB(v[0]), MB(max(v[1:])), x["flights_by_cat"].get(k, 0)])
    rows.append([m, "Online (per query)", "TOTAL", MB(x["online_bytes_server"]), MB(max(x["online_bytes_client"])), int(x["flights"])])
sheet("Communication (MB)", ["m clients", "Phase", "Category", "Server sent+recv (MB)", "Each client, max sent+recv (MB)", "Flights"], rows, {3: 36})

# ---- Rounds
rows = []
for m in (4,):
    x = runs[(m, "srv64_cl8")][1]
    for k, v in sorted(x["flights_by_cat"].items()):
        rows.append([m, k, v])
    rows.append([m, "TOTAL flights", x["flights"]]); rows.append([m, "Round trips (= flights/2)", x["rtts"]])
    rows.append([m, "Offline rounds", "GC tables + OT setup: 1 bulk transfer (not on the query's critical path)"])
sheet("Rounds", ["m clients", "Category", "Flights"], rows, {2: 36, 3: 20})

# ---- GC / config
rows = []
for m in (4,):
    r, x = runs[(m, "srv64_cl8")]; sh = x["shape"]; sz = r["server_build"]["sizes"]
    for k, v in sz.items(): rows.append([m, "server_build", k, v])
    for k, v in sh.items(): rows.append([m, "shape", k, v])
    for k, v in x["gc_by_circuit"].items(): rows.append([m, "GC circuit " + k, "calls / ANDs", f"{v['calls']:.0f} / {v['ands']:,.0f}"])
    rows.append([m, "GC", "total ANDs", x["ands"]]); rows.append([m, "wrap OTs", "count", x["wrap_ots"]])
    rows.append([m, "accuracy", "recall@10", r["accuracy"]["recall_secure_vs_float_gt"]])
    rows.append([m, "accuracy", "secure==plain on sample", f"{r['secure']['identical']}/{r['secure']['nperf']}"])
sheet("Config & GC", ["m clients", "Group", "Item", "Value"], rows, {3: 30, 4: 28})

# ---- Server vs clients cost breakdown (the main view)
rows = []
for m in (4,):
    for cn in CFGS:
        r, x = runs[(m, cn)]; o = x["offline"]; b = r["server_build"]["times"]
        bc = x["bytes_by_cat"]
        def on_b(i): return sum(v[i] for v in bc.values())
        c1 = on_b(1); oth = max(on_b(i) for i in range(2, m + 1))
        ts, t1, to = sum(x["t_server_parts"].values()), sum(x["t_c1_parts"].values()), sum(x["t_cl_parts"].values())
        off_s = o["offline_server_s"]; off_c = o["offline_client_s"]
        tb = o["gc_table_bytes"]; ob = o["offline_bytes_client"]
        fl = int(x["flights"])
        def row(ph, party, comp, comm, rounds): rows.append([m, cn, ph, party, round(comp, 5), round(comm / 1e6, 3) if comm is not None else None, rounds])
        row("Preprocessing (one-time)", "Server", b["total"], 0, 0)
        row("Preprocessing (one-time)", "Client 1", 0, 0, 0)
        row("Preprocessing (one-time)", "Clients 2..m (each)", 0, 0, 0)
        row("Offline (per query)", "Server", off_s, tb + m * ob, 1)
        row("Offline (per query)", "Client 1", off_c, tb + ob, 1)
        row("Offline (per query)", "Clients 2..m (each)", off_c, ob, 1)
        row("Online (per query)", "Server", ts, x["online_bytes_server"], fl)
        row("Online (per query)", "Client 1", t1, c1, fl)
        row("Online (per query)", "Clients 2..m (each)", to, oth, fl)
        row("Total per query (offline+online)", "Server", off_s + ts, tb + m * ob + x["online_bytes_server"], fl + 1)
        row("Total per query (offline+online)", "Client 1", off_c + t1, tb + ob + c1, fl + 1)
        row("Total per query (offline+online)", "Clients 2..m (each)", off_c + to, ob + oth, fl + 1)
sheet("Server vs Clients", ["m clients", "cores config", "Phase", "Party", "Computation (s)", "Communication sent+recv (MB)", "Rounds (flights)"], rows, {3: 34, 4: 24, 5: 16, 6: 20, 7: 14})

# ---- Online comm per party per category
rows = []
for m in (4,):
    x = runs[(m, "srv64_cl8")][1]
    for k, v in sorted(x["bytes_by_cat"].items()):
        rows.append([m, k, MB(v[0]), MB(v[1]), MB(max(v[2:])), x["flights_by_cat"].get(k, 0)])
    bc = x["bytes_by_cat"]
    rows.append([m, "TOTAL", MB(sum(v[0] for v in bc.values())), MB(sum(v[1] for v in bc.values())),
                 MB(max(sum(v[i] for v in bc.values()) for i in range(2, m + 1))), int(x["flights"])])
sheet("Online comm by party", ["m clients", "Category", "Server (MB)", "Client 1 (MB)", "Clients 2..m, max (MB)", "Flights"], rows, {2: 24})
wb._sheets.insert(1, wb._sheets.pop(wb._sheets.index(wb["Server vs Clients"])))
if MODE == "shared":
    rows = []
    for m in (4,):
        for lab, pf in (("Paper Panther (positions revealed to client 1, cuckoo batch PIR)", "panther"), ("Shared selection (no party learns a cluster)", "panther_shared")):
            rr = json.load(open(os.path.join(HERE, "results", os.environ["RUN_TAG"].replace("panther_shared_", "panther_").replace("panther_", pf + "_", 1) + ".json")))
            x = evaluate(rr, he, gc, CFGS["srv64_cl8"]); o = x["offline"]; bc = x["bytes_by_cat"]
            c1 = sum(v[1] for v in bc.values())
            rows.append([m, lab, round(rr["accuracy"]["recall_secure_vs_float_gt"], 4), x["shape"]["B"], x["shape"]["Rb"], round(x["ands"] / 1e6, 2),
                         round(o["offline_total_latency_s"], 3), round(x["latency_s"], 3), round(x["latency_compute_server_s"], 3), round(x["latency_compute_client_s"], 3),
                         MB(o["gc_table_bytes"]), MB(x["online_bytes_server"]), MB(c1), MB(max(x["online_bytes_client"][1:] or [0])), int(x["flights"])])
    sheet("Reveal vs Shared", ["m clients", "Variant", "recall@10", "PIR queries", "items per PIR query", "GC ANDs (M)", "Offline latency (s)", "Online latency (s)",
          "Online server compute (s)", "Online client-1 compute (s)", "GC tables (MB)", "Online comm server (MB)", "Online comm client 1 (MB)", "Online comm clients 2..m max (MB)", "Flights"], rows, {2: 60})
    wb._sheets.insert(1, wb._sheets.pop(wb._sheets.index(wb["Reveal vs Shared"])))
wb.save(OUT)
print(OUT)
