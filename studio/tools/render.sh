#!/usr/bin/env bash
# Full render of one video project: voice -> events -> mix -> scenes (2 parallel jobs) -> concat -> loudnorm -> mux.
# usage: studio/tools/render.sh studio/videos/<slug>/<lang> out.mp4
set -euo pipefail
P=$(cd "$1" && pwd); OUT=$(realpath -m "$2"); cd "$P"
python3 voice.py vo
python3 vert.py events
python3 audio.py
N=$(python3 -c "import json;print(len(json.load(open('timeline.json'))['lines']))")
rm -rf scenes
python3 vert.py scene $(seq -f 's%g' 1 2 "$N") & python3 vert.py scene $(seq -f 's%g' 2 2 "$N"); wait
for i in $(seq 1 "$N"); do echo "file 'scenes/s$i.mp4'"; done > list.txt
ffmpeg -y -loglevel error -f concat -safe 0 -i list.txt -c copy video.mp4
J=$(ffmpeg -i mix.wav -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
g() { echo "$J" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
AF="loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true"
ffmpeg -y -loglevel error -i video.mp4 -i mix.wav -map 0:v -map 1:a -c:v copy -af "$AF" -ar 48000 -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT"
ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT"
