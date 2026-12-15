# Original generative documentary score: composed to the film's own timeline (no loops, no Content ID risk).
# score(sections, total, out) where sections = [(t0, t1, mood, intensity 0..1, hits=[times])]
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, oaconvolve
SR = 48000
rng = np.random.default_rng(7)

def midi(n): return 440.0*2**((n - 69)/12)
def env(L, a=0.01, d=0.2, s=0.7, r=0.3):
    n = int(L*SR); A, D, R = int(a*SR), int(d*SR), int(r*SR); e = np.full(n, s, np.float32)
    A = min(A, n); e[:A] = np.linspace(0, 1, A, endpoint=False)
    D2 = min(D, n - A); e[A:A + D2] = np.linspace(1, s, D2, endpoint=False)
    R = min(R, n); e[n - R:] *= np.linspace(1, 0, R); return e
def lp(x, f, o=2): return sosfilt(butter(o, min(f, SR*0.45)/(SR/2), 'low', output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f/(SR/2), 'high', output='sos'), x)
def bp(x, a, b): return sosfilt(butter(2, [a/(SR/2), b/(SR/2)], 'band', output='sos'), x)
def saw(f, n, ph=0.0): t = np.arange(n)/SR; return (2*((t*f + ph) % 1) - 1).astype(np.float32)

# ---------- instruments ----------
def pad(notes, L, bright=900, a=1.5, r=2.0):
    n = int(L*SR); out = np.zeros(n, np.float32)
    for m in notes:
        for d in (-0.11, -0.04, 0.0, 0.05, 0.12):
            out += saw(midi(m)*2**(d/12), n, rng.random())*0.12
    lfo = 1 + 0.25*np.sin(2*np.pi*0.13*np.arange(n)/SR)
    out = lp(out, bright, 2)*0.6 + lp(out, bright*lfo.mean(), 1)*0.0
    return out*env(L, a, 0.5, 0.85, r)
def sub(m, L): n = int(L*SR); t = np.arange(n)/SR; x = np.sin(2*np.pi*midi(m)*t); return np.tanh(1.6*x).astype(np.float32)*env(L, 0.02, 0.2, 0.8, 0.25)*0.5
def pluck(m, L=0.6, bright=2500):
    f = midi(m); n = int(L*SR); p = max(2, int(SR/f)); buf = rng.uniform(-1, 1, p).astype(np.float32); out = np.empty(n, np.float32)
    for i in range(n): out[i] = buf[i % p]; buf[i % p] = 0.5*(buf[i % p] + buf[(i + 1) % p])*0.996
    return lp(out, bright)*0.6
def piano(m, L=2.5):
    f = midi(m); n = int(L*SR); t = np.arange(n)/SR; x = np.zeros(n, np.float32)
    for k, a in enumerate((1, .45, .25, .12, .07, .04), 1):
        fk = f*k*np.sqrt(1 + 0.0004*k*k); x += a*np.sin(2*np.pi*fk*t)*np.exp(-t*(1.2 + 0.9*k))
    x += lp(rng.uniform(-1, 1, n), 3000)*np.exp(-t*60)*0.15
    return (x*0.35).astype(np.float32)
def taiko(L=1.2, f0=95):
    n = int(L*SR); t = np.arange(n)/SR; f = f0*(1 + 1.2*np.exp(-t*25)); ph = 2*np.pi*np.cumsum(f)/SR
    x = np.sin(ph)*np.exp(-t*4.5) + lp(rng.uniform(-1, 1, n), 900)*np.exp(-t*30)*0.6
    return np.tanh(1.5*x).astype(np.float32)*0.8
def hat(L=0.08): n = int(L*SR); t = np.arange(n)/SR; return (hp(rng.uniform(-1, 1, n), 7000)*np.exp(-t*70)*0.25).astype(np.float32)
def tick(L=0.05): n = int(L*SR); t = np.arange(n)/SR; return (bp(rng.uniform(-1, 1, n), 2500, 6000)*np.exp(-t*120)*0.35).astype(np.float32)
def braam(m=33, L=3.5):
    n = int(L*SR); x = np.zeros(n, np.float32)
    for d in (-0.15, 0, 0.1, 12, 12.08): x += saw(midi(m + d), n, rng.random())*0.25
    sweep = np.interp(np.arange(n), [0, n*0.08, n], [300, 1600, 250]); y = np.zeros(n, np.float32)
    for i in range(0, n, 2400): y[i:i + 2400] = lp(x[i:i + 2400], sweep[i])
    return np.tanh(2.2*y)*env(L, 0.03, 0.6, 0.6, 1.6)*0.55

def reverb(x, secs=2.8, wet=0.28):
    n = int(secs*SR); t = np.arange(n)/SR
    irL = rng.standard_normal(n)*np.exp(-t*6.9/secs); irR = rng.standard_normal(n)*np.exp(-t*6.9/secs)
    irL = lp(irL, 5000); irR = lp(irR, 5000); irL /= np.sqrt((irL**2).sum()); irR /= np.sqrt((irR**2).sum())
    L = oaconvolve(x[:, 0], irL)[:len(x)]; R = oaconvolve(x[:, 1], irR)[:len(x)]
    return x*(1 - wet) + np.stack([L, R], 1)*wet*2.0

