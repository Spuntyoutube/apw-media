# Demo reel for the upgraded APW editing style.
import sys, os, json, subprocess, numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, '../apw')
from apw import Map, render, GOLD, CYAN, RED
import pro, score
from scipy.signal import resample_poly
vo = json.load(open('vo.json')); SR = 48000

S = []   # (name, dur, draw, vo_index, vo_at)
L = pro.letter('Proposal: "The Doral Accords"  (as reported)', [
    'Right of first offer for the United States on exports of:', '   chrome, manganese, vanadium, platinum group metals',
    'Up to 3 million tonnes of US LNG a year, for 20 years', 'Improved access for US poultry and pork',
    'In return: an invitation to the G20 summit at Doral', 'In return: a 6-month delay to removal from AGOA'],
    dur=11.6, hl_lines=(1, 2), stamp_t=10.3, glitch_t=10.3)
S.append(('letter', 11.6, L, 0, 0.3))
S.append(('words1', 4.0, pro.words(['Four metals.', 'One letter.', 'No permission.'], dur=4.0, hl=('permission',), step=0.16), 1, 0.25))
m1 = Map([(0, 24, -12, 3.3, 0, 0), (2.2, 25.5, -29.5, 4.9, 30, 0), (6.6, 25.5, -29.0, 5.1, 36, -3)], 6.6, kicker='South Africa', title='The mineral superpower', dim=0.5)
m1.add(pro.Lift('South Africa', 2.0))
S.append(('lift', 6.6, pro.whip(m1.draw, 6.6, tin=0.3, tout=0), 2, 0.6))
m2 = Map([(0, 62, 2, 2.85, 16, 0), (6.2, 66, 4, 3.0, 22, 0)], 6.2, kicker='Chrome ore exports, Aug 2026', title='Who actually buys it', dim=0)
m2.add(pro.Flow((-25.7, 28.2), (38.9, -77.0), 0.6, 0.06, CYAN, 'USA', lift=-0.22, seed=3), pro.Flow((-25.7, 28.2), (31.2, 121.5), 2.5, 0.71, GOLD, 'China 71%', dur=1.2))
S.append(('flow', 6.2, m2.draw, 3, 0.4))
S.append(('odo', 5.2, pro.odometer('Gas offered to America', '$31 BILLION', 'up to 3 million tonnes a year, for 20 years', dur=5.2), 4, 0.35))
S.append(('photo', 6.2, pro.whip(pro.parallax('../saf/wm/PLT.jpg', 6.2, 'Platinum mining · North West', "~70% of the world's platinum is mined here",
                                              'Photo: Ryanj93 · CC BY-SA 4.0 · Wikimedia Commons', leak_t=3.6), 6.2, tin=0.3, tout=0), 5, 0.4))
S.append(('words2', 4.2, pro.words(['Who really holds', 'the cards?'], dur=4.2, hl=('cards?', 'cards'), size=128, step=0.14), 6, 0.3))

starts = np.cumsum([0] + [s[1] for s in S[:-1]]); total = float(sum(s[1] for s in S))
if 'audio' not in sys.argv:
    for m in (m1, m2): print('tiles', m.prefetch())
    for (name, dur, draw, _, _), t0 in zip(S, starts):
        if not os.path.exists(f'seg_{name}.mp4'): render(draw, dur, f'seg_{name}.mp4'); print('rendered', name, flush=True)
    open('list.txt', 'w').write(''.join(f"file 'seg_{s[0]}.mp4'\n" for s in S))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', 'list.txt', '-c', 'copy', 'video.mp4'], check=True)

# ---------- audio ----------
st = dict(zip([s[0] for s in S], starts))
def ld(p):
    x, sr = sf.read(p, dtype='float32'); x = np.stack([x, x], 1) if x.ndim == 1 else x
    return resample_poly(x, SR, sr, axis=0).astype(np.float32) if sr != SR else x
N = int((total + 0.5)*SR); V = np.zeros((N, 2), np.float32)
for (name, dur, _, vi, at), t0 in zip(S, starts):
    x = ld(f'v{vi}.wav'); a = int((t0 + at)*SR); V[a:a + len(x)] += x[:N - a]
