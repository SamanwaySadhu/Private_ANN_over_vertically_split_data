# sift_N1000000_m4_M16_efc200_s6_Tg12_E256_pub: complete per-party breakdown (LAN 10 Gbps / 0.1 ms; server 448 cores, each client 448 cores; m=4, C1 = GC evaluator)

HE is used ONLY in preprocessing (threshold BFV: Beaver triples and (r,s,h) read correlations). Online uses masked plaintext values, Beaver products, and garbled circuits. Online server read time and all online byte/round counts are measured from the executed protocol; HE/GC/OT preprocessing times and bytes are modelled from native micro-benchmarks (calib/).

## 1. One-time preprocessing

| party | component | time | bytes sent | bytes received |
|---|---|---|---|---|
| Server | HNSW build (hnswlib, 448 cores) | 12.6 s | | |
| Server | graph import | 1.6 s | | |
| Server | flatten + LSH + cuckoo tables | 19.6 s | | |
| Server | **total (measured)** | **39.6 s** | | |
| Client C1 | HE threshold keygen (modelled) | 28 ms | 4.72 MB | 2.62 MB |
| Client C2 | HE threshold keygen (modelled) | 28 ms | 4.72 MB | 2.62 MB |
| Client C3 | HE threshold keygen (modelled) | 28 ms | 4.72 MB | 2.62 MB |
| Client C4 | HE threshold keygen (modelled) | 28 ms | 4.72 MB | 2.62 MB |
| Server | HE keygen relay/aggregation | | 10.50 MB | 18.89 MB |

## 2. Per-query preprocessing (offline phase, modelled)

### 2a. Compute time

| component | Server | C1 (evaluator) | each other client |
|---|---|---|---|
| GC garbling | 1.3 s | 0 ms | 0 ms |
| GC tables | 0 ms | 0 ms | 0 ms |
| OT extension | 126 ms | 32 ms | 32 ms |
| Beaver triples (HE) | 9 ms | 7 ms | 10 ms |
| Read correlations (HE) | 21.2 min | 22.2 s | 22.4 s |
| Key-onehot alpha powers (HE) | 161 ms | 35 ms | 75 ms |
| **total** | **21.2 min** | **22.3 s** | **22.5 s** |

### 2b. Communication (sent / received)

| component | Server sent | Server recv | C1 sent | C1 recv | other client sent | other client recv |
|---|---|---|---|---|---|---|
| GC garbling | 0 B | 0 B | 0 B | 0 B | 0 B | 0 B |
| GC tables | 608.87 GB | 0 B | 0 B | 608.87 GB | 0 B | 0 B |
| OT extension | 0 B | 68.83 GB | 17.21 GB | 0 B | 17.21 GB | 0 B |
| Beaver triples (HE) | 540.44 MB | 1.49 GB | 270.05 MB | 338.08 MB | 472.73 MB | 135.11 MB |
| Read correlations (HE) | 35.58 GB | 4.40 TB | 1.09 TB | 22.26 GB | 1.11 TB | 8.90 GB |
| Key-onehot alpha powers (HE) | 9.69 GB | 7.28 GB | 3.15 MB | 6.06 GB | 3.64 GB | 2.42 GB |
| **total** | **654.68 GB** | **4.48 TB** | **1.11 TB** | **637.53 GB** | **1.13 TB** | **11.45 GB** |

Offline phase: 2,104,000 Beaver triples (257 HE batches of 8192), 19,027,176,420 GC AND gates, 16,920 (r,s,h) read correlations. All correlations are generated in one batch, so the offline critical path is 3 message flights for the HE phases (upload ciphertexts, server returns ciphertexts, partial-decryption shares to C1), in parallel with 1 flight for the GC tables and 2 for OT extension.

## 3. Online phase (per query)

### 3a. Compute time

| component | Server | C1 (evaluator) | each other client |
|---|---|---|---|
| Masked 1-D reads A.(e-r) (matrix products) | 11.5 s | 0 ms | 0 ms |
| OT sender (label transfer) | 288 ms | 0 ms | 0 ms |
| GC evaluation | 0 ms | 1.2 s | 0 ms |
| OT receiver | 0 ms | 72 ms | 72 ms |
| Client: masked selector e_i - r_i (all cores) | 0 ms | 400 ms | 400 ms |
| Client: Beaver products incl. distance sums (all cores) | 0 ms | 250 ms | 250 ms |
| Client: reply combination [y]+[h] | 0 ms | 10 ms | 10 ms |
| Key one-hot, local Lagrange evaluation (real, all cores) | 0 ms | 3 ms | 3 ms |
| **total busy compute** | **11.8 s** | **1.9 s** | **736 ms** |

### 3b. Communication (sent / received)

| category | Server sent | Server recv | C1 sent | C1 recv | other client sent | other client recv |
|---|---|---|---|---|---|---|
| read1d_vec | 8.46 MB | 262.34 GB | 65.58 GB | 8.46 MB | 65.58 GB | 0 B |
| gc_ot | 137.66 GB | 537.72 MB | 134.43 MB | 34.41 GB | 134.43 MB | 34.41 GB |
| gc_labels | 0 B | 0 B | 0 B | 51.62 GB | 17.21 GB | 0 B |
| read1d_adj | 131.07 KB | 8.19 GB | 2.05 GB | 131.07 KB | 2.05 GB | 0 B |
| gc_out | 0 B | 0 B | 208.05 MB | 0 B | 0 B | 69.35 MB |
| beaver_dist | 0 B | 0 B | 50.37 MB | 50.37 MB | 50.37 MB | 50.37 MB |
| read1d_theta | 10.51 KB | 24.70 MB | 6.18 MB | 10.51 KB | 6.18 MB | 0 B |
| onehot | 0 B | 0 B | 203.04 KB | 203.04 KB | 203.04 KB | 203.04 KB |
| beaver_dict | 0 B | 0 B | 124.42 KB | 124.42 KB | 124.42 KB | 124.42 KB |
| share_query | 0 B | 0 B | 396 B | 396 B | 396 B | 396 B |
| lag_open | 96 B | 96 B | 24 B | 24 B | 24 B | 24 B |
| **total** | **137.67 GB** | **271.09 GB** | **68.03 GB** | **86.09 GB** | **85.03 GB** | **34.53 GB** |

Online rounds: **5884 message flights = 2942 round trips**. LAN communication time: 294 ms for round latency + 3.6 min for transfer = 3.6 min.

Online latency (compute of server + C1, plus LAN communication, no overlap): **3.8 min**. Wait: server idle 3.7 min, C1 idle 3.8 min, other clients idle 3.8 min.

## 4. Totals (offline + online, per query)

| party | bytes sent | bytes received | total |
|---|---|---|---|
| Server | 792.35 GB | 4.75 TB | 5.54 TB |
| C1 (evaluator) | 1.18 TB | 723.62 GB | 1.90 TB |
| each other client | 1.21 TB | 45.99 GB | 1.26 TB |
| **all parties (each byte counted once)** | **5.61 TB** | **5.61 TB** | |

Rounds: online 5884 flights (2942 RTT); offline 3 flights on the critical path (HE phases batched).