# ---------- harmony ----------
MOODS = {  # root midi, chord degrees (semitone offsets for minor/major progressions), bpm
 'tension':  dict(root=45, prog=[[0, 3, 7], [-4, 0, 3], [-2, 2, 5], [-5, -2, 2]], bpm=84, pulse=16, perc='tick', bright=800),
 'investigate': dict(root=50, prog=[[0, 3, 7, 10], [-4, 0, 3, 7], [-7, -3, 0, 5], [-2, 2, 5, 9]], bpm=78, pulse=8, perc='hat', bright=1100, motif=True),
 'dark':     dict(root=38, prog=[[0, 3, 7], [1, 4, 8], [0, 3, 7], [-2, 1, 5]], bpm=64, pulse=0, perc=None, bright=600, braam=True),
 'drive':    dict(root=47, prog=[[0, 3, 7], [-4, 0, 3], [-9, -5, -2], [-2, 2, 5]], bpm=100, pulse=16, perc='taiko', bright=1300),
 'hope':     dict(root=48, prog=[[0, 4, 7, 11], [-3, 0, 4, 7], [-7, -3, 0, 4], [-5, -1, 2, 7]], bpm=88, pulse=8, perc='hat', bright=1600, motif=True),
}
def put(buf, x, t, g=1.0, pan=0.0):
    a = int(t*SR)
    if a >= len(buf): return
    seg = x[:len(buf) - a]*g; l, r = np.sqrt((1 - pan)/2), np.sqrt((1 + pan)/2)
    buf[a:a + len(seg), 0] += seg*l; buf[a:a + len(seg), 1] += seg*r

def section(t0, t1, mood, inten, hits, buf):
    M = MOODS[mood]; beat = 60/M['bpm']; bar = beat*4; L = t1 - t0; nb = max(1, int(np.ceil(L/bar)))
    for b in range(nb):
        tb = t0 + b*bar; ch = M['prog'][(b//2) % len(M['prog'])]
        if b % 2 == 0:
            dur = min(bar*2, t1 - tb) + 1.5
            put(buf, pad([M['root'] + 12 + c for c in ch], dur, M['bright']*(0.7 + 0.6*inten)), tb, 0.33, -0.2)
            put(buf, pad([M['root'] + 24 + ch[-1]], dur, M['bright']*1.4, a=2.5), tb, 0.12, 0.3)
            put(buf, sub(M['root'] + ch[0] - 12, dur), tb, 0.55*(0.5 + 0.5*inten))
        if M['pulse'] and inten > 0.25:
            step = bar/M['pulse']
            for s in range(M['pulse']):
                ts = tb + s*step
                if ts >= t1: break
                nn = M['root'] + 12 + ch[s % len(ch)] + (12 if s % 4 == 2 else 0)
                put(buf, pluck(nn, 0.5, 1400 + 1800*inten), ts, 0.16*inten, 0.35*np.sin(s))
        if M.get('motif') and b % 4 in (1, 3) and inten > 0.35:
            for j, off in enumerate([7, 3, 2, 0] if b % 4 == 1 else [3, 5, 7, 10]):
                put(buf, piano(M['root'] + 24 + ch[0] + off, 2.2), tb + j*beat, 0.22, -0.3 + 0.2*j)
        perc = M.get('perc')
        if perc and inten > 0.45:
            for s in range(8):
                ts = tb + s*beat/2
                if ts >= t1: break
                if perc == 'hat': put(buf, hat(), ts, 0.5*inten, 0.4)
                elif perc == 'tick': put(buf, tick(), ts, 0.45*inten, -0.4 if s % 2 else 0.4)
                elif perc == 'taiko' and s in (0, 3, 6): put(buf, taiko(), ts, 0.5*inten)
    if M.get('braam'):
        for k in range(int(L//16) + 1): put(buf, braam(M['root'] - 5), t0 + k*16 + 0.5, 0.33)
    for h in hits: put(buf, taiko(1.8, 70), h, 0.75); put(buf, braam(M['root'] - 5, 3.0), h, 0.28)

def score(sections, total, out, drops=()):
    buf = np.zeros((int((total + 4)*SR), 2), np.float32)
    for t0, t1, mood, inten, hits in sections: section(t0, t1, mood, inten, hits, buf)
    buf = reverb(buf.astype(np.float64)).astype(np.float32)
    for d0, d1 in drops:  # music drop-outs before key lines
        a, b = int(d0*SR), int(d1*SR); f = int(0.25*SR)
        g = np.ones(len(buf), np.float32); g[a:b] = 0.12; g[a - f:a] = np.linspace(1, 0.12, f); g[b:b + f] = np.linspace(0.12, 1, f); buf *= g[:, None]
    buf = buf[:int(total*SR)]; f = int(3*SR); buf[-f:] *= np.linspace(1, 0, f)[:, None]
    buf /= max(1e-6, np.abs(buf).max())/0.9; sf.write(out, buf, SR); return out

if __name__ == '__main__':
    secs = [(0, 20, 'investigate', 0.6, [0.1]), (20, 40, 'tension', 0.8, [20]), (40, 60, 'dark', 0.5, []), (60, 75, 'drive', 0.9, [60]), (75, 95, 'hope', 0.6, [])]
    score(secs, 95, '/tmp/claude-0/-home-claude/1b069709-9c80-5bf9-887d-31fe5e151c58/scratchpad/vtest/score_demo.wav', drops=[(37.5, 40)])
    print('ok')
