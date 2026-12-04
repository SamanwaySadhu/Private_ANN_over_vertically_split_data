# bigann_N100000_m4_E128_pub: complete per-party breakdown (LAN 10 Gbps / 0.1 ms; server 448 cores, each client 448 cores; m=4, C1 = GC evaluator)

HE is used ONLY in preprocessing (threshold BFV: Beaver triples and (r,s,h) read correlations). Online uses masked plaintext values, Beaver products, and garbled circuits. Online server read time and all online byte/round counts are measured from the executed protocol; HE/GC/OT preprocessing times and bytes are modelled from native micro-benchmarks (calib/).

## 1. One-time preprocessing

| party | component | time | bytes sent | bytes received |
|---|---|---|---|---|
| Server | HNSW build (hnswlib, 448 cores) | 1.0 s | | |
| Server | graph import | 168 ms | | |
| Server | flatten + LSH + cuckoo tables | 3.8 s | | |
| Server | **total (measured)** | **5.2 s** | | |
| Client C1 | HE threshold keygen (modelled) | 28 ms | 4.72 MB | 2.62 MB |
| Client C2 | HE threshold keygen (modelled) | 28 ms | 4.72 MB | 2.62 MB |
| Client C3 | HE threshold keygen (modelled) | 28 ms | 4.72 MB | 2.62 MB |
| Client C4 | HE threshold keygen (modelled) | 28 ms | 4.72 MB | 2.62 MB |
| Server | HE keygen relay/aggregation | | 10.50 MB | 18.89 MB |

## 2. Per-query preprocessing (offline phase, modelled)

### 2a. Compute time

| component | Server | C1 (evaluator) | each other client |
|---|---|---|---|
| GC garbling | 145 ms | 0 ms | 0 ms |
| GC tables | 0 ms | 0 ms | 0 ms |
| OT extension | 16 ms | 4 ms | 4 ms |
| Beaver triples (HE) | 2 ms | 2 ms | 2 ms |
| Read correlations (HE) | 4.0 min | 637 ms | 675 ms |
| Key-onehot alpha powers (HE) | 150 ms | 32 ms | 70 ms |
| **total** | **4.0 min** | **675 ms** | **752 ms** |

### 2b. Communication (sent / received)

| component | Server sent | Server recv | C1 sent | C1 recv | other client sent | other client recv |
|---|---|---|---|---|---|---|
| GC garbling | 0 B | 0 B | 0 B | 0 B | 0 B | 0 B |
| GC tables | 65.88 GB | 0 B | 0 B | 65.88 GB | 0 B | 0 B |
| OT extension | 0 B | 8.89 GB | 2.22 GB | 0 B | 2.22 GB | 0 B |
| Beaver triples (HE) | 136.69 MB | 375.65 MB | 68.30 MB | 85.51 MB | 119.56 MB | 34.17 MB |
| Read correlations (HE) | 9.20 GB | 126.22 GB | 29.83 GB | 5.76 GB | 33.28 GB | 2.30 GB |
| Key-onehot alpha powers (HE) | 9.02 GB | 6.77 GB | 3.15 MB | 5.64 GB | 3.38 GB | 2.25 GB |
| **total** | **84.24 GB** | **142.26 GB** | **32.12 GB** | **77.37 GB** | **39.01 GB** | **4.59 GB** |

Offline phase: 530,776 Beaver triples (65 HE batches of 8192), 2,058,826,276 GC AND gates, 4,376 (r,s,h) read correlations. All correlations are generated in one batch, so the offline critical path is 3 message flights for the HE phases (upload ciphertexts, server returns ciphertexts, partial-decryption shares to C1), in parallel with 1 flight for the GC tables and 2 for OT extension.

## 3. Online phase (per query)

### 3a. Compute time

| component | Server | C1 (evaluator) | each other client |
|---|---|---|---|
| Masked 1-D reads A.(e-r) (matrix products) | 467 ms | 0 ms | 0 ms |
| OT sender (label transfer) | 37 ms | 0 ms | 0 ms |
| GC evaluation | 0 ms | 128 ms | 0 ms |
| OT receiver | 0 ms | 9 ms | 9 ms |
| Client: masked selector e_i - r_i (all cores) | 0 ms | 91 ms | 91 ms |
| Client: Beaver products incl. distance sums (all cores) | 0 ms | 136 ms | 136 ms |
| Client: reply combination [y]+[h] | 0 ms | 4 ms | 4 ms |
| Key one-hot, local Lagrange evaluation (real, all cores) | 0 ms | 3 ms | 3 ms |
| **total busy compute** | **505 ms** | **371 ms** | **243 ms** |

### 3b. Communication (sent / received)

| category | Server sent | Server recv | C1 sent | C1 recv | other client sent | other client recv |
|---|---|---|---|---|---|---|
| gc_ot | 17.78 GB | 69.45 MB | 17.36 MB | 4.44 GB | 17.36 MB | 4.44 GB |
| gc_labels | 0 B | 0 B | 0 B | 6.67 GB | 2.22 GB | 0 B |
| read1d_vec | 2.12 MB | 6.57 GB | 1.64 GB | 2.12 MB | 1.64 GB | 0 B |
| read1d_adj | 32.77 KB | 409.60 MB | 102.40 MB | 32.77 KB | 102.40 MB | 0 B |
| beaver_dist | 0 B | 0 B | 12.62 MB | 12.62 MB | 12.62 MB | 12.62 MB |
| gc_out | 0 B | 0 B | 26.86 MB | 0 B | 0 B | 8.95 MB |
| read1d_theta | 9.79 KB | 5.10 MB | 1.28 MB | 9.79 KB | 1.28 MB | 0 B |
| beaver_dict | 0 B | 0 B | 115.78 KB | 115.78 KB | 115.78 KB | 115.78 KB |
| onehot | 0 B | 0 B | 52.51 KB | 52.51 KB | 52.51 KB | 52.51 KB |
| share_query | 0 B | 0 B | 396 B | 396 B | 396 B | 396 B |
| lag_open | 96 B | 96 B | 24 B | 24 B | 24 B | 24 B |
| **total** | **17.78 GB** | **7.06 GB** | **1.80 GB** | **11.13 GB** | **4.00 GB** | **4.47 GB** |

Online rounds: **3068 message flights = 1534 round trips**. LAN communication time: 153 ms for round latency + 14.2 s for transfer = 14.4 s.

Online latency (compute of server + C1, plus LAN communication, no overlap): **15.3 s**. Wait: server idle 14.7 s, C1 idle 14.9 s, other clients idle 15.0 s.

## 4. Totals (offline + online, per query)

| party | bytes sent | bytes received | total |
|---|---|---|---|
| Server | 102.02 GB | 149.31 GB | 251.33 GB |
| C1 (evaluator) | 33.93 GB | 88.49 GB | 122.42 GB |
| each other client | 43.01 GB | 9.06 GB | 52.06 GB |
| **all parties (each byte counted once)** | **264.97 GB** | **264.97 GB** | |

Rounds: online 3068 flights (1534 RTT); offline 3 flights on the critical path (HE phases batched).