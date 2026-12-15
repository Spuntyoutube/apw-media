# Audio mix: narration + ducked music beds + subtle SFX -> mix.wav (48k stereo), then loudnorm to -14 LUFS.
import json, glob, subprocess, numpy as np, soundfile as sf, os
from scipy.signal import resample_poly
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SR = 48000; tl = json.load(open('timeline.json')); N = int((tl['total'] + 0.5)*SR)
def db(x): return 10**(x/20)
def load(p):
    if p.endswith('.mp3'):
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout
        return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
    x, sr = sf.read(p, dtype='float32')
    if x.ndim == 1: x = np.stack([x, x], 1)
    if sr != SR: x = resample_poly(x, SR, sr, axis=0).astype(np.float32)
    return x

# narration
vo = np.zeros((N, 2), np.float32)
for u, i, t, d in tl['vo']:
    x = load(f'vo/{u}_{i:02d}.wav'); a = int(t*SR); vo[a:a + len(x)] += x[:N - a]
vo *= db(-1)/max(1e-6, np.abs(vo).max())
# ducking envelope from narration
e = np.abs(vo).mean(1); k = int(0.03*SR); e = np.convolve(e, np.ones(k)/k, 'same'); pres = (e > 0.01).astype(np.float32)
hop = 480; p = pres[::hop]; att = np.zeros_like(p); a_up, a_dn = 1 - np.exp(-hop/(0.12*SR)), 1 - np.exp(-hop/(0.6*SR))
for j in range(1, len(p)): att[j] = att[j - 1] + (p[j] - att[j - 1])*(a_up if p[j] > att[j - 1] else a_dn)
att = np.repeat(att, hop)[:N]; att = np.pad(att, (0, N - len(att)))[:, None]

# music beds by section
U = {u: (a, b) for u, a, b in tl['units']}
BEDS = [('tense', ['S00', 'TITLE'], 0), ('dark', ['CH1', 'S01'], 0), ('tense', ['CH2', 'S02'], 40), ('dark', ['CH3', 'S03'], 60), ('tense', ['CH4', 'S04'], 90), ('dark', ['CH5', 'S05'], 90), ('tense', ['CH6', 'S06'], 20), ('dark', ['CH7', 'S07'], 30), ('uplift', ['CH8', 'S08', 'END'], 10)]
tracks = {n: load(f'music/{n}.mp3') for n in ['tense', 'uplift', 'dark']}
def bed(name, L, off):
    tr = tracks[name]; out = tr[int(off*SR):].copy(); xf = int(2.0*SR)
    while len(out) < L:
        nxt = tr[int(8*SR):]; r = np.linspace(0, 1, xf)[:, None]
        out[-xf:] = out[-xf:]*(1 - r) + nxt[:xf]*r; out = np.concatenate([out, nxt[xf:]])
    return out[:L].copy()
music = np.zeros((N, 2), np.float32); XF = int(1.5*SR)
for name, units, off in BEDS:
    a = int(U[units[0]][0]*SR); b = int(U[units[-1]][1]*SR)
    a0 = max(0, a - XF); L = min(N, b + XF) - a0; m = bed(name, L, off)
    m[:XF] *= np.linspace(0, 1, XF)[:, None] if a0 > 0 else 1; m[-XF:] *= np.linspace(1, 0, XF)[:, None]
    m /= max(1e-6, np.sqrt((m**2).mean())*4)   # rough RMS normalise (~ -12 dBFS RMS)
    music[a0:a0 + L] += m
music *= (db(-12)*(1 - att) + db(-28)*att)
# fade the music out over the last 4 s
f = int(4*SR); music[-f:] *= np.linspace(1, 0, f)[:, None]

# sfx
G = {'whoosh': -17, 'impact': -12, 'impact_soft': -15, 'stamp': -12, 'click': -20, 'blip': -20, 'riser': -15, 'pop': -20, 'tick': -22}
fx = np.zeros((N, 2), np.float32); cache = {}
for js in sorted(glob.glob('clips/*.json')):
    for t, n in json.load(open(js))['sfx']:
        x = cache.setdefault(n, load(f'sfx/{n}.wav')); t0 = t - (0.35 if n == 'whoosh' else (1.95 if n == 'riser' else 0))
        a = max(0, int(t0*SR)); seg = x[:N - a]*db(G.get(n, -18)); fx[a:a + len(seg)] += seg
fx *= (1 - 0.5*att)
mix = vo + music + fx
sf.write('mix_raw.wav', mix, SR, subtype='FLOAT')
# two-pass loudnorm
r = subprocess.run(['ffmpeg', '-hide_banner', '-i', 'mix_raw.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
j = json.loads(r[r.rfind('{'):r.rfind('}') + 1])
af = f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true"
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'mix_raw.wav', '-af', af, '-ar', '48000', '-c:a', 'pcm_s16le', 'mix.wav'], check=True)
print('mix done', j['input_i'])
