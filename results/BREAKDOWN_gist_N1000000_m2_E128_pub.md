# gist_N1000000_m2_E128_pub: complete per-party breakdown (LAN 10 Gbps / 0.1 ms; server 448 cores, each client 448 cores; m=2, C1 = GC evaluator)

HE is used ONLY in preprocessing (threshold BFV: Beaver triples and (r,s,h) read correlations). Online uses masked plaintext values, Beaver products, and garbled circuits. Online server read time and all online byte/round counts are measured from the executed protocol; HE/GC/OT preprocessing times and bytes are modelled from native micro-benchmarks (calib/).

## 1. One-time preprocessing

| party | component | time | bytes sent | bytes received |
|---|---|---|---|---|
| Server | HNSW build (hnswlib, 448 cores) | 39.5 s | | |
| Server | graph import | 4.9 s | | |
| Server | flatten + LSH + cuckoo tables | 48.5 s | | |
| Server | **total (measured)** | **97.3 s** | | |
| Client C1 | HE threshold keygen (modelled) | 26 ms | 4.72 MB | 2.62 MB |
| Client C2 | HE threshold keygen (modelled) | 26 ms | 4.72 MB | 2.62 MB |
| Server | HE keygen relay/aggregation | | 5.25 MB | 9.45 MB |

## 2. Per-query preprocessing (offline phase, modelled)

### 2a. Compute time

| component | Server | C1 (evaluator) | each other client |
|---|---|---|---|
| GC garbling | 91 ms | 0 ms | 0 ms |
| GC tables | 0 ms | 0 ms | 0 ms |
| OT extension | 8 ms | 4 ms | 4 ms |
| Beaver triples (HE) | 16 ms | 14 ms | 18 ms |
| Read correlations (HE) | 39.2 min | 5.7 s | 5.8 s |
| Key-onehot alpha powers (HE) | 114 ms | 25 ms | 55 ms |
| **total** | **39.2 min** | **5.8 s** | **5.8 s** |

### 2b. Communication (sent / received)

| component | Server sent | Server recv | C1 sent | C1 recv | other client sent | other client recv |
|---|---|---|---|---|---|---|
| GC garbling | 0 B | 0 B | 0 B | 0 B | 0 B | 0 B |
| GC tables | 41.23 GB | 0 B | 0 B | 41.23 GB | 0 B | 0 B |
| OT extension | 0 B | 4.44 GB | 2.22 GB | 0 B | 2.22 GB | 0 B |
| Beaver triples (HE) | 507.85 MB | 1.27 GB | 507.52 MB | 381.08 MB | 888.43 MB | 253.92 MB |
| Read correlations (HE) | 4.60 GB | 566.73 GB | 282.22 GB | 3.45 GB | 285.67 GB | 2.30 GB |
| Key-onehot alpha powers (HE) | 3.57 GB | 1.79 GB | 3.15 MB | 2.68 GB | 2.68 GB | 1.78 GB |
| **total** | **49.90 GB** | **574.24 GB** | **284.95 GB** | **47.74 GB** | **291.46 GB** | **4.34 GB** |

Offline phase: 3,952,272 Beaver triples (483 HE batches of 8192), 1,288,351,144 GC AND gates, 4,376 (r,s,h) read correlations. All correlations are generated in one batch, so the offline critical path is 3 message flights for the HE phases (upload ciphertexts, server returns ciphertexts, partial-decryption shares to C1), in parallel with 1 flight for the GC tables and 2 for OT extension.

## 3. Online phase (per query)

### 3a. Compute time

| component | Server | C1 (evaluator) | each other client |
|---|---|---|---|
| Masked 1-D reads A.(e-r) (matrix products) | 12.1 s | 0 ms | 0 ms |
| OT sender (label transfer) | 19 ms | 0 ms | 0 ms |
| GC evaluation | 0 ms | 80 ms | 0 ms |
| OT receiver | 0 ms | 9 ms | 9 ms |
| Client: masked selector e_i - r_i (all cores) | 0 ms | 100 ms | 100 ms |
| Client: Beaver products incl. distance sums (all cores) | 0 ms | 132 ms | 132 ms |
| Client: reply combination [y]+[h] | 0 ms | 16 ms | 16 ms |
| Key one-hot, local Lagrange evaluation (real, all cores) | 0 ms | 3 ms | 3 ms |
| **total busy compute** | **12.1 s** | **340 ms** | **260 ms** |

### 3b. Communication (sent / received)

| category | Server sent | Server recv | C1 sent | C1 recv | other client sent | other client recv |
|---|---|---|---|---|---|---|
| read1d_vec | 15.79 MB | 32.86 GB | 16.43 GB | 15.79 MB | 16.43 GB | 0 B |
| gc_ot | 8.89 GB | 34.73 MB | 17.36 MB | 4.44 GB | 17.36 MB | 4.44 GB |
| gc_labels | 0 B | 0 B | 0 B | 2.22 GB | 2.22 GB | 0 B |
| read1d_adj | 32.77 KB | 2.05 GB | 1.02 GB | 32.77 KB | 1.02 GB | 0 B |
| beaver_dist | 0 B | 0 B | 31.56 MB | 31.56 MB | 31.56 MB | 31.56 MB |
| read1d_theta | 15.41 KB | 25.64 MB | 12.82 MB | 15.41 KB | 12.82 MB | 0 B |
| gc_out | 0 B | 0 B | 8.95 MB | 0 B | 0 B | 8.95 MB |
| beaver_dict | 0 B | 0 B | 61.06 KB | 61.06 KB | 61.06 KB | 61.06 KB |
| onehot | 0 B | 0 B | 17.50 KB | 17.50 KB | 17.50 KB | 17.50 KB |
| share_query | 0 B | 0 B | 1.92 KB | 1.92 KB | 1.92 KB | 1.92 KB |
| lag_open | 48 B | 48 B | 24 B | 24 B | 24 B | 24 B |
| **total** | **8.91 GB** | **34.97 GB** | **17.53 GB** | **6.71 GB** | **19.74 GB** | **4.49 GB** |

Online rounds: **3068 message flights = 1534 round trips**. LAN communication time: 153 ms for round latency + 28.0 s for transfer = 28.1 s.

Online latency (compute of server + C1, plus LAN communication, no overlap): **40.6 s**. Wait: server idle 28.5 s, C1 idle 40.2 s, other clients idle 40.3 s.

## 4. Totals (offline + online, per query)

| party | bytes sent | bytes received | total |
|---|---|---|---|
| Server | 58.81 GB | 609.21 GB | 668.02 GB |
| C1 (evaluator) | 302.48 GB | 54.45 GB | 356.93 GB |
| each other client | 311.20 GB | 8.82 GB | 320.02 GB |
| **all parties (each byte counted once)** | **672.48 GB** | **672.48 GB** | |

Rounds: online 3068 flights (1534 RTT); offline 3 flights on the critical path (HE phases batched).