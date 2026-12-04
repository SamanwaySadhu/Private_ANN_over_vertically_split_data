# mnist_N60000_m4_E128_pub: complete per-party breakdown (LAN 10 Gbps / 0.1 ms; server 448 cores, each client 448 cores; m=4, C1 = GC evaluator)

HE is used ONLY in preprocessing (threshold BFV: Beaver triples and (r,s,h) read correlations). Online uses masked plaintext values, Beaver products, and garbled circuits. Online server read time and all online byte/round counts are measured from the executed protocol; HE/GC/OT preprocessing times and bytes are modelled from native micro-benchmarks (calib/).

## 1. One-time preprocessing

| party | component | time | bytes sent | bytes received |
|---|---|---|---|---|
| Server | HNSW build (hnswlib, 448 cores) | 1.1 s | | |
| Server | graph import | 274 ms | | |
| Server | flatten + LSH + cuckoo tables | 4.5 s | | |
| Server | **total (measured)** | **6.1 s** | | |
| Client C1 | HE threshold keygen (modelled) | 28 ms | 4.72 MB | 2.62 MB |
| Client C2 | HE threshold keygen (modelled) | 28 ms | 4.72 MB | 2.62 MB |
| Client C3 | HE threshold keygen (modelled) | 28 ms | 4.72 MB | 2.62 MB |
| Client C4 | HE threshold keygen (modelled) | 28 ms | 4.72 MB | 2.62 MB |
| Server | HE keygen relay/aggregation | | 10.50 MB | 18.89 MB |

## 2. Per-query preprocessing (offline phase, modelled)

### 2a. Compute time

| component | Server | C1 (evaluator) | each other client |
|---|---|---|---|
| GC garbling | 144 ms | 0 ms | 0 ms |
| GC tables | 0 ms | 0 ms | 0 ms |
| OT extension | 16 ms | 4 ms | 4 ms |
| Beaver triples (HE) | 14 ms | 11 ms | 15 ms |
| Read correlations (HE) | 23.7 min | 405 ms | 443 ms |
| Key-onehot alpha powers (HE) | 154 ms | 33 ms | 72 ms |
| **total** | **23.7 min** | **453 ms** | **534 ms** |

### 2b. Communication (sent / received)

| component | Server sent | Server recv | C1 sent | C1 recv | other client sent | other client recv |
|---|---|---|---|---|---|---|
| GC garbling | 0 B | 0 B | 0 B | 0 B | 0 B | 0 B |
| GC tables | 65.48 GB | 0 B | 0 B | 65.48 GB | 0 B | 0 B |
| OT extension | 0 B | 8.89 GB | 2.22 GB | 0 B | 2.22 GB | 0 B |
| Beaver triples (HE) | 828.54 MB | 2.28 GB | 414.00 MB | 518.31 MB | 724.72 MB | 207.13 MB |
| Read correlations (HE) | 9.20 GB | 80.32 GB | 18.35 GB | 5.76 GB | 21.81 GB | 2.30 GB |
| Key-onehot alpha powers (HE) | 9.29 GB | 6.97 GB | 3.15 MB | 5.81 GB | 3.49 GB | 2.32 GB |
| **total** | **84.80 GB** | **98.46 GB** | **20.99 GB** | **77.56 GB** | **28.24 GB** | **4.83 GB** |

Offline phase: 3,226,424 Beaver triples (394 HE batches of 8192), 2,046,252,328 GC AND gates, 4,376 (r,s,h) read correlations. All correlations are generated in one batch, so the offline critical path is 3 message flights for the HE phases (upload ciphertexts, server returns ciphertexts, partial-decryption shares to C1), in parallel with 1 flight for the GC tables and 2 for OT extension.

## 3. Online phase (per query)

### 3a. Compute time

| component | Server | C1 (evaluator) | each other client |
|---|---|---|---|
| Masked 1-D reads A.(e-r) (matrix products) | 780 ms | 0 ms | 0 ms |
| OT sender (label transfer) | 37 ms | 0 ms | 0 ms |
| GC evaluation | 0 ms | 127 ms | 0 ms |
| OT receiver | 0 ms | 9 ms | 9 ms |
| Client: masked selector e_i - r_i (all cores) | 0 ms | 86 ms | 86 ms |
| Client: Beaver products incl. distance sums (all cores) | 0 ms | 130 ms | 130 ms |
| Client: reply combination [y]+[h] | 0 ms | 14 ms | 14 ms |
| Key one-hot, local Lagrange evaluation (real, all cores) | 0 ms | 3 ms | 3 ms |
| **total busy compute** | **817 ms** | **369 ms** | **242 ms** |

### 3b. Communication (sent / received)

| category | Server sent | Server recv | C1 sent | C1 recv | other client sent | other client recv |
|---|---|---|---|---|---|---|
| gc_ot | 17.78 GB | 69.45 MB | 17.36 MB | 4.44 GB | 17.36 MB | 4.44 GB |
| gc_labels | 0 B | 0 B | 0 B | 6.67 GB | 2.22 GB | 0 B |
| read1d_vec | 12.90 MB | 3.94 GB | 985.94 MB | 12.90 MB | 985.94 MB | 0 B |
| beaver_dist | 0 B | 0 B | 77.31 MB | 77.31 MB | 77.31 MB | 77.31 MB |
| read1d_adj | 32.77 KB | 245.76 MB | 61.44 MB | 32.77 KB | 61.44 MB | 0 B |
| gc_out | 0 B | 0 B | 26.86 MB | 0 B | 0 B | 8.95 MB |
| read1d_theta | 10.08 KB | 3.05 MB | 763.15 KB | 10.08 KB | 763.15 KB | 0 B |
| beaver_dict | 0 B | 0 B | 119.23 KB | 119.23 KB | 119.23 KB | 119.23 KB |
| onehot | 0 B | 0 B | 52.51 KB | 52.51 KB | 52.51 KB | 52.51 KB |
| share_query | 0 B | 0 B | 2.36 KB | 2.36 KB | 2.36 KB | 2.36 KB |
| lag_open | 96 B | 96 B | 24 B | 24 B | 24 B | 24 B |
| **total** | **17.79 GB** | **4.26 GB** | **1.17 GB** | **11.20 GB** | **3.37 GB** | **4.53 GB** |

Online rounds: **3068 message flights = 1534 round trips**. LAN communication time: 153 ms for round latency + 14.2 s for transfer = 14.4 s.

Online latency (compute of server + C1, plus LAN communication, no overlap): **15.6 s**. Wait: server idle 14.8 s, C1 idle 15.2 s, other clients idle 15.3 s.

## 4. Totals (offline + online, per query)

| party | bytes sent | bytes received | total |
|---|---|---|---|
| Server | 102.59 GB | 102.72 GB | 205.31 GB |
| C1 (evaluator) | 22.16 GB | 88.77 GB | 110.93 GB |
| each other client | 31.60 GB | 9.36 GB | 40.96 GB |
| **all parties (each byte counted once)** | **219.57 GB** | **219.57 GB** | |

Rounds: online 3068 flights (1534 RTT); offline 3 flights on the critical path (HE phases batched).