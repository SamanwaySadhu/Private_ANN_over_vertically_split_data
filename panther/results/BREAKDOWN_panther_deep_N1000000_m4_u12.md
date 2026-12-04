# panther_deep_N1000000_m4_u12: Panther baseline, vertically split query (rtt 0.1 ms, 10000 Mbps; server 64 cores, clients 8; n = 5 parties)

t=1000 clusters (sizes 503..1500, padded to mc=1500), u=12 retrieved, B=18 PIR buckets (186 items/bucket, 37 plaintext polys/item, dims 14x14), k'=1000 bins. 27,000 candidate points enter the exact top-k. Cuckoo failures per query: 0.00.

## Offline, per query (modelled)

| component | time | bytes |
|---|---|---|
| GC garbling (34,689,562 ANDs), server | 17 ms | tables to client 1: 1.11 GB |
| OT correlations for GC inputs | server 3 ms, client 6 ms | 27.28 MB / client |
| silent COTs for wrap-bit OTs (2,592,000) | server 3 ms, client 5 ms | 124.22 KB / client |
| per-query table reshuffle | free (index map) | 0 |
| **offline latency (garble + OT + table transfer)** | **911 ms** | **27.40 MB / client** |

| circuit | calls | ANDs | wrapper share |
|---|---|---|---|
| approx_topk | 1 | 790,062 | 55% |
| exact_topk | 1 | 33,899,500 | 69% |

## Online, per query

| category | server | each client (max) |
|---|---|---|
| gc_labels | 27.28 MB | 109.12 MB |
| gc_ot | 219.09 MB | 54.77 MB |
| gc_out | 88 B | 88 B |
| he_centroid | 55.30 KB | 55.30 KB |
| he_points | 774.14 KB | 774.14 KB |
| output | 0 B | 120 B |
| pir_dec1 | 0 B | 49.10 MB |
| pir_dec2 | 0 B | 73.65 MB |
| pir_distribute | 0 B | 8.42 MB |
| pir_query | 3.80 MB | 3.80 MB |
| pir_resp | 110.49 MB | 36.84 MB |
| query_ct | 2.65 MB | 663.55 KB |
| share_norm | 16 B | 28 B |
| wrap_ot | 8.10 MB | 2.02 MB |
| **total** | **372.25 MB** | **339.23 MB** |

Compute (online): server he_distance 1 ms, pir_expand 11 ms, pir_dim1 373 ms, pir_dim2 39 ms, ot_send 3 ms; client 1 encrypt_query 1 ms, pir_query_encrypt 5 ms, threshold_decrypt_dist 0 ms, threshold_decrypt_pir 185 ms, gc_evaluate 121 ms, ot_receive 6 ms.

22 flights = 11 round trips. Communication 299 ms (rounds 1 ms, transfer 298 ms); compute server 427 ms, client 1 318 ms.

**Online latency: 1.0 s.**

## Accuracy

recall@10 vs float ground truth 0.9019; 77.2% of queries >= 0.9; secure == plain emulation on 8/8 sampled queries.
