# bigann_N100000_m4_M16_efc200_s6_Tg12_E128_pub: complete per-party breakdown (LAN 10 Gbps / 0.1 ms; server 448 cores, each client 448 cores; m=4, C1 = GC evaluator)

HE is used ONLY in preprocessing (threshold BFV: Beaver triples and (r,s,h) read correlations). Online uses masked plaintext values, Beaver products, and garbled circuits. Online server read time and all online byte/round counts are measured from the executed protocol; HE/GC/OT preprocessing times and bytes are modelled from native micro-benchmarks (calib/).

## 1. One-time preprocessing

| party | component | time | bytes sent | bytes received |
|---|---|---|---|---|
| Server | HNSW build (hnswlib, 448 cores) | 935 ms | | |
| Server | graph import | 172 ms | | |
| Server | flatten + LSH + cuckoo tables | 3.9 s | | |
| Server | **total (measured)** | **5.4 s** | | |
| Client C1 | HE threshold keygen (modelled) | 28 ms | 4.72 MB | 2.62 MB |
| Client C2 | HE threshold keygen (modelled) | 28 ms | 4.72 MB | 2.62 MB |
| Client C3 | HE threshold keygen (modelled) | 28 ms | 4.72 MB | 2.62 MB |
| Client C4 | HE threshold keygen (modelled) | 28 ms | 4.72 MB | 2.62 MB |
| Server | HE keygen relay/aggregation | | 10.50 MB | 18.89 MB |

## 2. Per-query preprocessing (offline phase, modelled)

### 2a. Compute time

| component | Server | C1 (evaluator) | each other client |
|---|---|---|---|
| GC garbling | 320 ms | 0 ms | 0 ms |
| GC tables | 0 ms | 0 ms | 0 ms |
| OT extension | 32 ms | 8 ms | 8 ms |
| Beaver triples (HE) | 5 ms | 4 ms | 5 ms |
| Read correlations (HE) | 8.0 min | 1.2 s | 1.3 s |
| Key-onehot alpha powers (HE) | 143 ms | 31 ms | 67 ms |
| **total** | **8.0 min** | **1.3 s** | **1.4 s** |

### 2b. Communication (sent / received)

| component | Server sent | Server recv | C1 sent | C1 recv | other client sent | other client recv |
|---|---|---|---|---|---|---|
| GC garbling | 0 B | 0 B | 0 B | 0 B | 0 B | 0 B |
| GC tables | 145.11 GB | 0 B | 0 B | 145.11 GB | 0 B | 0 B |
| OT extension | 0 B | 17.25 GB | 4.31 GB | 0 B | 4.31 GB | 0 B |
| Beaver triples (HE) | 271.27 MB | 745.51 MB | 135.55 MB | 169.70 MB | 237.28 MB | 67.82 MB |
| Read correlations (HE) | 17.82 GB | 244.53 GB | 57.79 GB | 11.14 GB | 64.48 GB | 4.45 GB |
| Key-onehot alpha powers (HE) | 8.61 GB | 6.47 GB | 3.15 MB | 5.39 GB | 3.23 GB | 2.15 GB |
| **total** | **171.81 GB** | **268.99 GB** | **62.25 GB** | **161.81 GB** | **72.26 GB** | **6.68 GB** |

Offline phase: 1,054,848 Beaver triples (129 HE batches of 8192), 4,534,569,496 GC AND gates, 8,472 (r,s,h) read correlations. All correlations are generated in one batch, so the offline critical path is 3 message flights for the HE phases (upload ciphertexts, server returns ciphertexts, partial-decryption shares to C1), in parallel with 1 flight for the GC tables and 2 for OT extension.

## 3. Online phase (per query)

### 3a. Compute time

| component | Server | C1 (evaluator) | each other client |
|---|---|---|---|
| Masked 1-D reads A.(e-r) (matrix products) | 556 ms | 0 ms | 0 ms |
| OT sender (label transfer) | 72 ms | 0 ms | 0 ms |
| GC evaluation | 0 ms | 282 ms | 0 ms |
| OT receiver | 0 ms | 18 ms | 18 ms |
| Client: masked selector e_i - r_i (all cores) | 0 ms | 91 ms | 91 ms |
| Client: Beaver products incl. distance sums (all cores) | 0 ms | 133 ms | 133 ms |
| Client: reply combination [y]+[h] | 0 ms | 5 ms | 5 ms |
| Key one-hot, local Lagrange evaluation (real, all cores) | 0 ms | 3 ms | 3 ms |
| **total busy compute** | **628 ms** | **532 ms** | **250 ms** |

### 3b. Communication (sent / received)

| category | Server sent | Server recv | C1 sent | C1 recv | other client sent | other client recv |
|---|---|---|---|---|---|---|
| gc_ot | 34.50 GB | 134.78 MB | 33.69 MB | 8.63 GB | 33.69 MB | 8.63 GB |
| read1d_vec | 4.23 MB | 13.13 GB | 3.28 GB | 4.23 MB | 3.28 GB | 0 B |
| gc_labels | 0 B | 0 B | 0 B | 12.94 GB | 4.31 GB | 0 B |
| read1d_adj | 65.54 KB | 409.60 MB | 102.40 MB | 65.54 KB | 102.40 MB | 0 B |
| beaver_dist | 0 B | 0 B | 25.21 MB | 25.21 MB | 25.21 MB | 25.21 MB |
| gc_out | 0 B | 0 B | 52.12 MB | 0 B | 0 B | 17.37 MB |
| read1d_theta | 9.36 KB | 2.46 MB | 614.83 KB | 9.36 KB | 614.83 KB | 0 B |
| beaver_dict | 0 B | 0 B | 110.59 KB | 110.59 KB | 110.59 KB | 110.59 KB |
| onehot | 0 B | 0 B | 101.66 KB | 101.66 KB | 101.66 KB | 101.66 KB |
| share_query | 0 B | 0 B | 396 B | 396 B | 396 B | 396 B |
| lag_open | 96 B | 96 B | 24 B | 24 B | 24 B | 24 B |
| **total** | **34.51 GB** | **13.67 GB** | **3.50 GB** | **21.59 GB** | **7.76 GB** | **8.67 GB** |

Online rounds: **3068 message flights = 1534 round trips**. LAN communication time: 153 ms for round latency + 27.6 s for transfer = 27.8 s.

Online latency (compute of server + C1, plus LAN communication, no overlap): **28.9 s**. Wait: server idle 28.3 s, C1 idle 28.4 s, other clients idle 28.7 s.

## 4. Totals (offline + online, per query)

| party | bytes sent | bytes received | total |
|---|---|---|---|
| Server | 206.31 GB | 282.67 GB | 488.98 GB |
| C1 (evaluator) | 65.74 GB | 183.40 GB | 249.15 GB |
| each other client | 80.02 GB | 15.34 GB | 95.36 GB |
| **all parties (each byte counted once)** | **512.10 GB** | **512.10 GB** | |

Rounds: online 3068 flights (1534 RTT); offline 3 flights on the critical path (HE phases batched).