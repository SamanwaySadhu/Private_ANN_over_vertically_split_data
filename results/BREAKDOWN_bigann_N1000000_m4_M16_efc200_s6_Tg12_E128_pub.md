# bigann_N1000000_m4_M16_efc200_s6_Tg12_E128_pub: complete per-party breakdown (LAN 10 Gbps / 0.1 ms; server 448 cores, each client 448 cores; m=4, C1 = GC evaluator)

HE is used ONLY in preprocessing (threshold BFV: Beaver triples and (r,s,h) read correlations). Online uses masked plaintext values, Beaver products, and garbled circuits. Online server read time and all online byte/round counts are measured from the executed protocol; HE/GC/OT preprocessing times and bytes are modelled from native micro-benchmarks (calib/).

## 1. One-time preprocessing

| party | component | time | bytes sent | bytes received |
|---|---|---|---|---|
| Server | HNSW build (hnswlib, 448 cores) | 13.5 s | | |
| Server | graph import | 1.6 s | | |
| Server | flatten + LSH + cuckoo tables | 21.0 s | | |
| Server | **total (measured)** | **42.2 s** | | |
| Client C1 | HE threshold keygen (modelled) | 28 ms | 4.72 MB | 2.62 MB |
| Client C2 | HE threshold keygen (modelled) | 28 ms | 4.72 MB | 2.62 MB |
| Client C3 | HE threshold keygen (modelled) | 28 ms | 4.72 MB | 2.62 MB |
| Client C4 | HE threshold keygen (modelled) | 28 ms | 4.72 MB | 2.62 MB |
| Server | HE keygen relay/aggregation | | 10.50 MB | 18.89 MB |

## 2. Per-query preprocessing (offline phase, modelled)

### 2a. Compute time

| component | Server | C1 (evaluator) | each other client |
|---|---|---|---|
| GC garbling | 335 ms | 0 ms | 0 ms |
| GC tables | 0 ms | 0 ms | 0 ms |
| OT extension | 32 ms | 8 ms | 8 ms |
| Beaver triples (HE) | 5 ms | 4 ms | 5 ms |
| Read correlations (HE) | 10.6 min | 11.1 s | 11.2 s |
| Key-onehot alpha powers (HE) | 156 ms | 34 ms | 73 ms |
| **total** | **10.6 min** | **11.2 s** | **11.3 s** |

### 2b. Communication (sent / received)

| component | Server sent | Server recv | C1 sent | C1 recv | other client sent | other client recv |
|---|---|---|---|---|---|---|
| GC garbling | 0 B | 0 B | 0 B | 0 B | 0 B | 0 B |
| GC tables | 151.76 GB | 0 B | 0 B | 151.76 GB | 0 B | 0 B |
| OT extension | 0 B | 17.25 GB | 4.31 GB | 0 B | 4.31 GB | 0 B |
| Beaver triples (HE) | 271.27 MB | 745.51 MB | 135.55 MB | 169.70 MB | 237.28 MB | 67.82 MB |
| Read correlations (HE) | 17.82 GB | 2.20 TB | 546.80 GB | 11.14 GB | 553.48 GB | 4.45 GB |
| Key-onehot alpha powers (HE) | 9.42 GB | 7.07 GB | 3.15 MB | 5.89 GB | 3.54 GB | 2.36 GB |
| **total** | **179.27 GB** | **2.23 TB** | **551.25 GB** | **168.97 GB** | **561.57 GB** | **6.88 GB** |

Offline phase: 1,055,280 Beaver triples (129 HE batches of 8192), 4,742,494,180 GC AND gates, 8,472 (r,s,h) read correlations. All correlations are generated in one batch, so the offline critical path is 3 message flights for the HE phases (upload ciphertexts, server returns ciphertexts, partial-decryption shares to C1), in parallel with 1 flight for the GC tables and 2 for OT extension.

## 3. Online phase (per query)

### 3a. Compute time

| component | Server | C1 (evaluator) | each other client |
|---|---|---|---|
| Masked 1-D reads A.(e-r) (matrix products) | 4.3 s | 0 ms | 0 ms |
| OT sender (label transfer) | 72 ms | 0 ms | 0 ms |
| GC evaluation | 0 ms | 295 ms | 0 ms |
| OT receiver | 0 ms | 18 ms | 18 ms |
| Client: masked selector e_i - r_i (all cores) | 0 ms | 229 ms | 229 ms |
| Client: Beaver products incl. distance sums (all cores) | 0 ms | 150 ms | 150 ms |
| Client: reply combination [y]+[h] | 0 ms | 5 ms | 5 ms |
| Key one-hot, local Lagrange evaluation (real, all cores) | 0 ms | 3 ms | 3 ms |
| **total busy compute** | **4.4 s** | **701 ms** | **406 ms** |

### 3b. Communication (sent / received)

| category | Server sent | Server recv | C1 sent | C1 recv | other client sent | other client recv |
|---|---|---|---|---|---|---|
| read1d_vec | 4.23 MB | 131.26 GB | 32.82 GB | 4.23 MB | 32.82 GB | 0 B |
| gc_ot | 34.50 GB | 134.78 MB | 33.69 MB | 8.63 GB | 33.69 MB | 8.63 GB |
| gc_labels | 0 B | 0 B | 0 B | 12.94 GB | 4.31 GB | 0 B |
| read1d_adj | 65.54 KB | 4.10 GB | 1.02 GB | 65.54 KB | 1.02 GB | 0 B |
| beaver_dist | 0 B | 0 B | 25.21 MB | 25.21 MB | 25.21 MB | 25.21 MB |
| gc_out | 0 B | 0 B | 52.12 MB | 0 B | 0 B | 17.37 MB |
| read1d_theta | 10.22 KB | 24.69 MB | 6.17 MB | 10.22 KB | 6.17 MB | 0 B |
| beaver_dict | 0 B | 0 B | 120.96 KB | 120.96 KB | 120.96 KB | 120.96 KB |
| onehot | 0 B | 0 B | 101.66 KB | 101.66 KB | 101.66 KB | 101.66 KB |
| share_query | 0 B | 0 B | 396 B | 396 B | 396 B | 396 B |
| lag_open | 96 B | 96 B | 24 B | 24 B | 24 B | 24 B |
| **total** | **34.51 GB** | **135.52 GB** | **33.96 GB** | **21.59 GB** | **38.22 GB** | **8.67 GB** |

Online rounds: **3068 message flights = 1534 round trips**. LAN communication time: 153 ms for round latency + 108.4 s for transfer = 108.6 s.

Online latency (compute of server + C1, plus LAN communication, no overlap): **113.7 s**. Wait: server idle 109.3 s, C1 idle 113.0 s, other clients idle 113.2 s.

## 4. Totals (offline + online, per query)

| party | bytes sent | bytes received | total |
|---|---|---|---|
| Server | 213.78 GB | 2.36 TB | 2.57 TB |
| C1 (evaluator) | 585.21 GB | 190.56 GB | 775.77 GB |
| each other client | 599.79 GB | 15.55 GB | 615.33 GB |
| **all parties (each byte counted once)** | **2.60 TB** | **2.60 TB** | |

Rounds: online 3068 flights (1534 RTT); offline 3 flights on the critical path (HE phases batched).