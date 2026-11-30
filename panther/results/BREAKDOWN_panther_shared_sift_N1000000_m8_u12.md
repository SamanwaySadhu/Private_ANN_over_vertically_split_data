# panther_shared_sift_N1000000_m8_u12: Panther baseline, vertically split query (rtt 0.1 ms, 10000 Mbps; server 64 cores, clients 8; n = 9 parties)

t=1000 clusters (sizes 524..1500, padded to mc=1500), u=12 retrieved, B=12 PIR buckets (1000 items/bucket, 49 plaintext polys/item, dims 32x32), k'=1000 bins. 18,000 candidate points enter the exact top-k. Cuckoo failures per query: 0.00.

## Offline, per query (modelled)

| component | time | bytes |
|---|---|---|
| GC garbling (37,827,466 ANDs), server | 19 ms | tables to client 1: 1.21 GB |
| OT correlations for GC inputs | server 4 ms, client 4 ms | 18.73 MB / client |
| silent COTs for wrap-bit OTs (2,304,000) | server 2 ms, client 2 ms | 55.21 KB / client |
| per-query table reshuffle | free (index map) | 0 |
| **offline latency (garble + OT + table transfer)** | **994 ms** | **18.79 MB / client** |

| circuit | calls | ANDs | wrapper share |
|---|---|---|---|
| approx_topk | 1 | 1,836,366 | 80% |
| exact_topk | 1 | 35,991,100 | 81% |

## Online, per query

| category | server | each client (max) |
|---|---|---|
| gc_labels | 18.35 MB | 149.48 MB |
| gc_ot | 300.90 MB | 37.61 MB |
| gc_out | 40 B | 40 B |
| he_centroid | 110.59 KB | 110.59 KB |
| he_points | 995.33 KB | 995.33 KB |
| output | 0 B | 280 B |
| pir_dec1 | 0 B | 101.15 MB |
| pir_dec2 | 0 B | 151.73 MB |
| pir_distribute | 0 B | 9.07 MB |
| pir_query | 1.69 MB | 210.94 KB |
| pir_resp | 184.26 MB | 32.52 MB |
| query_ct | 3.54 MB | 442.37 KB |
| share_norm | 32 B | 60 B |
| wrap_ot | 7.20 MB | 900.00 KB |
| **total** | **517.04 MB** | **484.24 MB** |

Compute (online): server he_distance 1 ms, pir_expand 17 ms, pir_dim1 1.4 s, pir_dim2 79 ms, ot_send 4 ms; client 1 encrypt_query 1 ms, pir_query_encrypt 0 ms, threshold_decrypt_dist 0 ms, threshold_decrypt_pir 165 ms, gc_evaluate 132 ms, ot_receive 4 ms.

22 flights = 11 round trips. Communication 415 ms (rounds 1 ms, transfer 414 ms); compute server 1.5 s, client 1 302 ms.

**Online latency: 2.2 s.**

## Accuracy

recall@10 vs float ground truth 0.8958; 72.1% of queries >= 0.9; secure == plain emulation on 8/8 sampled queries.
