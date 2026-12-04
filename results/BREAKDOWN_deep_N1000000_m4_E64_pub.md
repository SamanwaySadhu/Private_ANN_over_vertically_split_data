# deep_N1000000_m4_E64_pub: complete per-party breakdown (LAN 10 Gbps / 0.1 ms; server 448 cores, each client 448 cores; m=4, C1 = GC evaluator)

HE is used ONLY in preprocessing (threshold BFV: Beaver triples and (r,s,h) read correlations). Online uses masked plaintext values, Beaver products, and garbled circuits. Online server read time and all online byte/round counts are measured from the executed protocol; HE/GC/OT preprocessing times and bytes are modelled from native micro-benchmarks (calib/).

## 1. One-time preprocessing

| party | component | time | bytes sent | bytes received |
|---|---|---|---|---|
| Server | HNSW build (hnswlib, 448 cores) | 9.9 s | | |
| Server | graph import | 1.5 s | | |
| Server | flatten + LSH + cuckoo tables | 17.3 s | | |
| Server | **total (measured)** | **33.9 s** | | |
| Client C1 | HE threshold keygen (modelled) | 28 ms | 4.72 MB | 2.62 MB |
| Client C2 | HE threshold keygen (modelled) | 28 ms | 4.72 MB | 2.62 MB |
| Client C3 | HE threshold keygen (modelled) | 28 ms | 4.72 MB | 2.62 MB |
| Client C4 | HE threshold keygen (modelled) | 28 ms | 4.72 MB | 2.62 MB |
| Server | HE keygen relay/aggregation | | 10.50 MB | 18.89 MB |

## 2. Per-query preprocessing (offline phase, modelled)

### 2a. Compute time

| component | Server | C1 (evaluator) | each other client |
|---|---|---|---|
| GC garbling | 37 ms | 0 ms | 0 ms |
| GC tables | 0 ms | 0 ms | 0 ms |
| OT extension | 4 ms | 1 ms | 1 ms |
| Beaver triples (HE) | 1 ms | 1 ms | 1 ms |
| Read correlations (HE) | 2.0 min | 2.9 s | 2.9 s |
| Key-onehot alpha powers (HE) | 174 ms | 38 ms | 82 ms |
| **total** | **2.0 min** | **2.9 s** | **3.0 s** |

### 2b. Communication (sent / received)

| component | Server sent | Server recv | C1 sent | C1 recv | other client sent | other client recv |
|---|---|---|---|---|---|---|
| GC garbling | 0 B | 0 B | 0 B | 0 B | 0 B | 0 B |
| GC tables | 16.84 GB | 0 B | 0 B | 16.84 GB | 0 B | 0 B |
| OT extension | 0 B | 2.24 GB | 558.78 MB | 0 B | 558.78 MB | 0 B |
| Beaver triples (HE) | 52.57 MB | 144.48 MB | 26.27 MB | 32.89 MB | 45.99 MB | 13.14 MB |
| Read correlations (HE) | 4.63 GB | 569.87 GB | 141.60 GB | 2.89 GB | 143.34 GB | 1.16 GB |
| Key-onehot alpha powers (HE) | 10.50 GB | 7.88 GB | 3.15 MB | 6.57 GB | 3.94 GB | 2.62 GB |
| **total** | **32.01 GB** | **580.13 GB** | **142.19 GB** | **26.33 GB** | **147.88 GB** | **3.79 GB** |

Offline phase: 203,472 Beaver triples (25 HE batches of 8192), 526,140,924 GC AND gates, 2,200 (r,s,h) read correlations. All correlations are generated in one batch, so the offline critical path is 3 message flights for the HE phases (upload ciphertexts, server returns ciphertexts, partial-decryption shares to C1), in parallel with 1 flight for the GC tables and 2 for OT extension.

## 3. Online phase (per query)

### 3a. Compute time

| component | Server | C1 (evaluator) | each other client |
|---|---|---|---|
| Masked 1-D reads A.(e-r) (matrix products) | 706 ms | 0 ms | 0 ms |
| OT sender (label transfer) | 9 ms | 0 ms | 0 ms |
| GC evaluation | 0 ms | 33 ms | 0 ms |
| OT receiver | 0 ms | 2 ms | 2 ms |
| Client: masked selector e_i - r_i (all cores) | 0 ms | 58 ms | 58 ms |
| Client: Beaver products incl. distance sums (all cores) | 0 ms | 82 ms | 82 ms |
| Client: reply combination [y]+[h] | 0 ms | 1 ms | 1 ms |
| Key one-hot, local Lagrange evaluation (real, all cores) | 0 ms | 3 ms | 3 ms |
| **total busy compute** | **715 ms** | **180 ms** | **147 ms** |

### 3b. Communication (sent / received)

| category | Server sent | Server recv | C1 sent | C1 recv | other client sent | other client recv |
|---|---|---|---|---|---|---|
| read1d_vec | 799.28 KB | 32.96 GB | 8.24 GB | 799.28 KB | 8.24 GB | 0 B |
| gc_ot | 4.47 GB | 17.46 MB | 4.37 MB | 1.12 GB | 4.37 MB | 1.12 GB |
| read1d_adj | 16.38 KB | 2.05 GB | 512.00 MB | 16.38 KB | 512.00 MB | 0 B |
| gc_labels | 0 B | 0 B | 0 B | 1.68 GB | 558.78 MB | 0 B |
| read1d_theta | 11.38 KB | 51.28 MB | 12.82 MB | 11.38 KB | 12.82 MB | 0 B |
| beaver_dist | 0 B | 0 B | 4.75 MB | 4.75 MB | 4.75 MB | 4.75 MB |
| gc_out | 0 B | 0 B | 6.74 MB | 0 B | 0 B | 2.25 MB |
| beaver_dict | 0 B | 0 B | 134.78 KB | 134.78 KB | 134.78 KB | 134.78 KB |
| onehot | 0 B | 0 B | 26.40 KB | 26.40 KB | 26.40 KB | 26.40 KB |
| share_query | 0 B | 0 B | 300 B | 300 B | 300 B | 300 B |
| lag_open | 96 B | 96 B | 24 B | 24 B | 24 B | 24 B |
| **total** | **4.47 GB** | **35.08 GB** | **8.78 GB** | **2.80 GB** | **9.33 GB** | **1.12 GB** |

Online rounds: **1660 message flights = 830 round trips**. LAN communication time: 83 ms for round latency + 28.1 s for transfer = 28.1 s.

Online latency (compute of server + C1, plus LAN communication, no overlap): **29.0 s**. Wait: server idle 28.3 s, C1 idle 28.9 s, other clients idle 28.9 s.

## 4. Totals (offline + online, per query)

| party | bytes sent | bytes received | total |
|---|---|---|---|
| Server | 36.48 GB | 615.21 GB | 651.69 GB |
| C1 (evaluator) | 150.97 GB | 29.13 GB | 180.10 GB |
| each other client | 157.21 GB | 4.92 GB | 162.13 GB |
| **all parties (each byte counted once)** | **659.09 GB** | **659.09 GB** | |

Rounds: online 1660 flights (830 RTT); offline 3 flights on the critical path (HE phases batched).