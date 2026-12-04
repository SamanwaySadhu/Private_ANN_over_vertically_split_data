# sift_N1000000_m4_M32_efc400_s6_Tg12_E256_pub: complete per-party breakdown (LAN 10 Gbps / 0.1 ms; server 448 cores, each client 448 cores; m=4, C1 = GC evaluator)

HE is used ONLY in preprocessing (threshold BFV: Beaver triples and (r,s,h) read correlations). Online uses masked plaintext values, Beaver products, and garbled circuits. Online server read time and all online byte/round counts are measured from the executed protocol; HE/GC/OT preprocessing times and bytes are modelled from native micro-benchmarks (calib/).

## 1. One-time preprocessing

| party | component | time | bytes sent | bytes received |
|---|---|---|---|---|
| Server | HNSW build (hnswlib, 448 cores) | 15.1 s | | |
| Server | graph import | 1.9 s | | |
| Server | flatten + LSH + cuckoo tables | 23.9 s | | |
| Server | **total (measured)** | **48.0 s** | | |
| Client C1 | HE threshold keygen (modelled) | 28 ms | 4.72 MB | 2.62 MB |
| Client C2 | HE threshold keygen (modelled) | 28 ms | 4.72 MB | 2.62 MB |
| Client C3 | HE threshold keygen (modelled) | 28 ms | 4.72 MB | 2.62 MB |
| Client C4 | HE threshold keygen (modelled) | 28 ms | 4.72 MB | 2.62 MB |
| Server | HE keygen relay/aggregation | | 10.50 MB | 18.89 MB |

## 2. Per-query preprocessing (offline phase, modelled)

### 2a. Compute time

| component | Server | C1 (evaluator) | each other client |
|---|---|---|---|
| GC garbling | 3.4 s | 0 ms | 0 ms |
| GC tables | 0 ms | 0 ms | 0 ms |
| OT extension | 249 ms | 62 ms | 62 ms |
| Beaver triples (HE) | 18 ms | 15 ms | 19 ms |
| Read correlations (HE) | 42.4 min | 43.8 s | 44.1 s |
| Key-onehot alpha powers (HE) | 161 ms | 35 ms | 75 ms |
| **total** | **42.5 min** | **43.9 s** | **44.3 s** |

### 2b. Communication (sent / received)

| component | Server sent | Server recv | C1 sent | C1 recv | other client sent | other client recv |
|---|---|---|---|---|---|---|
| GC garbling | 0 B | 0 B | 0 B | 0 B | 0 B | 0 B |
| GC tables | 1.55 TB | 0 B | 0 B | 1.55 TB | 0 B | 0 B |
| OT extension | 0 B | 135.56 GB | 33.89 GB | 0 B | 33.89 GB | 0 B |
| Beaver triples (HE) | 1.08 GB | 2.96 GB | 539.04 MB | 674.85 MB | 943.61 MB | 269.69 MB |
| Read correlations (HE) | 70.03 GB | 8.66 TB | 2.15 TB | 43.81 GB | 2.18 TB | 17.51 GB |
| Key-onehot alpha powers (HE) | 9.69 GB | 7.28 GB | 3.15 MB | 6.06 GB | 3.64 GB | 2.42 GB |
| **total** | **1.63 TB** | **8.80 TB** | **2.19 TB** | **1.60 TB** | **2.22 TB** | **20.20 GB** |

Offline phase: 4,201,152 Beaver triples (513 HE batches of 8192), 48,468,683,736 GC AND gates, 33,304 (r,s,h) read correlations. All correlations are generated in one batch, so the offline critical path is 3 message flights for the HE phases (upload ciphertexts, server returns ciphertexts, partial-decryption shares to C1), in parallel with 1 flight for the GC tables and 2 for OT extension.

## 3. Online phase (per query)

### 3a. Compute time

| component | Server | C1 (evaluator) | each other client |
|---|---|---|---|
| Masked 1-D reads A.(e-r) (matrix products) | 18.2 s | 0 ms | 0 ms |
| OT sender (label transfer) | 567 ms | 0 ms | 0 ms |
| GC evaluation | 0 ms | 3.0 s | 0 ms |
| OT receiver | 0 ms | 142 ms | 142 ms |
| Client: masked selector e_i - r_i (all cores) | 0 ms | 7.7 s | 7.7 s |
| Client: Beaver products incl. distance sums (all cores) | 0 ms | 302 ms | 302 ms |
| Client: reply combination [y]+[h] | 0 ms | 19 ms | 19 ms |
| Key one-hot, local Lagrange evaluation (real, all cores) | 0 ms | 4 ms | 4 ms |
| **total busy compute** | **18.7 s** | **11.2 s** | **8.1 s** |

### 3b. Communication (sent / received)

| category | Server sent | Server recv | C1 sent | C1 recv | other client sent | other client recv |
|---|---|---|---|---|---|---|
| read1d_vec | 16.91 MB | 524.48 GB | 131.12 GB | 16.91 MB | 131.12 GB | 0 B |
| gc_ot | 271.13 GB | 1.06 GB | 264.77 MB | 67.78 GB | 264.77 MB | 67.78 GB |
| gc_labels | 0 B | 0 B | 0 B | 101.67 GB | 33.89 GB | 0 B |
| read1d_adj | 262.14 KB | 8.19 GB | 2.05 GB | 262.14 KB | 2.05 GB | 0 B |
| gc_out | 0 B | 0 B | 409.77 MB | 0 B | 0 B | 136.59 MB |
| beaver_dist | 0 B | 0 B | 100.70 MB | 100.70 MB | 100.70 MB | 100.70 MB |
| read1d_theta | 10.51 KB | 12.14 MB | 3.03 MB | 10.51 KB | 3.03 MB | 0 B |
| onehot | 0 B | 0 B | 399.65 KB | 399.65 KB | 399.65 KB | 399.65 KB |
| beaver_dict | 0 B | 0 B | 124.42 KB | 124.42 KB | 124.42 KB | 124.42 KB |
| share_query | 0 B | 0 B | 396 B | 396 B | 396 B | 396 B |
| lag_open | 96 B | 96 B | 24 B | 24 B | 24 B | 24 B |
| **total** | **271.14 GB** | **533.74 GB** | **133.95 GB** | **169.57 GB** | **167.43 GB** | **68.02 GB** |

Online rounds: **5884 message flights = 2942 round trips**. LAN communication time: 294 ms for round latency + 7.1 min for transfer = 7.1 min.

Online latency (compute of server + C1, plus LAN communication, no overlap): **7.6 min**. Wait: server idle 7.3 min, C1 idle 7.4 min, other clients idle 7.5 min.

## 4. Totals (offline + online, per query)

| party | bytes sent | bytes received | total |
|---|---|---|---|
| Server | 1.90 TB | 9.34 TB | 11.24 TB |
| C1 (evaluator) | 2.32 TB | 1.77 TB | 4.09 TB |
| each other client | 2.38 TB | 88.22 GB | 2.47 TB |
| **all parties (each byte counted once)** | **11.37 TB** | **11.37 TB** | |

Rounds: online 5884 flights (2942 RTT); offline 3 flights on the critical path (HE phases batched).