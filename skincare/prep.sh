#!/bin/bash
# Builds footage.mp4 (graded, 1080x1920, 30fps, silent) from the edit decision list.
set -e
cd "$(dirname "$0")"
GA="eq=contrast=1.05:saturation=1.04:gamma=1.04:brightness=0.02,colorbalance=rs=0.015:bs=-0.025:rh=0.01:bh=-0.015"
GB="eq=contrast=1.04:saturation=1.02:gamma=1.0:brightness=-0.005,colorbalance=rs=0.01:bs=-0.02:bh=-0.01"
COMMON="curves=master='0/0.02 0.25/0.235 0.5/0.51 0.75/0.77 1/0.975',scale=1080:1920:flags=lanczos,unsharp=5:5:0.45,vignette=PI/7,noise=alls=5:allf=t,fps=30,format=yuv420p"
seg(){ # name src start dur grade [speed]
  local sp=${6:-1}
  ffmpeg -v error -y -ss $3 -t $(python3 -c "print($4*$sp)") -i src/$2.mp4 -an \
    -vf "setpts=PTS/$sp,$5,$COMMON" -t $4 -c:v libx264 -crf 15 -preset medium -pix_fmt yuv420p \
    -color_primaries bt709 -color_trc bt709 -colorspace bt709 work/$1.mp4
}
seg b01 clipB 0.00 2.45 "$GB"
seg b02 clipB 2.55 1.40 "$GB"
seg b03 clipA 0.51 1.49 "$GA"
seg b04 clipA 2.10 1.60 "$GA"
seg b05 clipA 3.97 1.10 "$GA" 0.895
seg b06 clipA 4.97 1.43 "$GA" 0.71
seg b07 clipB 6.05 1.30 "$GB"
seg b08 clipB 4.35 1.30 "$GB"
seg b09 clipB 8.05 1.98 "$GB"
seg b10 clipA 6.00 2.00 "$GA"
python3 fix_labels.py
ls work/b??.mp4 | sed "s/^/file '/;s/$/'/;s#work/##" > work/list.txt
ffmpeg -v error -y -f concat -safe 0 -i work/list.txt -c:v libx264 -crf 15 -pix_fmt yuv420p -r 30 \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 \
  -bsf:v h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1 footage.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 footage.mp4
