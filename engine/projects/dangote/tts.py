import json, sys, soundfile as sf, numpy as np
sys.path.insert(0, '.')
from chunks import CH, ORDER, SHORTS
from kokoro_onnx import Kokoro
k = Kokoro('../tts/kokoro-v1.0.onnx', '../tts/voices-v1.0.bin')
V = 'bm_george'; out = {}
def run(key, sents, speed=1.0):
    out[key] = []
    for i, s in enumerate(sents):
        a, sr = k.create(s, voice=V, speed=speed, lang='en-gb')
        nz = np.where(np.abs(a) > 0.01)[0]
        a = a[max(0, nz[0]-int(0.03*sr)): nz[-1]+int(0.06*sr)] if len(nz) else a
        sf.write(f'vo/{key}_{i:02d}.wav', a, sr); out[key].append(round(len(a)/sr, 3))
        print(key, i, out[key][-1], flush=True)
for u in ['SHA', 'SHB', 'SHC']: run(u, SHORTS[u[-1]], 1.08)   # shorts slightly faster
for u in ORDER: run(u, CH[u])
json.dump(out, open('vo_dur.json', 'w')); print('DONE')
