# panther_shared_synth_N20000_m4_u8: Panther baseline, vertically split query (rtt 0.1 ms, 10000 Mbps; server 64 cores, clients 8; n = 5 parties)

t=141 clusters (sizes 69..213, padded to mc=213), u=8 retrieved, B=8 PIR buckets (141 items/bucket, 2 plaintext polys/item, dims 12x12), k'=141 bins. 1,704 candidate points enter the exact top-k. Cuckoo failures per query: 0.00.

## Offline, per query (modelled)

| component | time | bytes |
|---|---|---|
| GC garbling (2,243,473 ANDs), server | 1 ms | tables to client 1: 71.79 MB |
| OT correlations for GC inputs | server 0 ms, client 0 ms | 1.86 MB / client |
| silent COTs for wrap-bit OTs (54,528) | server 0 ms, client 0 ms | 2.61 KB / client |
| per-query table reshuffle | free (index map) | 0 |
| **offline latency (garble + OT + table transfer)** | **59 ms** | **1.86 MB / client** |

| circuit | calls | ANDs | wrapper share |
|---|---|---|---|
| approx_topk | 1 | 192,750 | 81% |
| exact_topk | 1 | 2,050,723 | 72% |

## Online, per query

| category | server | each client (max) |
|---|---|---|
| gc_labels | 1.76 MB | 7.33 MB |
| gc_ot | 14.90 MB | 3.73 MB |
| gc_out | 40 B | 40 B |
| he_centroid | 55.30 KB | 55.30 KB |
| he_points | 55.30 KB | 55.30 KB |
| output | 0 B | 120 B |
| pir_dec1 | 0 B | 1.18 MB |
| pir_dec2 | 0 B | 1.77 MB |
| pir_distribute | 0 B | 204.48 KB |
| pir_query | 843.78 KB | 210.94 KB |
| pir_resp | 2.65 MB | 884.99 KB |
| query_ct | 884.74 KB | 221.18 KB |
| share_norm | 16 B | 28 B |
| wrap_ot | 170.40 KB | 42.60 KB |
| **total** | **21.33 MB** | **15.68 MB** |

Compute (online): server he_distance 0 ms, pir_expand 4 ms, pir_dim1 7 ms, pir_dim2 1 ms, ot_send 0 ms; client 1 encrypt_query 0 ms, pir_query_encrypt 0 ms, threshold_decrypt_dist 0 ms, threshold_decrypt_pir 4 ms, gc_evaluate 8 ms, ot_receive 0 ms.

22 flights = 11 round trips. Communication 18 ms (rounds 1 ms, transfer 17 ms); compute server 12 ms, client 1 13 ms.

**Online latency: 44 ms.**

## Accuracy

recall@10 vs float ground truth 0.9860; 97.0% of queries >= 0.9; secure == plain emulation on 4/4 sampled queries.
