# gist_N1000000_m8_E128_pub: complete per-party breakdown (LAN 10 Gbps / 0.1 ms; server 448 cores, each client 448 cores; m=8, C1 = GC evaluator)

HE is used ONLY in preprocessing (threshold BFV: Beaver triples and (r,s,h) read correlations). Online uses masked plaintext values, Beaver products, and garbled circuits. Online server read time and all online byte/round counts are measured from the executed protocol; HE/GC/OT preprocessing times and bytes are modelled from native micro-benchmarks (calib/).

## 1. One-time preprocessing

| party | component | time | bytes sent | bytes received |
|---|---|---|---|---|
| Server | HNSW build (hnswlib, 448 cores) | 31.2 s | | |
| Server | graph import | 4.9 s | | |
| Server | flatten + LSH + cuckoo tables | 47.3 s | | |
| Server | **total (measured)** | **87.7 s** | | |
| Client C1 | HE threshold keygen (modelled) | 31 ms | 4.72 MB | 2.62 MB |
| Client C2 | HE threshold keygen (modelled) | 31 ms | 4.72 MB | 2.62 MB |
| Client C3 | HE threshold keygen (modelled) | 31 ms | 4.72 MB | 2.62 MB |
| Client C4 | HE threshold keygen (modelled) | 31 ms | 4.72 MB | 2.62 MB |
| Client C5 | HE threshold keygen (modelled) | 31 ms | 4.72 MB | 2.62 MB |
| Client C6 | HE threshold keygen (modelled) | 31 ms | 4.72 MB | 2.62 MB |
| Client C7 | HE threshold keygen (modelled) | 31 ms | 4.72 MB | 2.62 MB |
| Client C8 | HE threshold keygen (modelled) | 31 ms | 4.72 MB | 2.62 MB |
| Server | HE keygen relay/aggregation | | 21.00 MB | 37.79 MB |

## 2. Per-query preprocessing (offline phase, modelled)

### 2a. Compute time

| component | Server | C1 (evaluator) | each other client |
|---|---|---|---|
| GC garbling | 268 ms | 0 ms | 0 ms |
| GC tables | 0 ms | 0 ms | 0 ms |
| OT extension | 33 ms | 4 ms | 4 ms |
| Beaver triples (HE) | 19 ms | 14 ms | 18 ms |
| Read correlations (HE) | 39.2 min | 5.7 s | 5.8 s |
| Key-onehot alpha powers (HE) | 539 ms | 111 ms | 233 ms |
| **total** | **39.2 min** | **5.9 s** | **6.0 s** |

### 2b. Communication (sent / received)

| component | Server sent | Server recv | C1 sent | C1 recv | other client sent | other client recv |
|---|---|---|---|---|---|---|
| GC garbling | 0 B | 0 B | 0 B | 0 B | 0 B | 0 B |
| GC tables | 121.23 GB | 0 B | 0 B | 121.23 GB | 0 B | 0 B |
| OT extension | 0 B | 17.78 GB | 2.22 GB | 0 B | 2.22 GB | 0 B |
| Beaver triples (HE) | 2.03 GB | 5.84 GB | 507.52 MB | 1.14 GB | 888.43 MB | 253.92 MB |
| Read correlations (HE) | 18.40 GB | 2.27 TB | 282.22 GB | 10.36 GB | 285.67 GB | 2.30 GB |
| Key-onehot alpha powers (HE) | 60.29 GB | 52.75 GB | 3.15 MB | 33.96 GB | 11.31 GB | 7.54 GB |
| **total** | **201.96 GB** | **2.35 TB** | **284.95 GB** | **166.70 GB** | **300.09 GB** | **10.09 GB** |

Offline phase: 3,952,704 Beaver triples (483 HE batches of 8192), 3,788,569,468 GC AND gates, 4,376 (r,s,h) read correlations. All correlations are generated in one batch, so the offline critical path is 3 message flights for the HE phases (upload ciphertexts, server returns ciphertexts, partial-decryption shares to C1), in parallel with 1 flight for the GC tables and 2 for OT extension.

## 3. Online phase (per query)

### 3a. Compute time

| component | Server | C1 (evaluator) | each other client |
|---|---|---|---|
| Masked 1-D reads A.(e-r) (matrix products) | 14.1 s | 0 ms | 0 ms |
| OT sender (label transfer) | 74 ms | 0 ms | 0 ms |
| GC evaluation | 0 ms | 236 ms | 0 ms |
| OT receiver | 0 ms | 9 ms | 9 ms |
| Client: masked selector e_i - r_i (all cores) | 0 ms | 112 ms | 112 ms |
| Client: Beaver products incl. distance sums (all cores) | 0 ms | 148 ms | 148 ms |
| Client: reply combination [y]+[h] | 0 ms | 50 ms | 50 ms |
| Key one-hot, local Lagrange evaluation (real, all cores) | 0 ms | 4 ms | 4 ms |
| **total busy compute** | **14.2 s** | **560 ms** | **325 ms** |

### 3b. Communication (sent / received)

| category | Server sent | Server recv | C1 sent | C1 recv | other client sent | other client recv |
|---|---|---|---|---|---|---|
| read1d_vec | 15.79 MB | 131.46 GB | 16.43 GB | 15.79 MB | 16.43 GB | 0 B |
| gc_ot | 35.56 GB | 138.90 MB | 17.36 MB | 4.44 GB | 17.36 MB | 4.44 GB |
| gc_labels | 0 B | 0 B | 0 B | 15.56 GB | 2.22 GB | 0 B |
| read1d_adj | 32.77 KB | 8.19 GB | 1.02 GB | 32.77 KB | 1.02 GB | 0 B |
| beaver_dist | 0 B | 0 B | 220.90 MB | 220.90 MB | 220.90 MB | 220.90 MB |
| read1d_theta | 16.27 KB | 102.54 MB | 12.82 MB | 16.27 KB | 12.82 MB | 0 B |
| gc_out | 0 B | 0 B | 62.67 MB | 0 B | 0 B | 8.95 MB |
| beaver_dict | 0 B | 0 B | 451.58 KB | 451.58 KB | 451.58 KB | 451.58 KB |
| onehot | 0 B | 0 B | 122.53 KB | 122.53 KB | 122.53 KB | 122.53 KB |
| share_query | 0 B | 0 B | 3.39 KB | 3.39 KB | 3.39 KB | 3.39 KB |
| lag_open | 192 B | 192 B | 24 B | 24 B | 24 B | 24 B |
| **total** | **35.57 GB** | **139.89 GB** | **17.77 GB** | **20.24 GB** | **19.93 GB** | **4.68 GB** |

Online rounds: **3068 message flights = 1534 round trips**. LAN communication time: 153 ms for round latency + 111.9 s for transfer = 112.1 s.

Online latency (compute of server + C1, plus LAN communication, no overlap): **2.1 min**. Wait: server idle 112.6 s, C1 idle 2.1 min, other clients idle 2.1 min.

## 4. Totals (offline + online, per query)

| party | bytes sent | bytes received | total |
|---|---|---|---|
| Server | 237.54 GB | 2.49 TB | 2.73 TB |
| C1 (evaluator) | 302.72 GB | 186.94 GB | 489.66 GB |
| each other client | 320.02 GB | 14.77 GB | 334.78 GB |
| **all parties (each byte counted once)** | **2.78 TB** | **2.78 TB** | |

Rounds: online 3068 flights (1534 RTT); offline 3 flights on the critical path (HE phases batched).