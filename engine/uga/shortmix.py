# mix + mux a Short: narration, ducked music bed, light sfx -> loudnorm -14 -> final mp4
import sys, json, subprocess, numpy as np, soundfile as sf
from scipy.signal import resample_poly
k = sys.argv[1]; SR = 48000; J = json.load(open(f'short_{k}.json')); N = int((J['total'] + 0.2)*SR)
def db(x): return 10**(x/20)
def load(p):
    if p.endswith('.mp3'):
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout
        return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
    x, sr = sf.read(p, dtype='float32'); x = np.stack([x, x], 1) if x.ndim == 1 else x
    return resample_poly(x, SR, sr, axis=0).astype(np.float32) if sr != SR else x
vo = np.zeros((N, 2), np.float32)
for i, t in enumerate(J['starts']):
    x = load(f'vo/SH{k}_{i:02d}.wav'); a = int(t*SR); vo[a:a + len(x)] += x[:N - a]
vo *= db(-1)/np.abs(vo).max()
e = np.convolve(np.abs(vo).mean(1), np.ones(1440)/1440, 'same'); pres = (e > 0.01).astype(np.float32)
att = np.zeros(N, np.float32); up, dn = 1 - np.exp(-1/(0.1*SR)), 1 - np.exp(-1/(0.5*SR))
hop = 480; p = pres[::hop]; a_ = np.zeros_like(p)
for j in range(1, len(p)): a_[j] = a_[j-1] + (p[j] - a_[j-1])*((1 - np.exp(-hop/(0.1*SR))) if p[j] > a_[j-1] else (1 - np.exp(-hop/(0.5*SR))))
att = np.repeat(a_, hop)[:N]; att = np.pad(att, (0, N - len(att)))[:, None]
sys.path.insert(0, '../apw'); import score
mood = {'A': 'tension', 'B': 'drive', 'C': 'dark'}[k]
score.score([(0, J['total'], mood, 0.75, [0.05])], J['total'], f'sh{k}_score.wav')
m = load(f'sh{k}_score.wav')[:N]; m = np.pad(m, ((0, N - len(m)), (0, 0)))
m /= np.sqrt((m**2).mean())*4; m *= (db(-13)*(1 - att) + db(-27)*att)
f = int(0.8*SR); m[:f] *= np.linspace(0, 1, f)[:, None]; m[-f:] *= np.linspace(1, 0, f)[:, None]
fx = np.zeros((N, 2), np.float32); G = {'whoosh': -21, 'tick': -22}
for t, n in J['sfx']:
    if t < 0.05: continue
    x = load(f'sfx/{n}.wav')*db(G.get(n, -22)); a = max(0, int((t - (0.3 if n == 'whoosh' else 0))*SR)); fx[a:a + len(x)] += x[:N - a]
fx *= (1 - 0.5*att)
sf.write(f'sh{k}_raw.wav', vo + m + fx, SR, subtype='FLOAT')
r = subprocess.run(['ffmpeg', '-hide_banner', '-i', f'sh{k}_raw.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
j = json.loads(r[r.rfind('{'):r.rfind('}') + 1])
af = f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true"
names = {'A': 'Short_A_Kenya_Beat_Uganda', 'B': 'Short_B_Worlds_Longest_Heated_Pipeline', 'C': 'Short_C_Spending_Oil_Money'}
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'short_{k}_video.mp4', '-i', f'sh{k}_raw.wav', '-map', '0:v', '-map', '1:a', '-af', af, '-c:v', 'libx264', '-preset', 'medium',
                '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest', '-movflags', '+faststart', f'{names[k]}.mp4'], check=True)
print('done', names[k])
