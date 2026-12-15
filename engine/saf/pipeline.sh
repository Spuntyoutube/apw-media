set -e
cd "$(dirname "$0")"
python3 - <<'P'
import json, subprocess, os
tl = json.load(open('timeline.json')); miss = []
for k, s in enumerate(tl['shots']):
    p = f'clips/{k:03d}.mp4'; ok = False
    if os.path.exists(p):
        r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout.strip()
        try: ok = abs(float(r) - s['dur']) < 0.25
        except: ok = False
    if not ok: miss.append(k)
open('missing.txt', 'w').write(' '.join(map(str, miss))); print('missing', miss)
P
python3 build.py render $(cat missing.txt)
python3 build.py srt
python3 mix.py
ls clips/*.mp4 | sort | sed "s|^|file '$PWD/|; s|$|'|" > concat.txt
ffmpeg -v error -y -f concat -safe 0 -i concat.txt -c copy video_raw.mp4
ffmpeg -v error -y -i video_raw.mp4 -c:v libx264 -preset medium -b:v 4400k -pass 1 -passlogfile p2 -an -f null /dev/null
ffmpeg -v error -y -i video_raw.mp4 -i mix.wav -map 0:v -map 1:a -c:v libx264 -preset medium -b:v 4400k -pass 2 -passlogfile p2 -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart South_Africa_Leaked_Letter_APW.mp4
echo PIPELINE_DONE
