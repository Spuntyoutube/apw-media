import json, sys, subprocess, soundfile as sf
sys.path.insert(0, '.'); sys.path.insert(0, '../apw')
from chunks import CH, ORDER, SHORTS
from voice import say
from kokoro_onnx import Kokoro
k = Kokoro('../tts/kokoro-v1.0.onnx', '../tts/voices-v1.0.bin'); out = {}
def run(key, sents, speed=1.0):
    out[key] = []
    for i, s in enumerate(sents):
        a, sr = say(k, s, speed=speed); sf.write('/tmp/_raw.wav', a, sr); subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/_raw.wav','-af','highpass=f=75,equalizer=f=220:t=q:w=1.2:g=-2.5,equalizer=f=3200:t=q:w=1.0:g=2.5,equalizer=f=11000:t=h:w=0.7:g=1.5,deesser=i=0.35:m=0.5:f=0.5,acompressor=threshold=-21dB:ratio=3:attack=6:release=90:makeup=3dB,alimiter=limit=0.89','-ar',str(sr),f'vo/{key}_{i:02d}.wav'],check=True); out[key].append(round(len(a)/sr, 3)); print(key, i, out[key][-1], flush=True)
for u in ['SHA', 'SHB', 'SHC']: run(u, SHORTS[u[-1]], 1.08)
for u in ORDER: run(u, CH[u], 0.97)
json.dump(out, open('vo_dur.json', 'w')); print('DONE')
