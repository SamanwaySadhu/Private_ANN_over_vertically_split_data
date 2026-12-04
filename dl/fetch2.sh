#!/bin/bash
# usage: fetch_range.sh URL OUT NBYTES_PAYLOAD HEADER_N HEADER_D  (writes 8-byte int32 header + first payload bytes after the source's own 8-byte header; parallel 16 streams)
URL=$1; OUT=$2; PAY=$3; HN=$4; HD=$5
python3 - "$OUT" "$HN" "$HD" <<'PY'
import sys,struct
open(sys.argv[1],'wb').write(struct.pack('<ii',int(sys.argv[2]),int(sys.argv[3])))
PY
truncate -s $((8+PAY)) "$OUT"
CH=$((256*1024*1024))
seq 0 $CH $((PAY-1)) | xargs -P 16 -I{} bash -c '
 s={}; e=$((s+'$CH'-1)); [ $e -ge '$PAY' ] && e=$(('$PAY'-1))
 curl -s --retry 5 -r $((s+8))-$((e+8)) "'$URL'" | dd of="'$OUT'" bs=4M oflag=seek_bytes seek=$((s+8)) conv=notrunc status=none'
mv "$OUT" "${OUT%.part}"; echo done $OUT
