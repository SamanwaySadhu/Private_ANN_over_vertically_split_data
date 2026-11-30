# tiptoe_gist_N1000000_m2_b4: Tiptoe baseline, vertically split query (rtt 0.1 ms, 10000 Mbps; server 64 cores, clients 8; server + 2 clients)

C=1000 clusters (sizes 217..1800, mean 1118, padded to mc=1800 rows; 1,117,908 stored vectors incl. 20% duplicated at cluster boundaries), 4-bit embeddings, plaintext ring 2^17. Ranking matrix 1800 x 960,000 (int8, 1.73 GB), id/norm matrix 5400 x 1000.

## One-time

- clients download the 1000 public centroids: 960.00 KB
- server hint H = M*A: 3.55e+12 64-bit MACs = 81.6 s on 64 cores, hint size 117.96 MB (server-side only)

## Offline, per query (query independent; the paper's 'query token' phase included)

| component | time | bytes |
|---|---|---|
| RLWE tokens: server (2 clients x 64 ct x 2048 cols) | 48 ms | |
| RLWE tokens: client (encrypt 2048 z-cts, decrypt) | 49 ms | 40.47 MB / client (transfer 65 ms) |
| client LWE mask A*s_i (query independent) | 362 ms | |
| Beaver outer-product triple (960,000 elements) | server 28 ms, client 247 ms | 279.08 MB / client |
| GC garbling (1,662,096 ANDs), server | 1 ms | tables to client 1: 53.19 MB |
| OT correlations for GC inputs | server 0 ms, client 2 ms | 8.08 MB / client |
| **offline latency** | **842 ms** | **327.63 MB / client** |

| circuit | calls | ANDs | wrapper share |
|---|---|---|---|
| argmin_cluster | 1 | 134,936 | 45% |
| rank_topk | 1 | 1,527,160 | 0% |

## Online, per query (after the query is entered)

| category | server | each client (max) |
|---|---|---|
| beaver_open | 0 B | 11.76 KB |
| gc_labels | 7.37 MB | 15.45 MB |
| gc_ot | 32.43 MB | 16.22 MB |
| gc_out | 40 B | 40 B |
| output | 0 B | 40 B |
| query_upload | 15.38 MB | 7.69 MB |
| **total** | **55.18 MB** | **39.37 MB** |

Compute (online): server scan_rank 10 ms, scan_id 0 ms, ot_send 0 ms; client 1 gc_evaluate 6 ms, ot_receive 2 ms, local_ring_ops 0 ms.

11 flights = 6 round trips. Communication 45 ms (rounds 1 ms, transfer 44 ms); compute server 11 ms, client 1 8 ms.

**Online latency: 64 ms.**

## Accuracy

recall@10 vs float ground truth 0.2266; 0.6% of queries >= 0.9; secure == plain emulation on 8/8 sampled queries.
