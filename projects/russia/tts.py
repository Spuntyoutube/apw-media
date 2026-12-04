import json, sys, soundfile as sf
sys.path.insert(0, '.'); sys.path.insert(0, '../apw')
from chunks import CH, ORDER, SHORTS
from voice import say
from kokoro_onnx import Kokoro
k = Kokoro('../tts/kokoro-v1.0.onnx', '../tts/voices-v1.0.bin'); out = {}
def run(key, sents, speed=1.0):
    out[key] = []
    for i, s in enumerate(sents):
        a, sr = say(k, s, speed=speed); sf.write(f'vo/{key}_{i:02d}.wav', a, sr); out[key].append(round(len(a)/sr, 3)); print(key, i, out[key][-1], flush=True)
for u in ['SHA', 'SHB', 'SHC']: run(u, SHORTS[u[-1]], 1.08)
for u in ORDER: run(u, CH[u])
json.dump(out, open('vo_dur.json', 'w')); print('DONE')
