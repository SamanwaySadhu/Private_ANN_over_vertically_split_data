# gist_N1000000_m2_E32_pub: complete per-party breakdown (LAN 10 Gbps / 0.1 ms; server 448 cores, each client 448 cores; m=2, C1 = GC evaluator)

HE is used ONLY in preprocessing (threshold BFV: Beaver triples and (r,s,h) read correlations). Online uses masked plaintext values, Beaver products, and garbled circuits. Online server read time and all online byte/round counts are measured from the executed protocol; HE/GC/OT preprocessing times and bytes are modelled from native micro-benchmarks (calib/).

## 1. One-time preprocessing

| party | component | time | bytes sent | bytes received |
|---|---|---|---|---|
| Server | HNSW build (hnswlib, 448 cores) | 23.8 s | | |
| Server | graph import | 5.1 s | | |
| Server | flatten + LSH + cuckoo tables | 50.0 s | | |
| Server | **total (measured)** | **83.3 s** | | |
| Client C1 | HE threshold keygen (modelled) | 26 ms | 4.72 MB | 2.62 MB |
| Client C2 | HE threshold keygen (modelled) | 26 ms | 4.72 MB | 2.62 MB |
| Server | HE keygen relay/aggregation | | 5.25 MB | 9.45 MB |

## 2. Per-query preprocessing (offline phase, modelled)

### 2a. Compute time

| component | Server | C1 (evaluator) | each other client |
|---|---|---|---|
| GC garbling | 6 ms | 0 ms | 0 ms |
| GC tables | 0 ms | 0 ms | 0 ms |
| OT extension | 1 ms | 0 ms | 0 ms |
| Beaver triples (HE) | 4 ms | 4 ms | 5 ms |
| Read correlations (HE) | 9.9 min | 1.4 s | 1.5 s |
| Key-onehot alpha powers (HE) | 118 ms | 26 ms | 57 ms |
| **total** | **9.9 min** | **1.5 s** | **1.5 s** |

### 2b. Communication (sent / received)

| component | Server sent | Server recv | C1 sent | C1 recv | other client sent | other client recv |
|---|---|---|---|---|---|---|
| GC garbling | 0 B | 0 B | 0 B | 0 B | 0 B | 0 B |
| GC tables | 2.53 GB | 0 B | 0 B | 2.53 GB | 0 B | 0 B |
| OT extension | 0 B | 282.81 MB | 141.41 MB | 0 B | 141.41 MB | 0 B |
| Beaver triples (HE) | 129.33 MB | 323.11 MB | 129.24 MB | 97.04 MB | 226.25 MB | 64.66 MB |
| Read correlations (HE) | 1.17 GB | 143.17 GB | 71.29 GB | 877.35 MB | 72.17 GB | 584.60 MB |
| Key-onehot alpha powers (HE) | 3.67 GB | 1.84 GB | 3.15 MB | 2.75 GB | 2.75 GB | 1.83 GB |
| **total** | **7.49 GB** | **145.61 GB** | **71.57 GB** | **6.25 GB** | **75.29 GB** | **2.48 GB** |

Offline phase: 1,003,368 Beaver triples (123 HE batches of 8192), 78,982,440 GC AND gates, 1,112 (r,s,h) read correlations. All correlations are generated in one batch, so the offline critical path is 3 message flights for the HE phases (upload ciphertexts, server returns ciphertexts, partial-decryption shares to C1), in parallel with 1 flight for the GC tables and 2 for OT extension.

## 3. Online phase (per query)

### 3a. Compute time

| component | Server | C1 (evaluator) | each other client |
|---|---|---|---|
| Masked 1-D reads A.(e-r) (matrix products) | 3.8 s | 0 ms | 0 ms |
| OT sender (label transfer) | 1 ms | 0 ms | 0 ms |
| GC evaluation | 0 ms | 5 ms | 0 ms |
| OT receiver | 0 ms | 1 ms | 1 ms |
| Client: masked selector e_i - r_i (all cores) | 0 ms | 28 ms | 28 ms |
| Client: Beaver products incl. distance sums (all cores) | 0 ms | 42 ms | 42 ms |
| Client: reply combination [y]+[h] | 0 ms | 4 ms | 4 ms |
| Key one-hot, local Lagrange evaluation (real, all cores) | 0 ms | 3 ms | 3 ms |
| **total busy compute** | **3.8 s** | **83 ms** | **78 ms** |

### 3b. Communication (sent / received)

| category | Server sent | Server recv | C1 sent | C1 recv | other client sent | other client recv |
|---|---|---|---|---|---|---|
| read1d_vec | 3.98 MB | 8.29 GB | 4.14 GB | 3.98 MB | 4.14 GB | 0 B |
| gc_ot | 565.63 MB | 2.21 MB | 1.10 MB | 282.81 MB | 1.10 MB | 282.81 MB |
| read1d_adj | 8.19 KB | 512.00 MB | 256.00 MB | 8.19 KB | 256.00 MB | 0 B |
| gc_labels | 0 B | 0 B | 0 B | 141.41 MB | 141.41 MB | 0 B |
| read1d_theta | 15.84 KB | 25.64 MB | 12.82 MB | 15.84 KB | 12.82 MB | 0 B |
| beaver_dist | 0 B | 0 B | 7.96 MB | 7.96 MB | 7.96 MB | 7.96 MB |
| gc_out | 0 B | 0 B | 567.23 KB | 0 B | 0 B | 567.23 KB |
| beaver_dict | 0 B | 0 B | 62.78 KB | 62.78 KB | 62.78 KB | 62.78 KB |
| onehot | 0 B | 0 B | 4.45 KB | 4.45 KB | 4.45 KB | 4.45 KB |
| share_query | 0 B | 0 B | 1.92 KB | 1.92 KB | 1.92 KB | 1.92 KB |
| lag_open | 48 B | 48 B | 24 B | 24 B | 24 B | 24 B |
| **total** | **569.63 MB** | **8.83 GB** | **4.42 GB** | **436.26 MB** | **4.56 GB** | **291.41 MB** |

Online rounds: **956 message flights = 478 round trips**. LAN communication time: 48 ms for round latency + 7.1 s for transfer = 7.1 s.

Online latency (compute of server + C1, plus LAN communication, no overlap): **11.0 s**. Wait: server idle 7.2 s, C1 idle 10.9 s, other clients idle 10.9 s.

## 4. Totals (offline + online, per query)

| party | bytes sent | bytes received | total |
|---|---|---|---|
| Server | 8.06 GB | 154.44 GB | 162.50 GB |
| C1 (evaluator) | 75.99 GB | 6.69 GB | 82.68 GB |
| each other client | 79.85 GB | 2.77 GB | 82.63 GB |
| **all parties (each byte counted once)** | **163.91 GB** | **163.91 GB** | |

Rounds: online 956 flights (478 RTT); offline 3 flights on the critical path (HE phases batched).