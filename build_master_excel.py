"""Master workbook over every registered run (results/campaign/index.json).
usage: build_master_excel.py OUT.xlsx
Cost conventions (same for all protocols): server and every client = 448 cores; LAN = 10 Gbps / 0.1 ms, WAN = 320 Mbps / 50 ms RTT;
communication = bytes SENT by all parties added up (each message counted once); compute = busy time per party; online latency = server compute +
client-1 compute + rounds*RTT/2 + max-link bytes/BW (no overlap), exactly the model of the per-run workbooks."""
import glob, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "panther"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "tiptoe"))
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from costmodel import Cfg, load_cal
import pcost, tcost, tcost_mpc

ROOT = os.path.dirname(os.path.abspath(__file__))
GB = 1e9
WAN_BW, WAN_RTT = 320e6 / 8, 0.05
LAN = Cfg(0.1, 10000, server_cores=448, client_cores=448)
WAN = Cfg(50, 320, server_cores=448, client_cores=448)
he, gc = load_cal()
idx = json.load(open(f"{ROOT}/results/campaign/index.json"))

if os.environ.get("EXTRA", "1") == "1":
    have = {r["tag"] for r in idx}
    def add(rec):
        if rec["tag"] not in have and os.path.exists(f"{ROOT}/{rec['path']}"):
            idx.append(rec); have.add(rec["tag"])
    for ds in ("sift", "gist"):
        for m in (2, 4, 8):
            for E in (32, 64, 128):
                t = f"{ds}_N1000000_m{m}_E{E}_pub"
                if os.path.exists(f"{ROOT}/results/breakdown_{t}.json"):
                    add(dict(ds=ds, N=1000000, proto="main", variant=f"m={m},M=8,efc=100,E={E},s=6,Tg=12", tag=t, path=f"results/{t}.json",
                             params=dict(M=8, efc=100, E=E, s=6, Tg=12)))
            for pfx, proto, v in (("panther", "panther-reveal", "u=12"), ("panther_shared", "panther-shared", "u=12")):
                t = f"{pfx}_{ds}_N1000000_m{m}_u12"
                add(dict(ds=ds, N=1000000, proto=proto, variant=f"m={m},{v}", tag=t, path=f"panther/results/{t}.json", params=dict(u=12)))
            for pfx, proto in (("tiptoe", "tiptoe-gc"), ("tiptoempc", "tiptoe-gmw")):
                t = f"{pfx}_{ds}_N1000000_m{m}_b4"
                add(dict(ds=ds, N=1000000, proto=proto, variant=f"m={m},bits=4 (default clusters)", tag=t, path=f"tiptoe/results/{t}.json", params=dict(bits=4)))
cfgs = {}
for f in glob.glob(f"{ROOT}/results/cfg/cfg_*.json"):
    n = os.path.basename(f)[4:-5]; ds, N = n.rsplit("_", 1)
    cfgs[(ds, int(N))] = json.load(open(f))
DIM = {}


def cfg_recall(ds, N, p):
    for r in cfgs.get((ds, N), []):
        if (r["M"], r["efc"], r["s"], r["Tg"], r["E"]) == (p["M"], p["efc"], p["s"], p["Tg"], p["E"]):
            return {k: r.get(f"f{k}") for k in (10, 20, 50, 100)}
    return {}


