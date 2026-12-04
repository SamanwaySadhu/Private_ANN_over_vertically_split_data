# bigann_N100000_m4_E64_pub: complete per-party breakdown (LAN 10 Gbps / 0.1 ms; server 448 cores, each client 448 cores; m=4, C1 = GC evaluator)

HE is used ONLY in preprocessing (threshold BFV: Beaver triples and (r,s,h) read correlations). Online uses masked plaintext values, Beaver products, and garbled circuits. Online server read time and all online byte/round counts are measured from the executed protocol; HE/GC/OT preprocessing times and bytes are modelled from native micro-benchmarks (calib/).

## 1. One-time preprocessing

| party | component | time | bytes sent | bytes received |
|---|---|---|---|---|
| Server | HNSW build (hnswlib, 448 cores) | 790 ms | | |
| Server | graph import | 155 ms | | |
| Server | flatten + LSH + cuckoo tables | 3.7 s | | |
| Server | **total (measured)** | **5.0 s** | | |
| Client C1 | HE threshold keygen (modelled) | 28 ms | 4.72 MB | 2.62 MB |
| Client C2 | HE threshold keygen (modelled) | 28 ms | 4.72 MB | 2.62 MB |
| Client C3 | HE threshold keygen (modelled) | 28 ms | 4.72 MB | 2.62 MB |
| Client C4 | HE threshold keygen (modelled) | 28 ms | 4.72 MB | 2.62 MB |
| Server | HE keygen relay/aggregation | | 10.50 MB | 18.89 MB |

## 2. Per-query preprocessing (offline phase, modelled)

### 2a. Compute time

| component | Server | C1 (evaluator) | each other client |
|---|---|---|---|
| GC garbling | 36 ms | 0 ms | 0 ms |
| GC tables | 0 ms | 0 ms | 0 ms |
| OT extension | 4 ms | 1 ms | 1 ms |
| Beaver triples (HE) | 1 ms | 1 ms | 1 ms |
| Read correlations (HE) | 2.0 min | 320 ms | 339 ms |
| Key-onehot alpha powers (HE) | 145 ms | 31 ms | 68 ms |
| **total** | **2.0 min** | **353 ms** | **409 ms** |

### 2b. Communication (sent / received)

| component | Server sent | Server recv | C1 sent | C1 recv | other client sent | other client recv |
|---|---|---|---|---|---|---|
| GC garbling | 0 B | 0 B | 0 B | 0 B | 0 B | 0 B |
| GC tables | 16.39 GB | 0 B | 0 B | 16.39 GB | 0 B | 0 B |
| OT extension | 0 B | 2.24 GB | 558.78 MB | 0 B | 558.78 MB | 0 B |
| Beaver triples (HE) | 69.40 MB | 190.71 MB | 34.68 MB | 43.41 MB | 60.70 MB | 17.35 MB |
| Read correlations (HE) | 4.63 GB | 63.34 GB | 14.97 GB | 2.89 GB | 16.70 GB | 1.16 GB |
| Key-onehot alpha powers (HE) | 8.75 GB | 6.57 GB | 3.15 MB | 5.47 GB | 3.28 GB | 2.19 GB |
| **total** | **29.84 GB** | **72.34 GB** | **15.57 GB** | **24.80 GB** | **20.61 GB** | **3.36 GB** |

Offline phase: 268,488 Beaver triples (33 HE batches of 8192), 512,301,348 GC AND gates, 2,200 (r,s,h) read correlations. All correlations are generated in one batch, so the offline critical path is 3 message flights for the HE phases (upload ciphertexts, server returns ciphertexts, partial-decryption shares to C1), in parallel with 1 flight for the GC tables and 2 for OT extension.

## 3. Online phase (per query)

### 3a. Compute time

| component | Server | C1 (evaluator) | each other client |
|---|---|---|---|
| Masked 1-D reads A.(e-r) (matrix products) | 250 ms | 0 ms | 0 ms |
| OT sender (label transfer) | 9 ms | 0 ms | 0 ms |
| GC evaluation | 0 ms | 32 ms | 0 ms |
| OT receiver | 0 ms | 2 ms | 2 ms |
| Client: masked selector e_i - r_i (all cores) | 0 ms | 49 ms | 49 ms |
| Client: Beaver products incl. distance sums (all cores) | 0 ms | 77 ms | 77 ms |
| Client: reply combination [y]+[h] | 0 ms | 2 ms | 2 ms |
| Key one-hot, local Lagrange evaluation (real, all cores) | 0 ms | 3 ms | 3 ms |
| **total busy compute** | **260 ms** | **166 ms** | **134 ms** |

### 3b. Communication (sent / received)

| category | Server sent | Server recv | C1 sent | C1 recv | other client sent | other client recv |
|---|---|---|---|---|---|---|
| gc_ot | 4.47 GB | 17.46 MB | 4.37 MB | 1.12 GB | 4.37 MB | 1.12 GB |
| read1d_vec | 1.06 MB | 3.30 GB | 824.01 MB | 1.06 MB | 824.01 MB | 0 B |
| gc_labels | 0 B | 0 B | 0 B | 1.68 GB | 558.78 MB | 0 B |
| read1d_adj | 16.38 KB | 204.80 MB | 51.20 MB | 16.38 KB | 51.20 MB | 0 B |
| beaver_dist | 0 B | 0 B | 6.33 MB | 6.33 MB | 6.33 MB | 6.33 MB |
| gc_out | 0 B | 0 B | 6.74 MB | 0 B | 0 B | 2.25 MB |
| read1d_theta | 9.50 KB | 5.11 MB | 1.28 MB | 9.50 KB | 1.28 MB | 0 B |
| beaver_dict | 0 B | 0 B | 112.32 KB | 112.32 KB | 112.32 KB | 112.32 KB |
| onehot | 0 B | 0 B | 26.40 KB | 26.40 KB | 26.40 KB | 26.40 KB |
| share_query | 0 B | 0 B | 396 B | 396 B | 396 B | 396 B |
| lag_open | 96 B | 96 B | 24 B | 24 B | 24 B | 24 B |
| **total** | **4.47 GB** | **3.52 GB** | **894.07 MB** | **2.80 GB** | **1.45 GB** | **1.13 GB** |

Online rounds: **1660 message flights = 830 round trips**. LAN communication time: 83 ms for round latency + 3.6 s for transfer = 3.7 s.

Online latency (compute of server + C1, plus LAN communication, no overlap): **4.1 s**. Wait: server idle 3.8 s, C1 idle 3.9 s, other clients idle 4.0 s.

## 4. Totals (offline + online, per query)

| party | bytes sent | bytes received | total |
|---|---|---|---|
| Server | 34.31 GB | 75.86 GB | 110.17 GB |
| C1 (evaluator) | 16.46 GB | 27.61 GB | 44.06 GB |
| each other client | 22.05 GB | 4.49 GB | 26.54 GB |
| **all parties (each byte counted once)** | **116.93 GB** | **116.93 GB** | |

Rounds: online 1660 flights (830 RTT); offline 3 flights on the critical path (HE phases batched).