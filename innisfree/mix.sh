#!/bin/bash
# Mix VO + music + SFX -> audio/mix.wav (two-pass loudnorm to -14 LUFS, TP -1.5)
set -e
D=$(python3 -c "import json;print(json.load(open('timeline.json'))['total'])")
ffmpeg -v error -y -i audio/vo.wav -i audio/music.wav -i audio/sfx.wav -filter_complex \
"[0:a]aresample=44100,loudnorm=I=-16:TP=-3:LRA=7,aresample=44100,apad,atrim=0:$D,asplit[v1][v2];\
 [1:a]aresample=44100,volume=0.22,apad,atrim=0:$D[m];\
 [m][v2]sidechaincompress=threshold=0.03:ratio=5:attack=25:release=350[md];\
 [2:a]aresample=44100,volume=0.55,apad,atrim=0:$D[s];\
 [v1][md][s]amix=inputs=3:normalize=0:duration=longest,atrim=0:$D[a]" -map "[a]" -ar 44100 -ac 2 work/premix.wav
J=$(ffmpeg -i work/premix.wav -af loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
g(){ echo "$J" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
ffmpeg -v error -y -i work/premix.wav -af "loudnorm=I=-14:TP=-1.5:LRA=9:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true,aresample=44100,alimiter=limit=0.84:level=false" -ar 44100 audio/mix.wav
ffmpeg -i audio/mix.wav -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2