V *= 0.89/np.abs(V).max()
secs = [(0, st['words1'] - 0.2, 'investigate', 0.55, []), (st['words1'], st['lift'], 'dark', 0.3, []),
        (st['lift'], st['odo'], 'tension', 0.75, [st['lift'] + 2.0]), (st['odo'], st['photo'], 'drive', 0.9, [st['odo'] + 2.0]),
        (st['photo'], st['words2'], 'investigate', 0.65, []), (st['words2'], total, 'dark', 0.4, [st['words2'] + 0.1])]
score.score(secs, total, 'music.wav', drops=[(st['letter'] + 10.0, st['letter'] + 10.3)])
M = ld('music.wav'); M = np.pad(M, ((0, max(0, N - len(M))), (0, 0)))[:N]
e = np.convolve(np.abs(V).mean(1), np.ones(1440)/1440, 'same'); pres = (e > 0.01).astype(np.float32)
att = np.zeros(N, np.float32); up, dn = 1 - np.exp(-1/(0.1*SR)), 1 - np.exp(-1/(0.5*SR))
hop = 480; p = pres[::hop]; a2 = np.zeros_like(p); u_, d_ = 1 - np.exp(-hop/(0.1*SR)), 1 - np.exp(-hop/(0.5*SR))
for j in range(1, len(p)): a2[j] = a2[j - 1] + (p[j] - a2[j - 1])*(u_ if p[j] > a2[j - 1] else d_)
att = np.repeat(a2, hop)[:N]; att = np.pad(att, (0, N - len(att)))[:, None]
M = M*(10**(-9/20)*(1 - att) + 10**(-21/20)*att)
FX = np.zeros((N, 2), np.float32); K = {}
def fx(name, t, g=-12):
    x = K.setdefault(name, ld(f'../sfx2/{name}.wav')); a = max(0, int(t*SR)); seg = x[:N - a]*10**(g/20); FX[a:a + len(seg)] += seg
fx('paper', 0.1, -16)
per = (10.3 - 0.8)/6
lines = ['Right of first offer for the United States on exports of:', '   chrome, manganese, vanadium, platinum group metals',
         'Up to 3 million tonnes of US LNG a year, for 20 years', 'Improved access for US poultry and pork',
         'In return: an invitation to the G20 summit at Doral', 'In return: a 6-month delay to removal from AGOA']
for i, ln in enumerate(lines):
    ts = 0.6 + i*per
    for k in range(0, len(ln), 2): fx('type_tick', ts + per*0.75*k/len(ln), -22)
fx('riser', 10.3 - 2.5, -17); fx('stamp', 10.3, -6); fx('boom', 10.3, -10); fx('glitch', 10.3, -16)
fx('sub_drop', st['words1'] + 0.05, -10)
for i in range(7): fx('pop', st['words1'] + 0.15 + i*0.16, -24)
fx('whoosh', st['lift'] - 0.15, -10); fx('map_zoom', st['lift'] + 0.3, -12); fx('shimmer', st['lift'] + 2.1, -14)
fx('whoosh_hi', st['flow'] + 0.6, -18); fx('riser', st['flow'] + 2.5 - 2.4, -20); fx('whoosh', st['flow'] + 2.4, -14); fx('pop', st['flow'] + 3.4, -16)
for k in range(30): fx('counter_tick', st['odo'] + 0.35 + k*0.055, -22)
fx('boom', st['odo'] + 1.95, -11); fx('reverse_swell', st['photo'] - 1.8, -16); fx('whoosh', st['photo'] - 0.15, -10)
fx('sub_drop', st['words2'] + 0.05, -10); fx('boom', st['words2'] + 0.1, -14)
mix = V + M + FX*(1 - 0.35*att); sf.write('mix_raw.wav', mix, SR, subtype='FLOAT')
r = subprocess.run(['ffmpeg', '-hide_banner', '-i', 'mix_raw.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
j = json.loads(r[r.rfind('{'):r.rfind('}') + 1])
af = f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true"
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'mix_raw.wav', '-af', af, '-ar', '48000', 'mix.wav'], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'video.mp4', '-i', 'mix.wav', '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p',
                '-c:a', 'aac', '-b:a', '256k', '-shortest', 'APW_Editing_Upgrade_Demo.mp4'], check=True)
print('DEMO_DONE', total)
