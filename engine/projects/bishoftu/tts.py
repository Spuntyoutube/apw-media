import json, sys, soundfile as sf, numpy as np
sys.path.insert(0, '.')
from chunks import CH, ORDER
from kokoro_onnx import Kokoro
k = Kokoro('../tts/kokoro-v1.0.onnx', '../tts/voices-v1.0.bin')
V = sys.argv[1] if len(sys.argv) > 1 else 'bm_george'
out = {}
for u in ORDER:
    out[u] = []
    for i, s in enumerate(CH[u]):
        a, sr = k.create(s, voice=V, speed=1.0, lang='en-gb')
        nz = np.where(np.abs(a) > 0.01)[0]
        a = a[max(0, nz[0]-int(0.03*sr)): nz[-1]+int(0.06*sr)] if len(nz) else a
        sf.write(f'vo/{u}_{i:02d}.wav', a, sr); out[u].append(round(len(a)/sr, 3))
        print(u, i, out[u][-1], flush=True)
json.dump(out, open('vo_dur.json', 'w'))
print('DONE')
