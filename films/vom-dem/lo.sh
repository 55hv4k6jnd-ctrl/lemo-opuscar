#!/bin/bash
# lo.sh W t... : chia lam 3 tien trinh, ghep thu/a.jpg
cd "$(dirname "$0")"; W=$1; shift; T=("$@"); n=${#T[@]}; rm -rf thu/lo; mkdir -p thu/lo
for k in 0 1 2; do L=(); for ((i=k*n/3;i<(k+1)*n/3;i++)); do L+=("${T[i]}"); done; (node thu.cjs tap01/film thu/lo/$k $W - "${L[@]}" 2>&1 | grep -iv "404\|failed to load" | cut -c1-300 | head -8)& done; wait
montage -label '%t' $(ls thu/lo/*/*.jpg) -tile ${COT:-5}x -geometry +2+2 -background '#222' -fill white thu/a.jpg
