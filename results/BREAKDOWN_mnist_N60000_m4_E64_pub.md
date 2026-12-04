# mnist_N60000_m4_E64_pub: complete per-party breakdown (LAN 10 Gbps / 0.1 ms; server 448 cores, each client 448 cores; m=4, C1 = GC evaluator)

HE is used ONLY in preprocessing (threshold BFV: Beaver triples and (r,s,h) read correlations). Online uses masked plaintext values, Beaver products, and garbled circuits. Online server read time and all online byte/round counts are measured from the executed protocol; HE/GC/OT preprocessing times and bytes are modelled from native micro-benchmarks (calib/).

## 1. One-time preprocessing

| party | component | time | bytes sent | bytes received |
|---|---|---|---|---|
| Server | HNSW build (hnswlib, 448 cores) | 967 ms | | |
| Server | graph import | 263 ms | | |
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
| GC garbling | 36 ms | 0 ms | 0 ms |
| GC tables | 0 ms | 0 ms | 0 ms |
| OT extension | 4 ms | 1 ms | 1 ms |
| Beaver triples (HE) | 7 ms | 6 ms | 7 ms |
| Read correlations (HE) | 11.9 min | 203 ms | 222 ms |
| Key-onehot alpha powers (HE) | 156 ms | 34 ms | 73 ms |
| **total** | **11.9 min** | **244 ms** | **304 ms** |

### 2b. Communication (sent / received)

| component | Server sent | Server recv | C1 sent | C1 recv | other client sent | other client recv |
|---|---|---|---|---|---|---|
| GC garbling | 0 B | 0 B | 0 B | 0 B | 0 B | 0 B |
| GC tables | 16.29 GB | 0 B | 0 B | 16.29 GB | 0 B | 0 B |
| OT extension | 0 B | 2.24 GB | 558.78 MB | 0 B | 558.78 MB | 0 B |
| Beaver triples (HE) | 416.37 MB | 1.14 GB | 208.05 MB | 260.47 MB | 364.20 MB | 104.09 MB |
| Read correlations (HE) | 4.63 GB | 40.30 GB | 9.21 GB | 2.89 GB | 10.94 GB | 1.16 GB |
| Key-onehot alpha powers (HE) | 9.42 GB | 7.07 GB | 3.15 MB | 5.89 GB | 3.54 GB | 2.36 GB |
| **total** | **30.75 GB** | **50.76 GB** | **9.98 GB** | **25.33 GB** | **15.40 GB** | **3.62 GB** |

Offline phase: 1,620,864 Beaver triples (198 HE batches of 8192), 508,922,408 GC AND gates, 2,200 (r,s,h) read correlations. All correlations are generated in one batch, so the offline critical path is 3 message flights for the HE phases (upload ciphertexts, server returns ciphertexts, partial-decryption shares to C1), in parallel with 1 flight for the GC tables and 2 for OT extension.

## 3. Online phase (per query)

### 3a. Compute time

| component | Server | C1 (evaluator) | each other client |
|---|---|---|---|
| Masked 1-D reads A.(e-r) (matrix products) | 401 ms | 0 ms | 0 ms |
| OT sender (label transfer) | 9 ms | 0 ms | 0 ms |
| GC evaluation | 0 ms | 32 ms | 0 ms |
| OT receiver | 0 ms | 2 ms | 2 ms |
| Client: masked selector e_i - r_i (all cores) | 0 ms | 48 ms | 48 ms |
| Client: Beaver products incl. distance sums (all cores) | 0 ms | 72 ms | 72 ms |
| Client: reply combination [y]+[h] | 0 ms | 7 ms | 7 ms |
| Key one-hot, local Lagrange evaluation (real, all cores) | 0 ms | 3 ms | 3 ms |
| **total busy compute** | **410 ms** | **165 ms** | **133 ms** |

### 3b. Communication (sent / received)

| category | Server sent | Server recv | C1 sent | C1 recv | other client sent | other client recv |
|---|---|---|---|---|---|---|
| gc_ot | 4.47 GB | 17.46 MB | 4.37 MB | 1.12 GB | 4.37 MB | 1.12 GB |
| read1d_vec | 6.47 MB | 1.98 GB | 494.41 MB | 6.47 MB | 494.41 MB | 0 B |
| gc_labels | 0 B | 0 B | 0 B | 1.68 GB | 558.78 MB | 0 B |
| beaver_dist | 0 B | 0 B | 38.78 MB | 38.78 MB | 38.78 MB | 38.78 MB |
| read1d_adj | 16.38 KB | 122.88 MB | 30.72 MB | 16.38 KB | 30.72 MB | 0 B |
| gc_out | 0 B | 0 B | 6.74 MB | 0 B | 0 B | 2.25 MB |
| read1d_theta | 10.22 KB | 3.04 MB | 759.98 KB | 10.22 KB | 759.98 KB | 0 B |
| beaver_dict | 0 B | 0 B | 120.96 KB | 120.96 KB | 120.96 KB | 120.96 KB |
| onehot | 0 B | 0 B | 26.40 KB | 26.40 KB | 26.40 KB | 26.40 KB |
| share_query | 0 B | 0 B | 2.36 KB | 2.36 KB | 2.36 KB | 2.36 KB |
| lag_open | 96 B | 96 B | 24 B | 24 B | 24 B | 24 B |
| **total** | **4.48 GB** | **2.12 GB** | **575.93 MB** | **2.84 GB** | **1.13 GB** | **1.16 GB** |

Online rounds: **1660 message flights = 830 round trips**. LAN communication time: 83 ms for round latency + 3.6 s for transfer = 3.7 s.

Online latency (compute of server + C1, plus LAN communication, no overlap): **4.2 s**. Wait: server idle 3.8 s, C1 idle 4.1 s, other clients idle 4.1 s.

## 4. Totals (offline + online, per query)

| party | bytes sent | bytes received | total |
|---|---|---|---|
| Server | 35.23 GB | 52.88 GB | 88.10 GB |
| C1 (evaluator) | 10.55 GB | 28.17 GB | 38.73 GB |
| each other client | 16.53 GB | 4.77 GB | 21.31 GB |
| **all parties (each byte counted once)** | **95.37 GB** | **95.37 GB** | |

Rounds: online 1660 flights (830 RTT); offline 3 flights on the critical path (HE phases batched).