def main_row(rec):
    res = json.load(open(f"{ROOT}/{rec['path']}")); b = json.load(open(f"{ROOT}/results/breakdown_{rec['tag']}.json"))
    a = res["accuracy"]; p = rec["params"]; sz = res["server_build"]["sizes"]
    d = int(sz["raw_vectors_bytes"] // (4 * res["args"]["N"]))
    rk = {int(k): v["float_gt"] for k, v in a.get("recall_by_k", {}).items()}
    if not rk:
        rk = {k: v for k, v in cfg_recall(rec["ds"], rec["N"], p).items() if v is not None}
    if 10 not in rk:
        rk[10] = a["recall_secure_vs_float_gt"]
    off = {q: sum(x.get(q, 0) for x in b["off_t"].values()) for q in ("S", "C1", "C2")}
    on_sent = sum(v[0] for v in b["tot_by"].values()); off_sent = sum(v[0] for v in b["offtot"].values())
    fl = b["flights"]
    lan = b["busy"]["S"] + b["busy"]["C1"] + fl * 0.1e-3 / 2 + max(max(v) for v in b["tot_by"].values()) / (10e9 / 8)
    wan = b["busy"]["S"] + b["busy"]["C1"] + fl * WAN_RTT / 2 + max(max(v) for v in b["tot_by"].values()) / WAN_BW
    return dict(d=d, rk=rk, setup=b["server_build"]["server_total"], on_s=b["busy"]["S"], on_c1=b["busy"]["C1"], on_c=b["busy"]["C2"],
                off_s=off["S"], off_c1=off["C1"], off_c=off["C2"], on_gb=on_sent / GB, off_gb=off_sent / GB, on_fl=fl, off_fl=3,
                lan=lan, wan=wan, note=f"{int(b['ands']):,} AND gates/query")


def base_row(rec):
    res = json.load(open(f"{ROOT}/{rec['path']}")); a = res["accuracy"]
    mpc = rec["proto"] == "tiptoe-gmw"
    ev = (pcost.evaluate if rec["proto"].startswith("panther") else (tcost_mpc.evaluate_mpc if mpc else tcost.evaluate))
    xl, xw = ev(res, he, gc, LAN), ev(res, he, gc, WAN)
    o = xl["offline"]; m = res["args"]["m"]
    rk = {10: a["recall_secure_vs_float_gt"]}
    for k, v in (rec.get("ks") or {}).items():
        rk[int(k)] = v
    on_gb = (xl["online_bytes_server"] + sum(xl["online_bytes_client"])) / 2 / GB
    off_gb = (o.get("gc_table_bytes", 0) + m * o["offline_bytes_client"]) / GB
    cl_other = sum(xl["t_cl_parts"].values()) if "t_cl_parts" in xl else xl["latency_compute_client_s"]
    d = res["args"]["d"]
    return dict(d=d, rk=rk, setup=res["server_build"]["times"]["total"], on_s=xl["latency_compute_server_s"], on_c1=xl["latency_compute_client_s"], on_c=cl_other,
                off_s=o["offline_server_s"], off_c1=o["offline_client_s"], off_c=o["offline_client_s"], on_gb=on_gb, off_gb=off_gb,
                on_fl=xl["flights"], off_fl=None, lan=xl["latency_s"], wan=xw["latency_s"], note="")


DSF = [x for x in os.environ.get("DS", "").split(",") if x]   # optional: restrict the workbook to these datasets (comma list)
rows = []
for rec in sorted([r for r in idx if not DSF or r["ds"] in DSF], key=lambda r: (r["ds"], r["N"], r["proto"], r["variant"])):
    try:
        x = main_row(rec) if rec["proto"] == "main" else base_row(rec)
    except Exception as e:
        print("skip", rec["tag"], repr(e)); continue
    rows.append((rec, x))

wb = Workbook(); ws = wb.active; ws.title = "Master"
hdr = ["dataset", "N", "d", "protocol", "setting", "recall@10", "recall@20", "recall@50", "recall@100",
       "one-time server preprocessing (s)",
       "ONLINE compute server (s)", "ONLINE compute client 1 / evaluator (s)", "ONLINE compute each other client (s)",
       "OFFLINE compute server (s)", "OFFLINE compute client 1 (s)", "OFFLINE compute each other client (s)",
       "ONLINE communication, all parties (GB)", "OFFLINE communication, all parties (GB)", "TOTAL communication (GB)",
       "ONLINE rounds (message flights)", "ONLINE round trips", "OFFLINE critical-path flights",
       "ONLINE latency LAN 10 Gbps/0.1 ms (s)", "ONLINE latency WAN 50 ms RTT / 320 Mbps (s)", "notes"]
ws.append(hdr)
for rec, x in rows:
    rk = x["rk"]
    ws.append([rec["ds"], rec["N"], x["d"], rec["proto"], rec["variant"]] + [rk.get(k) for k in (10, 20, 50, 100)] +
              [x["setup"], x["on_s"], x["on_c1"], x["on_c"], x["off_s"], x["off_c1"], x["off_c"], x["on_gb"], x["off_gb"], x["on_gb"] + x["off_gb"],
               x["on_fl"], x["on_fl"] / 2, x["off_fl"], x["lan"], x["wan"], x["note"]])
HDR = PatternFill("solid", fgColor="DDE6F3")
for c in ws[1]:
    c.font = Font(bold=True); c.fill = HDR; c.alignment = Alignment(wrap_text=True, vertical="top")
for i in range(1, len(hdr) + 1):
    ws.column_dimensions[get_column_letter(i)].width = 14
ws.column_dimensions["E"].width = 34; ws.column_dimensions["D"].width = 16; ws.column_dimensions["Y"].width = 30
ws.row_dimensions[1].height = 75; ws.freeze_panes = "F2"

def fmtN(N):
    return f"{N // 1000000}M" if N >= 1000000 else f"{N // 1000}k"
hdr2 = [h for i, h in enumerate(hdr) if i not in (0, 1)]
order = {"main": 0, "panther-reveal": 1, "panther-shared": 2, "tiptoe-gc": 3, "tiptoe-gmw": 4}
groups = {}
for rec, x in rows:
    groups.setdefault((rec["ds"], rec["N"]), []).append((rec, x))
HDR = PatternFill("solid", fgColor="DDE6F3")
for (ds, N), g in sorted(groups.items()):
    w = wb.create_sheet(f"{ds}_{fmtN(N)}"[:31])
    w.append(hdr2)
    for rec, x in sorted(g, key=lambda t: (order.get(t[0]["proto"], 9), t[0]["variant"])):
        rk = x["rk"]
        w.append([x["d"], rec["proto"], rec["variant"]] + [rk.get(k) for k in (10, 20, 50, 100)] +
                 [x["setup"], x["on_s"], x["on_c1"], x["on_c"], x["off_s"], x["off_c1"], x["off_c"], x["on_gb"], x["off_gb"], x["on_gb"] + x["off_gb"],
                  x["on_fl"], x["on_fl"] / 2, x["off_fl"], x["lan"], x["wan"], x["note"]])
    for c in w[1]:
        c.font = Font(bold=True); c.fill = HDR; c.alignment = Alignment(wrap_text=True, vertical="top")
    for i in range(1, len(hdr2) + 1):
        w.column_dimensions[get_column_letter(i)].width = 14
    w.column_dimensions["B"].width = 16; w.column_dimensions["C"].width = 40; w.column_dimensions["X"].width = 30
    w.row_dimensions[1].height = 75; w.freeze_panes = "D2"
# hyper-parameter study sheet
ws2 = wb.create_sheet("Config_study")
ws2.append(["dataset", "N", "graph M", "efConstruction", "LSH radii s", "Tg (upper steps)", "beam E (=efSearch)", "recall@10", "recall@20", "recall@50", "recall@100", "plain hnswlib recall@10 (same graph)", "graph build (s)"])
for (ds, N), rs in sorted(cfgs.items()):
    if DSF and ds not in DSF:
        continue
    for r in rs:
        ws2.append([ds, N, r["M"], r["efc"], r["s"], r["Tg"], r["E"]] + [r.get(f"f{k}") for k in (10, 20, 50, 100)] + [r.get("plain10"), r["build_s"]])
for c in ws2[1]:
    c.font = Font(bold=True); c.fill = HDR; c.alignment = Alignment(wrap_text=True, vertical="top")
ws2.freeze_panes = "A2"
notes = ["Server and every client use all 448 cores. LAN 10 Gbps/0.1 ms; WAN 320 Mbps/50 ms RTT (bandwidth is not given in the request; 320 Mbps is the WAN setting of the Panther and HNSecW papers).",
         "Recall is vs exact kNN of the original float vectors, 1000 queries. recall@k for the main protocol comes from the sorted final beam (needs E >= k, blank otherwise); for Panther/Tiptoe it comes from separate runs with k = 10/20/50/100.",
         "Communication = bytes sent by all parties added up (offline for baselines = GC tables + per-client OT/triple/token traffic, all clients). Online latency has no compute/communication overlap.",
         "Offline compute for baselines is identical for every client (client 1 / others columns equal). Main protocol: client 1 is the GC evaluator.",
         "Measured vs modelled: see RESULTS.md section 0 (server read kernels, counters and recall are measured; HE/GC/OT times and the network are modelled from micro-benchmarks).",
         "Panther variants: 'reveal' = paper Panther (positions opened to client 1); 'shared' = positions stay secret-shared. Tiptoe: 'gc' = server garbles, client 1 evaluates; 'gmw' = symmetric GMW among the clients."]
ws3 = wb.create_sheet("Notes", 0)
for n_ in notes:
    ws3.append([n_])
ws3.column_dimensions["A"].width = 160
wb.save(sys.argv[1]); print("wrote", sys.argv[1], len(rows), "runs")
