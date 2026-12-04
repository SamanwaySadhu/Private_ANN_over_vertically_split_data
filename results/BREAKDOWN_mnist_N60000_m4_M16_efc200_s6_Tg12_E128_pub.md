# mnist_N60000_m4_M16_efc200_s6_Tg12_E128_pub: complete per-party breakdown (LAN 10 Gbps / 0.1 ms; server 448 cores, each client 448 cores; m=4, C1 = GC evaluator)

HE is used ONLY in preprocessing (threshold BFV: Beaver triples and (r,s,h) read correlations). Online uses masked plaintext values, Beaver products, and garbled circuits. Online server read time and all online byte/round counts are measured from the executed protocol; HE/GC/OT preprocessing times and bytes are modelled from native micro-benchmarks (calib/).

## 1. One-time preprocessing

| party | component | time | bytes sent | bytes received |
|---|---|---|---|---|
| Server | HNSW build (hnswlib, 448 cores) | 896 ms | | |
| Server | graph import | 269 ms | | |
| Server | flatten + LSH + cuckoo tables | 4.4 s | | |
| Server | **total (measured)** | **5.8 s** | | |
| Client C1 | HE threshold keygen (modelled) | 28 ms | 4.72 MB | 2.62 MB |
| Client C2 | HE threshold keygen (modelled) | 28 ms | 4.72 MB | 2.62 MB |
| Client C3 | HE threshold keygen (modelled) | 28 ms | 4.72 MB | 2.62 MB |
| Client C4 | HE threshold keygen (modelled) | 28 ms | 4.72 MB | 2.62 MB |
| Server | HE keygen relay/aggregation | | 10.50 MB | 18.89 MB |

## 2. Per-query preprocessing (offline phase, modelled)

### 2a. Compute time

| component | Server | C1 (evaluator) | each other client |
|---|---|---|---|
| GC garbling | 316 ms | 0 ms | 0 ms |
| GC tables | 0 ms | 0 ms | 0 ms |
| OT extension | 32 ms | 8 ms | 8 ms |
| Beaver triples (HE) | 28 ms | 23 ms | 30 ms |
| Read correlations (HE) | 47.3 min | 784 ms | 858 ms |
| Key-onehot alpha powers (HE) | 141 ms | 31 ms | 66 ms |
| **total** | **47.3 min** | **845 ms** | **962 ms** |

### 2b. Communication (sent / received)

| component | Server sent | Server recv | C1 sent | C1 recv | other client sent | other client recv |
|---|---|---|---|---|---|---|
| GC garbling | 0 B | 0 B | 0 B | 0 B | 0 B | 0 B |
| GC tables | 143.09 GB | 0 B | 0 B | 143.09 GB | 0 B | 0 B |
| OT extension | 0 B | 17.25 GB | 4.31 GB | 0 B | 4.31 GB | 0 B |
| Beaver triples (HE) | 1.65 GB | 4.54 GB | 825.90 MB | 1.03 GB | 1.45 GB | 413.22 MB |
| Read correlations (HE) | 17.82 GB | 155.61 GB | 35.56 GB | 11.14 GB | 42.25 GB | 4.45 GB |
| Key-onehot alpha powers (HE) | 8.48 GB | 6.37 GB | 3.15 MB | 5.30 GB | 3.18 GB | 2.12 GB |
| **total** | **171.04 GB** | **183.77 GB** | **40.71 GB** | **160.57 GB** | **51.19 GB** | **6.99 GB** |

Offline phase: 6,437,256 Beaver triples (786 HE batches of 8192), 4,471,575,836 GC AND gates, 8,472 (r,s,h) read correlations. All correlations are generated in one batch, so the offline critical path is 3 message flights for the HE phases (upload ciphertexts, server returns ciphertexts, partial-decryption shares to C1), in parallel with 1 flight for the GC tables and 2 for OT extension.

## 3. Online phase (per query)

### 3a. Compute time

| component | Server | C1 (evaluator) | each other client |
|---|---|---|---|
| Masked 1-D reads A.(e-r) (matrix products) | 1.1 s | 0 ms | 0 ms |
| OT sender (label transfer) | 72 ms | 0 ms | 0 ms |
| GC evaluation | 0 ms | 278 ms | 0 ms |
| OT receiver | 0 ms | 18 ms | 18 ms |
| Client: masked selector e_i - r_i (all cores) | 0 ms | 90 ms | 90 ms |
| Client: Beaver products incl. distance sums (all cores) | 0 ms | 135 ms | 135 ms |
| Client: reply combination [y]+[h] | 0 ms | 26 ms | 26 ms |
| Key one-hot, local Lagrange evaluation (real, all cores) | 0 ms | 3 ms | 3 ms |
| **total busy compute** | **1.2 s** | **550 ms** | **272 ms** |

### 3b. Communication (sent / received)

| category | Server sent | Server recv | C1 sent | C1 recv | other client sent | other client recv |
|---|---|---|---|---|---|---|
| gc_ot | 34.50 GB | 134.78 MB | 33.69 MB | 8.63 GB | 33.69 MB | 8.63 GB |
| gc_labels | 0 B | 0 B | 0 B | 12.94 GB | 4.31 GB | 0 B |
| read1d_vec | 25.76 MB | 7.88 GB | 1.97 GB | 25.76 MB | 1.97 GB | 0 B |
| beaver_dist | 0 B | 0 B | 154.39 MB | 154.39 MB | 154.39 MB | 154.39 MB |
| read1d_adj | 65.54 KB | 245.76 MB | 61.44 MB | 65.54 KB | 61.44 MB | 0 B |
| gc_out | 0 B | 0 B | 52.12 MB | 0 B | 0 B | 17.37 MB |
| read1d_theta | 9.22 KB | 1.48 MB | 369.65 KB | 9.22 KB | 369.65 KB | 0 B |
| beaver_dict | 0 B | 0 B | 108.86 KB | 108.86 KB | 108.86 KB | 108.86 KB |
| onehot | 0 B | 0 B | 101.66 KB | 101.66 KB | 101.66 KB | 101.66 KB |
| share_query | 0 B | 0 B | 2.36 KB | 2.36 KB | 2.36 KB | 2.36 KB |
| lag_open | 96 B | 96 B | 24 B | 24 B | 24 B | 24 B |
| **total** | **34.53 GB** | **8.26 GB** | **2.27 GB** | **21.75 GB** | **6.53 GB** | **8.80 GB** |

Online rounds: **3068 message flights = 1534 round trips**. LAN communication time: 153 ms for round latency + 27.6 s for transfer = 27.8 s.

Online latency (compute of server + C1, plus LAN communication, no overlap): **29.5 s**. Wait: server idle 28.3 s, C1 idle 28.9 s, other clients idle 29.2 s.

## 4. Totals (offline + online, per query)

| party | bytes sent | bytes received | total |
|---|---|---|---|
| Server | 205.57 GB | 192.03 GB | 397.60 GB |
| C1 (evaluator) | 42.98 GB | 182.32 GB | 225.30 GB |
| each other client | 57.72 GB | 15.78 GB | 73.50 GB |
| **all parties (each byte counted once)** | **421.70 GB** | **421.70 GB** | |

Rounds: online 3068 flights (1534 RTT); offline 3 flights on the critical path (HE phases batched).