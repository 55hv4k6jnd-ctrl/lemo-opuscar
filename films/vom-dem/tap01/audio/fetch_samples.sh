#!/bin/sh
# Fetches the CC0 recordings listed in sources_bsb.txt from bigsoundbank.com into samples/ (48 kHz FLAC). Safe to re-run.
cd "$(dirname "$0")"; mkdir -p samples
while read -r s; do [ -z "$s" ] && continue
  id=${s##*-s}; o=samples/$id.flac; [ -s "$o" ] && continue
  page=$(curl -s -m 25 "https://bigsoundbank.com/$s.html")
  echo "$page" | grep -q "CC0" || { echo "NO CC0 on page: $s"; continue; }
  t=$(mktemp); curl -s -f -m 60 -o "$t" "https://bigsoundbank.com/UPLOAD/ogg/$id.ogg" || curl -s -f -m 60 -o "$t" "https://bigsoundbank.com/UPLOAD/bwf-en/$id.wav" || { echo "FAIL $s"; continue; }
  ffmpeg -v error -y -t 90 -i "$t" -ar 48000 -c:a flac "$o" </dev/null || echo "DECODE FAIL $s"; rm -f "$t"
done < sources_bsb.txt
