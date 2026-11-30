# tiptoe_gist_N1000000_m8_b4: Tiptoe baseline, vertically split query (rtt 0.1 ms, 10000 Mbps; server 64 cores, clients 8; server + 8 clients)

C=1000 clusters (sizes 217..1800, mean 1118, padded to mc=1800 rows; 1,117,908 stored vectors incl. 20% duplicated at cluster boundaries), 4-bit embeddings, plaintext ring 2^17. Ranking matrix 1800 x 960,000 (int8, 1.73 GB), id/norm matrix 5400 x 1000.

## One-time

- clients download the 1000 public centroids: 960.00 KB
- server hint H = M*A: 3.55e+12 64-bit MACs = 81.6 s on 64 cores, hint size 117.96 MB (server-side only)

## Offline, per query (query independent; the paper's 'query token' phase included)

| component | time | bytes |
|---|---|---|
| RLWE tokens: server (8 clients x 64 ct x 2048 cols) | 193 ms | |
| RLWE tokens: client (encrypt 2048 z-cts, decrypt) | 49 ms | 40.47 MB / client (transfer 259 ms) |
| client LWE mask A*s_i (query independent) | 362 ms | |
| Beaver outer-product triple (960,000 elements) | server 29 ms, client 247 ms | 279.08 MB / client |
| GC garbling (4,690,896 ANDs), server | 2 ms | tables to client 1: 150.11 MB |
| OT correlations for GC inputs | server 2 ms, client 2 ms | 8.08 MB / client |
| **offline latency** | **1.3 s** | **327.63 MB / client** |

| circuit | calls | ANDs | wrapper share |
|---|---|---|---|
| argmin_cluster | 1 | 398,936 | 81% |
| rank_topk | 1 | 4,291,960 | 0% |

## Online, per query (after the query is entered)

| category | server | each client (max) |
|---|---|---|
| beaver_open | 0 B | 82.32 KB |
| gc_labels | 7.37 MB | 63.91 MB |
| gc_ot | 129.73 MB | 16.22 MB |
| gc_out | 40 B | 40 B |
| output | 0 B | 280 B |
| query_upload | 61.50 MB | 7.69 MB |
| **total** | **198.61 MB** | **87.90 MB** |

Compute (online): server scan_rank 11 ms, scan_id 0 ms, ot_send 2 ms; client 1 gc_evaluate 16 ms, ot_receive 2 ms, local_ring_ops 0 ms.

11 flights = 6 round trips. Communication 159 ms (rounds 1 ms, transfer 159 ms); compute server 12 ms, client 1 19 ms.

**Online latency: 191 ms.**

## Accuracy

recall@10 vs float ground truth 0.2266; 0.6% of queries >= 0.9; secure == plain emulation on 8/8 sampled queries.
