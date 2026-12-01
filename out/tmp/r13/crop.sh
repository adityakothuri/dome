#!/bin/sh
# crop.sh <svg> <xb0> <yb0> <xb1> <yb1> <W> <H> <out>   (board coords; S=8 px/mm, margin 60, top offset 40)
svg=$1; W=$6; H=$7
x=$(echo "60 + ($W - $4) * 8" | bc -l); y=$(echo "100 + ($H - $5) * 8" | bc -l)
w=$(echo "($4 - $2) * 8" | bc -l); h=$(echo "($5 - $3) * 8" | bc -l)
sed -E "1s/width=\"[0-9.]+\" height=\"[0-9.]+\" viewBox=\"[^\"]+\"/width=\"$w\" height=\"$h\" viewBox=\"$x $y $w $h\"/" "$svg" > /tmp/claude_crop_$8.svg
mkdir -p /tmp/claude_crop && qlmanage -t -s 1400 -o /tmp/claude_crop /tmp/claude_crop_$8.svg >/dev/null 2>&1 && mv /tmp/claude_crop/claude_crop_$8.svg.png out/tmp/r13/$8.png
