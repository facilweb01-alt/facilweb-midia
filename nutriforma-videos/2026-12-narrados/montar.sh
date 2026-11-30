#!/bin/bash
# Uso: bash montar.sh <pasta>  -> <pasta>/base.mp4 (vídeo + voz + trilha, -15 LUFS)
set -e
D=$1; cd "$(dirname "$0")/$D"
node ../render.mjs video.html mudo.mp4 > render.log 2>&1
DUR=$(python3 -c "import json;print(json.load(open('voz.json'))['dur']+0.6)")
FIMT=$(python3 -c "import json;d=json.load(open('voz.json'));print([m['t'] for m in d['marcas'] if m['nome']=='fim'][0])")
python3 ../trilha.py trilha.wav $DUR "" $FIMT > /dev/null
ffmpeg -v error -y -i mudo.mp4 -i voz.wav -i trilha.wav -filter_complex "[2:a]volume=0.22[m];[1:a]aresample=44100,apad[v];[v][m]amix=inputs=2:duration=longest:normalize=0,atrim=0:$DUR,loudnorm=I=-15:TP=-1.5:LRA=11[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -ar 48000 -shortest base.mp4
echo "pronto $D $(ffprobe -v error -show_entries format=duration -of csv=p=0 base.mp4)"
