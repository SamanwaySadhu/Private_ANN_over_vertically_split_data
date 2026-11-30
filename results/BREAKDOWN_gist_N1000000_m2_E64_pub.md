# gist_N1000000_m2_E64_pub: complete per-party breakdown (LAN 10 Gbps / 0.1 ms; server 448 cores, each client 448 cores; m=2, C1 = GC evaluator)

HE is used ONLY in preprocessing (threshold BFV: Beaver triples and (r,s,h) read correlations). Online uses masked plaintext values, Beaver products, and garbled circuits. Online server read time and all online byte/round counts are measured from the executed protocol; HE/GC/OT preprocessing times and bytes are modelled from native micro-benchmarks (calib/).

## 1. One-time preprocessing

| party | component | time | bytes sent | bytes received |
|---|---|---|---|---|
| Server | HNSW build (hnswlib, 448 cores) | 35.6 s | | |
| Server | graph import | 5.0 s | | |
| Server | flatten + LSH + cuckoo tables | 48.6 s | | |
| Server | **total (measured)** | **93.6 s** | | |
| Client C1 | HE threshold keygen (modelled) | 26 ms | 4.72 MB | 2.62 MB |
| Client C2 | HE threshold keygen (modelled) | 26 ms | 4.72 MB | 2.62 MB |
| Server | HE keygen relay/aggregation | | 5.25 MB | 9.45 MB |

## 2. Per-query preprocessing (offline phase, modelled)

### 2a. Compute time

| component | Server | C1 (evaluator) | each other client |
|---|---|---|---|
| GC garbling | 22 ms | 0 ms | 0 ms |
| GC tables | 0 ms | 0 ms | 0 ms |
| OT extension | 2 ms | 1 ms | 1 ms |
| Beaver triples (HE) | 8 ms | 7 ms | 9 ms |
| Read correlations (HE) | 19.7 min | 2.9 s | 2.9 s |
| Key-onehot alpha powers (HE) | 124 ms | 28 ms | 60 ms |
| **total** | **19.7 min** | **2.9 s** | **3.0 s** |

### 2b. Communication (sent / received)

| component | Server sent | Server recv | C1 sent | C1 recv | other client sent | other client recv |
|---|---|---|---|---|---|---|
| GC garbling | 0 B | 0 B | 0 B | 0 B | 0 B | 0 B |
| GC tables | 10.17 GB | 0 B | 0 B | 10.17 GB | 0 B | 0 B |
| OT extension | 0 B | 1.12 GB | 558.78 MB | 0 B | 558.78 MB | 0 B |
| Beaver triples (HE) | 255.50 MB | 638.34 MB | 255.33 MB | 191.72 MB | 446.97 MB | 127.75 MB |
| Read correlations (HE) | 2.31 GB | 284.36 GB | 141.60 GB | 1.74 GB | 143.34 GB | 1.16 GB |
| Key-onehot alpha powers (HE) | 3.87 GB | 1.94 GB | 3.15 MB | 2.90 GB | 2.91 GB | 1.93 GB |
| **total** | **16.61 GB** | **288.05 GB** | **142.42 GB** | **15.00 GB** | **147.25 GB** | **3.22 GB** |

Offline phase: 1,986,840 Beaver triples (243 HE batches of 8192), 317,833,896 GC AND gates, 2,200 (r,s,h) read correlations. All correlations are generated in one batch, so the offline critical path is 3 message flights for the HE phases (upload ciphertexts, server returns ciphertexts, partial-decryption shares to C1), in parallel with 1 flight for the GC tables and 2 for OT extension.

## 3. Online phase (per query)

### 3a. Compute time

| component | Server | C1 (evaluator) | each other client |
|---|---|---|---|
| Masked 1-D reads A.(e-r) (matrix products) | 6.2 s | 0 ms | 0 ms |
| OT sender (label transfer) | 5 ms | 0 ms | 0 ms |
| GC evaluation | 0 ms | 20 ms | 0 ms |
| OT receiver | 0 ms | 2 ms | 2 ms |
| Client: masked selector e_i - r_i (all cores) | 0 ms | 55 ms | 55 ms |
| Client: Beaver products incl. distance sums (all cores) | 0 ms | 72 ms | 72 ms |
| Client: reply combination [y]+[h] | 0 ms | 8 ms | 8 ms |
| Key one-hot, local Lagrange evaluation (real, all cores) | 0 ms | 3 ms | 3 ms |
| **total busy compute** | **6.2 s** | **161 ms** | **141 ms** |

### 3b. Communication (sent / received)

| category | Server sent | Server recv | C1 sent | C1 recv | other client sent | other client recv |
|---|---|---|---|---|---|---|
| read1d_vec | 7.92 MB | 16.48 GB | 8.24 GB | 7.92 MB | 8.24 GB | 0 B |
| gc_ot | 2.24 GB | 8.73 MB | 4.37 MB | 1.12 GB | 4.37 MB | 1.12 GB |
| read1d_adj | 16.38 KB | 1.02 GB | 512.00 MB | 16.38 KB | 512.00 MB | 0 B |
| gc_labels | 0 B | 0 B | 0 B | 558.78 MB | 558.78 MB | 0 B |
| beaver_dist | 0 B | 0 B | 15.83 MB | 15.83 MB | 15.83 MB | 15.83 MB |
| read1d_theta | 16.70 KB | 25.63 MB | 12.82 MB | 16.70 KB | 12.82 MB | 0 B |
| gc_out | 0 B | 0 B | 2.25 MB | 0 B | 0 B | 2.25 MB |
| beaver_dict | 0 B | 0 B | 66.24 KB | 66.24 KB | 66.24 KB | 66.24 KB |
| onehot | 0 B | 0 B | 8.80 KB | 8.80 KB | 8.80 KB | 8.80 KB |
| share_query | 0 B | 0 B | 1.92 KB | 1.92 KB | 1.92 KB | 1.92 KB |
| lag_open | 48 B | 48 B | 24 B | 24 B | 24 B | 24 B |
| **total** | **2.24 GB** | **17.54 GB** | **8.79 GB** | **1.70 GB** | **9.34 GB** | **1.14 GB** |

Online rounds: **1660 message flights = 830 round trips**. LAN communication time: 83 ms for round latency + 14.0 s for transfer = 14.1 s.

Online latency (compute of server + C1, plus LAN communication, no overlap): **20.4 s**. Wait: server idle 14.3 s, C1 idle 20.3 s, other clients idle 20.3 s.

## 4. Totals (offline + online, per query)

| party | bytes sent | bytes received | total |
|---|---|---|---|
| Server | 18.85 GB | 305.59 GB | 324.44 GB |
| C1 (evaluator) | 151.21 GB | 16.70 GB | 167.91 GB |
| each other client | 156.59 GB | 4.35 GB | 160.95 GB |
| **all parties (each byte counted once)** | **326.65 GB** | **326.65 GB** | |

Rounds: online 1660 flights (830 RTT); offline 3 flights on the critical path (HE phases batched).