# gist_N1000000_m4_E128_pub: complete per-party breakdown (LAN 10 Gbps / 0.1 ms; server 448 cores, each client 448 cores; m=4, C1 = GC evaluator)

HE is used ONLY in preprocessing (threshold BFV: Beaver triples and (r,s,h) read correlations). Online uses masked plaintext values, Beaver products, and garbled circuits. Online server read time and all online byte/round counts are measured from the executed protocol; HE/GC/OT preprocessing times and bytes are modelled from native micro-benchmarks (calib/).

## 1. One-time preprocessing

| party | component | time | bytes sent | bytes received |
|---|---|---|---|---|
| Server | HNSW build (hnswlib, 448 cores) | 24.0 s | | |
| Server | graph import | 4.8 s | | |
| Server | flatten + LSH + cuckoo tables | 49.3 s | | |
| Server | **total (measured)** | **82.5 s** | | |
| Client C1 | HE threshold keygen (modelled) | 28 ms | 4.72 MB | 2.62 MB |
| Client C2 | HE threshold keygen (modelled) | 28 ms | 4.72 MB | 2.62 MB |
| Client C3 | HE threshold keygen (modelled) | 28 ms | 4.72 MB | 2.62 MB |
| Client C4 | HE threshold keygen (modelled) | 28 ms | 4.72 MB | 2.62 MB |
| Server | HE keygen relay/aggregation | | 10.50 MB | 18.89 MB |

## 2. Per-query preprocessing (offline phase, modelled)

### 2a. Compute time

| component | Server | C1 (evaluator) | each other client |
|---|---|---|---|
| GC garbling | 150 ms | 0 ms | 0 ms |
| GC tables | 0 ms | 0 ms | 0 ms |
| OT extension | 16 ms | 4 ms | 4 ms |
| Beaver triples (HE) | 17 ms | 14 ms | 18 ms |
| Read correlations (HE) | 39.0 min | 5.7 s | 5.8 s |
| Key-onehot alpha powers (HE) | 255 ms | 55 ms | 119 ms |
| **total** | **39.1 min** | **5.8 s** | **5.9 s** |

### 2b. Communication (sent / received)

| component | Server sent | Server recv | C1 sent | C1 recv | other client sent | other client recv |
|---|---|---|---|---|---|---|
| GC garbling | 0 B | 0 B | 0 B | 0 B | 0 B | 0 B |
| GC tables | 67.90 GB | 0 B | 0 B | 67.90 GB | 0 B | 0 B |
| OT extension | 0 B | 8.89 GB | 2.22 GB | 0 B | 2.22 GB | 0 B |
| Beaver triples (HE) | 1.02 GB | 2.79 GB | 507.52 MB | 635.39 MB | 888.43 MB | 253.92 MB |
| Read correlations (HE) | 9.20 GB | 1.14 TB | 282.22 GB | 5.76 GB | 285.67 GB | 2.30 GB |
| Key-onehot alpha powers (HE) | 15.34 GB | 11.51 GB | 3.15 MB | 9.60 GB | 5.76 GB | 3.84 GB |
| **total** | **93.46 GB** | **1.16 TB** | **284.95 GB** | **83.89 GB** | **294.54 GB** | **6.39 GB** |

Offline phase: 3,952,848 Beaver triples (483 HE batches of 8192), 2,121,757,252 GC AND gates, 4,376 (r,s,h) read correlations. All correlations are generated in one batch, so the offline critical path is 3 message flights for the HE phases (upload ciphertexts, server returns ciphertexts, partial-decryption shares to C1), in parallel with 1 flight for the GC tables and 2 for OT extension.

## 3. Online phase (per query)

### 3a. Compute time

| component | Server | C1 (evaluator) | each other client |
|---|---|---|---|
| Masked 1-D reads A.(e-r) (matrix products) | 12.4 s | 0 ms | 0 ms |
| OT sender (label transfer) | 37 ms | 0 ms | 0 ms |
| GC evaluation | 0 ms | 132 ms | 0 ms |
| OT receiver | 0 ms | 9 ms | 9 ms |
| Client: masked selector e_i - r_i (all cores) | 0 ms | 98 ms | 98 ms |
| Client: Beaver products incl. distance sums (all cores) | 0 ms | 133 ms | 133 ms |
| Client: reply combination [y]+[h] | 0 ms | 16 ms | 16 ms |
| Key one-hot, local Lagrange evaluation (real, all cores) | 0 ms | 3 ms | 3 ms |
| **total busy compute** | **12.5 s** | **391 ms** | **259 ms** |

### 3b. Communication (sent / received)

| category | Server sent | Server recv | C1 sent | C1 recv | other client sent | other client recv |
|---|---|---|---|---|---|---|
| read1d_vec | 15.79 MB | 65.73 GB | 16.43 GB | 15.79 MB | 16.43 GB | 0 B |
| gc_ot | 17.78 GB | 69.45 MB | 17.36 MB | 4.44 GB | 17.36 MB | 4.44 GB |
| gc_labels | 0 B | 0 B | 0 B | 6.67 GB | 2.22 GB | 0 B |
| read1d_adj | 32.77 KB | 4.10 GB | 1.02 GB | 32.77 KB | 1.02 GB | 0 B |
| beaver_dist | 0 B | 0 B | 94.67 MB | 94.67 MB | 94.67 MB | 94.67 MB |
| read1d_theta | 16.56 KB | 51.27 MB | 12.82 MB | 16.56 KB | 12.82 MB | 0 B |
| gc_out | 0 B | 0 B | 26.86 MB | 0 B | 0 B | 8.95 MB |
| beaver_dict | 0 B | 0 B | 196.99 KB | 196.99 KB | 196.99 KB | 196.99 KB |
| onehot | 0 B | 0 B | 52.51 KB | 52.51 KB | 52.51 KB | 52.51 KB |
| share_query | 0 B | 0 B | 2.89 KB | 2.89 KB | 2.89 KB | 2.89 KB |
| lag_open | 96 B | 96 B | 24 B | 24 B | 24 B | 24 B |
| **total** | **17.80 GB** | **69.94 GB** | **17.61 GB** | **11.22 GB** | **19.80 GB** | **4.55 GB** |

Online rounds: **3068 message flights = 1534 round trips**. LAN communication time: 153 ms for round latency + 56.0 s for transfer = 56.1 s.

Online latency (compute of server + C1, plus LAN communication, no overlap): **69.0 s**. Wait: server idle 56.5 s, C1 idle 68.6 s, other clients idle 68.7 s.

## 4. Totals (offline + online, per query)

| party | bytes sent | bytes received | total |
|---|---|---|---|
| Server | 111.25 GB | 1.23 TB | 1.34 TB |
| C1 (evaluator) | 302.56 GB | 95.11 GB | 397.67 GB |
| each other client | 314.34 GB | 10.94 GB | 325.28 GB |
| **all parties (each byte counted once)** | **1.36 TB** | **1.36 TB** | |

Rounds: online 3068 flights (1534 RTT); offline 3 flights on the critical path (HE phases batched).