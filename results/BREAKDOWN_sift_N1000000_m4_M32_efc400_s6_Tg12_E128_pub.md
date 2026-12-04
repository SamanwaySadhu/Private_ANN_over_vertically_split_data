# sift_N1000000_m4_M32_efc400_s6_Tg12_E128_pub: complete per-party breakdown (LAN 10 Gbps / 0.1 ms; server 448 cores, each client 448 cores; m=4, C1 = GC evaluator)

HE is used ONLY in preprocessing (threshold BFV: Beaver triples and (r,s,h) read correlations). Online uses masked plaintext values, Beaver products, and garbled circuits. Online server read time and all online byte/round counts are measured from the executed protocol; HE/GC/OT preprocessing times and bytes are modelled from native micro-benchmarks (calib/).

## 1. One-time preprocessing

| party | component | time | bytes sent | bytes received |
|---|---|---|---|---|
| Server | HNSW build (hnswlib, 448 cores) | 15.4 s | | |
| Server | graph import | 1.8 s | | |
| Server | flatten + LSH + cuckoo tables | 23.7 s | | |
| Server | **total (measured)** | **48.2 s** | | |
| Client C1 | HE threshold keygen (modelled) | 28 ms | 4.72 MB | 2.62 MB |
| Client C2 | HE threshold keygen (modelled) | 28 ms | 4.72 MB | 2.62 MB |
| Client C3 | HE threshold keygen (modelled) | 28 ms | 4.72 MB | 2.62 MB |
| Client C4 | HE threshold keygen (modelled) | 28 ms | 4.72 MB | 2.62 MB |
| Server | HE keygen relay/aggregation | | 10.50 MB | 18.89 MB |

## 2. Per-query preprocessing (offline phase, modelled)

### 2a. Compute time

| component | Server | C1 (evaluator) | each other client |
|---|---|---|---|
| GC garbling | 855 ms | 0 ms | 0 ms |
| GC tables | 0 ms | 0 ms | 0 ms |
| OT extension | 62 ms | 16 ms | 16 ms |
| Beaver triples (HE) | 9 ms | 7 ms | 10 ms |
| Read correlations (HE) | 21.2 min | 21.9 s | 22.1 s |
| Key-onehot alpha powers (HE) | 163 ms | 35 ms | 76 ms |
| **total** | **21.2 min** | **22.0 s** | **22.2 s** |

### 2b. Communication (sent / received)

| component | Server sent | Server recv | C1 sent | C1 recv | other client sent | other client recv |
|---|---|---|---|---|---|---|
| GC garbling | 0 B | 0 B | 0 B | 0 B | 0 B | 0 B |
| GC tables | 387.67 GB | 0 B | 0 B | 387.67 GB | 0 B | 0 B |
| OT extension | 0 B | 33.98 GB | 8.49 GB | 0 B | 8.49 GB | 0 B |
| Beaver triples (HE) | 540.44 MB | 1.49 GB | 270.05 MB | 338.08 MB | 472.73 MB | 135.11 MB |
| Read correlations (HE) | 35.04 GB | 4.33 TB | 1.08 TB | 21.92 GB | 1.09 TB | 8.76 GB |
| Key-onehot alpha powers (HE) | 9.82 GB | 7.38 GB | 3.15 MB | 6.15 GB | 3.69 GB | 2.46 GB |
| **total** | **433.08 GB** | **4.37 TB** | **1.08 TB** | **416.08 GB** | **1.10 TB** | **11.35 GB** |

Offline phase: 2,104,072 Beaver triples (257 HE batches of 8192), 12,114,827,224 GC AND gates, 16,664 (r,s,h) read correlations. All correlations are generated in one batch, so the offline critical path is 3 message flights for the HE phases (upload ciphertexts, server returns ciphertexts, partial-decryption shares to C1), in parallel with 1 flight for the GC tables and 2 for OT extension.

## 3. Online phase (per query)

### 3a. Compute time

| component | Server | C1 (evaluator) | each other client |
|---|---|---|---|
| Masked 1-D reads A.(e-r) (matrix products) | 9.4 s | 0 ms | 0 ms |
| OT sender (label transfer) | 142 ms | 0 ms | 0 ms |
| GC evaluation | 0 ms | 753 ms | 0 ms |
| OT receiver | 0 ms | 36 ms | 36 ms |
| Client: masked selector e_i - r_i (all cores) | 0 ms | 3.6 s | 3.6 s |
| Client: Beaver products incl. distance sums (all cores) | 0 ms | 161 ms | 161 ms |
| Client: reply combination [y]+[h] | 0 ms | 9 ms | 9 ms |
| Key one-hot, local Lagrange evaluation (real, all cores) | 0 ms | 4 ms | 4 ms |
| **total busy compute** | **9.6 s** | **4.5 s** | **3.8 s** |

### 3b. Communication (sent / received)

| category | Server sent | Server recv | C1 sent | C1 recv | other client sent | other client recv |
|---|---|---|---|---|---|---|
| read1d_vec | 8.46 MB | 262.34 GB | 65.58 GB | 8.46 MB | 65.58 GB | 0 B |
| gc_ot | 67.95 GB | 265.44 MB | 66.36 MB | 16.99 GB | 66.36 MB | 16.99 GB |
| gc_labels | 0 B | 0 B | 0 B | 25.48 GB | 8.49 GB | 0 B |
| read1d_adj | 131.07 KB | 4.10 GB | 1.02 GB | 131.07 KB | 1.02 GB | 0 B |
| beaver_dist | 0 B | 0 B | 50.37 MB | 50.37 MB | 50.37 MB | 50.37 MB |
| gc_out | 0 B | 0 B | 102.65 MB | 0 B | 0 B | 34.22 MB |
| read1d_theta | 10.66 KB | 12.14 MB | 3.03 MB | 10.66 KB | 3.03 MB | 0 B |
| onehot | 0 B | 0 B | 199.97 KB | 199.97 KB | 199.97 KB | 199.97 KB |
| beaver_dict | 0 B | 0 B | 126.14 KB | 126.14 KB | 126.14 KB | 126.14 KB |
| share_query | 0 B | 0 B | 396 B | 396 B | 396 B | 396 B |
| lag_open | 96 B | 96 B | 24 B | 24 B | 24 B | 24 B |
| **total** | **67.96 GB** | **266.71 GB** | **66.83 GB** | **42.53 GB** | **75.22 GB** | **17.07 GB** |

Online rounds: **3068 message flights = 1534 round trips**. LAN communication time: 153 ms for round latency + 3.6 min for transfer = 3.6 min.

Online latency (compute of server + C1, plus LAN communication, no overlap): **3.8 min**. Wait: server idle 3.6 min, C1 idle 3.7 min, other clients idle 3.7 min.

## 4. Totals (offline + online, per query)

| party | bytes sent | bytes received | total |
|---|---|---|---|
| Server | 501.04 GB | 4.64 TB | 5.14 TB |
| C1 (evaluator) | 1.15 TB | 458.61 GB | 1.61 TB |
| each other client | 1.18 TB | 28.42 GB | 1.21 TB |
| **all parties (each byte counted once)** | **5.18 TB** | **5.18 TB** | |

Rounds: online 3068 flights (1534 RTT); offline 3 flights on the critical path (HE phases batched).