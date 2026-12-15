# Original cinematic sound-design kit (synthesised; no licensing or Content ID risk). python3 sfx2.py OUTDIR
import sys, os, numpy as np, soundfile as sf
from score import SR, lp, hp, bp, rng, reverb, taiko
def T(n): return np.arange(n)/SR
def st(x, pan=0.0, w=0.0):
    x = x.astype(np.float32); l, r = np.sqrt((1 - pan)/2), np.sqrt((1 + pan)/2)
    out = np.stack([x*l, x*r], 1)
    if w: d = int(0.012*SR); out[d:, 1] = out[d:, 1]*(1 - w) + out[:-d, 0]*w
    return out
def norm(x, peak=0.9): return x/max(1e-6, np.abs(x).max())*peak
def sweep_noise(L, f0, f1, q=(0.6, 1.6), shape=None):
    n = int(L*SR); x = rng.standard_normal(n); out = np.zeros(n); fs = np.geomspace(f0, f1, n); blk = 1200
    for i in range(0, n, blk):
        f = fs[i]; out[i:i + blk] = bp(x[i:i + blk + 0][:blk], max(40, f*q[0]), min(SR*0.45, f*q[1]))
    return out*(shape if shape is not None else np.sin(np.pi*np.linspace(0, 1, n))**1.5)

def whoosh(L=0.7, lo=300, hi=4500, pan_move=True):
    n = int(L*SR); u = np.linspace(0, 1, n); env = np.exp(-((u - 0.55)/0.22)**2)
    x = sweep_noise(L, lo, hi, shape=env) + sweep_noise(L, hi*0.6, lo*0.8, shape=env*0.5)
    o = np.stack([x*np.sqrt(1 - u*0.8 if pan_move else 0.5), x*np.sqrt(0.2 + u*0.8 if pan_move else 0.5)], 1)
    return norm(o, 0.8)
def sub_drop(L=1.6):
    n = int(L*SR); t = T(n); f = 30 + 60*np.exp(-t*3); x = np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*1.8)
    return norm(st(np.tanh(2*x)), 0.95)
def boom(L=3.5):
    n = int(L*SR); t = T(n); body = taiko(L, 55)[:n]; noise = lp(rng.standard_normal(n), 1800)*np.exp(-t*9)*0.5
    sub = np.sin(2*np.pi*np.cumsum(40 + 50*np.exp(-t*6))/SR)*np.exp(-t*1.4)*0.9
    x = st(body + noise + sub); x = reverb(x.astype(np.float64), 3.2, 0.35); return norm(x, 0.95).astype(np.float32)
def riser(L=2.5):
    n = int(L*SR); t = T(n); u = t/L; nz = sweep_noise(L, 200, 9000, shape=u**2.2)
    tone = np.zeros(n)
    for d in (0, 0.07, 12): tone += np.sin(2*np.pi*np.cumsum(110*2**((d + 24*u**2)/12))/SR)
    x = nz + tone*0.18*u**2; x[-int(0.02*SR):] *= np.linspace(1, 0, int(0.02*SR))
    return norm(reverb(st(x, 0, 0.3).astype(np.float64), 1.5, 0.2), 0.85).astype(np.float32)
def reverse_swell(L=1.8):
    x = boom(L)[::-1].copy(); u = np.linspace(0, 1, len(x))[:, None]; return norm(x*u**1.5, 0.8)
def type_tick():
    n = int(0.06*SR); t = T(n); x = bp(rng.standard_normal(n), 1800, 7000)*np.exp(-t*160) + np.sin(2*np.pi*1100*t)*np.exp(-t*300)*0.3
    return norm(st(x, rng.uniform(-0.3, 0.3)), 0.55)
def stamp():
    n = int(0.9*SR); t = T(n); thud = np.sin(2*np.pi*np.cumsum(90 + 120*np.exp(-t*40))/SR)*np.exp(-t*14)
    slap = bp(rng.standard_normal(n), 600, 5000)*np.exp(-t*45); x = st(np.tanh(2*(thud + slap*0.7)))
    return norm(reverb(x.astype(np.float64), 0.8, 0.15), 0.95).astype(np.float32)
def glitch(L=0.45):
    n = int(L*SR); x = np.zeros(n); i = 0
    while i < n:
        k = int(rng.uniform(0.01, 0.05)*SR); f = rng.choice([180, 400, 900, 2200, 3500])
        seg = np.sign(np.sin(2*np.pi*f*T(k)))*0.5 + rng.standard_normal(k)*0.3
        x[i:i + k] = (np.round(seg*4)/4)[:n - i]*(rng.random() > 0.25); i += k
    return norm(st(hp(x, 150), 0, 0.5), 0.6)
def paper(L=0.6):
    n = int(L*SR); x = bp(rng.standard_normal(n), 1500, 9000)*(np.abs(lp(rng.standard_normal(n), 25))*6)
    return norm(st(x*np.sin(np.pi*np.linspace(0, 1, n))), 0.5)
def pop():
    n = int(0.12*SR); t = T(n); x = np.sin(2*np.pi*np.cumsum(900*np.exp(-t*25) + 300)/SR)*np.exp(-t*40); return norm(st(x), 0.5)
def counter_tick():
    n = int(0.03*SR); t = T(n); x = bp(rng.standard_normal(n), 3000, 9000)*np.exp(-t*300); return norm(st(x), 0.35)
def shimmer(L=1.4):
    n = int(L*SR); t = T(n); x = np.zeros(n)
    for f in (1567, 2093, 2637, 3136, 4186): x += np.sin(2*np.pi*f*t + rng.random()*6)*np.exp(-((t - rng.uniform(0.1, 0.5))/0.25)**2)
    return norm(reverb(st(x*0.3, 0, 0.5).astype(np.float64), 2.0, 0.45), 0.45).astype(np.float32)
def map_zoom(L=1.2): return norm(whoosh(L, 120, 2200, False)*0.6 + sub_drop(L)[:int(L*SR)]*0.4, 0.8)

KIT = dict(whoosh=whoosh, whoosh_hi=lambda: whoosh(0.45, 800, 9000), sub_drop=sub_drop, boom=boom, riser=riser, reverse_swell=reverse_swell,
           type_tick=type_tick, stamp=stamp, glitch=glitch, paper=paper, pop=pop, counter_tick=counter_tick, shimmer=shimmer, map_zoom=map_zoom)
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for k, f in KIT.items(): sf.write(f'{out}/{k}.wav', np.asarray(f(), np.float32), SR); print(k)
