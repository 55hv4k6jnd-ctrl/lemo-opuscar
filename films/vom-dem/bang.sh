#!/bin/sh
# bang.sh <ten> <rong> t1 t2 ... : chup nhieu thoi diem cua tap 1 thanh 1 bang
cd "$(dirname "$0")"; n=$1; w=$2; shift 2; rm -rf thu/$n; timeout 115 node thu.cjs tap01/film thu/$n $w - "$@" && montage -label '%t' thu/$n/t*.jpg -tile ${COT:-4}x -geometry ${G:-480x270}+2+2 -background '#222' -fill white thu/$n.jpg
