# gist_N1000000_m4_E32_pub: complete per-party breakdown (LAN 10 Gbps / 0.1 ms; server 448 cores, each client 448 cores; m=4, C1 = GC evaluator)

HE is used ONLY in preprocessing (threshold BFV: Beaver triples and (r,s,h) read correlations). Online uses masked plaintext values, Beaver products, and garbled circuits. Online server read time and all online byte/round counts are measured from the executed protocol; HE/GC/OT preprocessing times and bytes are modelled from native micro-benchmarks (calib/).

## 1. One-time preprocessing

| party | component | time | bytes sent | bytes received |
|---|---|---|---|---|
| Server | HNSW build (hnswlib, 448 cores) | 35.2 s | | |
| Server | graph import | 5.0 s | | |
| Server | flatten + LSH + cuckoo tables | 51.4 s | | |
| Server | **total (measured)** | **96.2 s** | | |
| Client C1 | HE threshold keygen (modelled) | 28 ms | 4.72 MB | 2.62 MB |
| Client C2 | HE threshold keygen (modelled) | 28 ms | 4.72 MB | 2.62 MB |
| Client C3 | HE threshold keygen (modelled) | 28 ms | 4.72 MB | 2.62 MB |
| Client C4 | HE threshold keygen (modelled) | 28 ms | 4.72 MB | 2.62 MB |
| Server | HE keygen relay/aggregation | | 10.50 MB | 18.89 MB |

## 2. Per-query preprocessing (offline phase, modelled)

### 2a. Compute time

| component | Server | C1 (evaluator) | each other client |
|---|---|---|---|
| GC garbling | 9 ms | 0 ms | 0 ms |
| GC tables | 0 ms | 0 ms | 0 ms |
| OT extension | 1 ms | 0 ms | 0 ms |
| Beaver triples (HE) | 4 ms | 4 ms | 5 ms |
| Read correlations (HE) | 9.9 min | 1.5 s | 1.5 s |
| Key-onehot alpha powers (HE) | 237 ms | 51 ms | 111 ms |
| **total** | **9.9 min** | **1.5 s** | **1.6 s** |

### 2b. Communication (sent / received)

| component | Server sent | Server recv | C1 sent | C1 recv | other client sent | other client recv |
|---|---|---|---|---|---|---|
| GC garbling | 0 B | 0 B | 0 B | 0 B | 0 B | 0 B |
| GC tables | 4.22 GB | 0 B | 0 B | 4.22 GB | 0 B | 0 B |
| OT extension | 0 B | 565.63 MB | 141.41 MB | 0 B | 141.41 MB | 0 B |
| Beaver triples (HE) | 258.65 MB | 710.84 MB | 129.24 MB | 161.81 MB | 226.25 MB | 64.66 MB |
| Read correlations (HE) | 2.34 GB | 286.92 GB | 71.29 GB | 1.46 GB | 72.17 GB | 584.60 MB |
| Key-onehot alpha powers (HE) | 14.27 GB | 10.71 GB | 3.15 MB | 8.92 GB | 5.35 GB | 3.57 GB |
| **total** | **21.09 GB** | **298.90 GB** | **71.57 GB** | **14.77 GB** | **77.89 GB** | **4.22 GB** |

Offline phase: 1,003,152 Beaver triples (123 HE batches of 8192), 132,009,924 GC AND gates, 1,112 (r,s,h) read correlations. All correlations are generated in one batch, so the offline critical path is 3 message flights for the HE phases (upload ciphertexts, server returns ciphertexts, partial-decryption shares to C1), in parallel with 1 flight for the GC tables and 2 for OT extension.

## 3. Online phase (per query)

### 3a. Compute time

| component | Server | C1 (evaluator) | each other client |
|---|---|---|---|
| Masked 1-D reads A.(e-r) (matrix products) | 3.6 s | 0 ms | 0 ms |
| OT sender (label transfer) | 2 ms | 0 ms | 0 ms |
| GC evaluation | 0 ms | 8 ms | 0 ms |
| OT receiver | 0 ms | 1 ms | 1 ms |
| Client: masked selector e_i - r_i (all cores) | 0 ms | 29 ms | 29 ms |
| Client: Beaver products incl. distance sums (all cores) | 0 ms | 42 ms | 42 ms |
| Client: reply combination [y]+[h] | 0 ms | 4 ms | 4 ms |
| Key one-hot, local Lagrange evaluation (real, all cores) | 0 ms | 3 ms | 3 ms |
| **total busy compute** | **3.6 s** | **87 ms** | **79 ms** |

### 3b. Communication (sent / received)

| category | Server sent | Server recv | C1 sent | C1 recv | other client sent | other client recv |
|---|---|---|---|---|---|---|
| read1d_vec | 3.98 MB | 16.58 GB | 4.14 GB | 3.98 MB | 4.14 GB | 0 B |
| gc_ot | 1.13 GB | 4.42 MB | 1.10 MB | 282.81 MB | 1.10 MB | 282.81 MB |
| read1d_adj | 8.19 KB | 1.02 GB | 256.00 MB | 8.19 KB | 256.00 MB | 0 B |
| gc_labels | 0 B | 0 B | 0 B | 424.22 MB | 141.41 MB | 0 B |
| beaver_dist | 0 B | 0 B | 23.89 MB | 23.89 MB | 23.89 MB | 23.89 MB |
| read1d_theta | 15.41 KB | 51.27 MB | 12.82 MB | 15.41 KB | 12.82 MB | 0 B |
| gc_out | 0 B | 0 B | 1.70 MB | 0 B | 0 B | 567.23 KB |
| beaver_dict | 0 B | 0 B | 183.17 KB | 183.17 KB | 183.17 KB | 183.17 KB |
| onehot | 0 B | 0 B | 13.34 KB | 13.34 KB | 13.34 KB | 13.34 KB |
| share_query | 0 B | 0 B | 2.89 KB | 2.89 KB | 2.89 KB | 2.89 KB |
| lag_open | 96 B | 96 B | 24 B | 24 B | 24 B | 24 B |
| **total** | **1.14 GB** | **17.66 GB** | **4.44 GB** | **735.13 MB** | **4.58 GB** | **307.47 MB** |

Online rounds: **956 message flights = 478 round trips**. LAN communication time: 48 ms for round latency + 14.1 s for transfer = 14.2 s.

Online latency (compute of server + C1, plus LAN communication, no overlap): **17.9 s**. Wait: server idle 14.3 s, C1 idle 17.8 s, other clients idle 17.8 s.

## 4. Totals (offline + online, per query)

| party | bytes sent | bytes received | total |
|---|---|---|---|
| Server | 22.22 GB | 316.56 GB | 338.78 GB |
| C1 (evaluator) | 76.01 GB | 15.51 GB | 91.51 GB |
| each other client | 82.47 GB | 4.52 GB | 86.99 GB |
| **all parties (each byte counted once)** | **345.64 GB** | **345.64 GB** | |

Rounds: online 956 flights (478 RTT); offline 3 flights on the critical path (HE phases batched).