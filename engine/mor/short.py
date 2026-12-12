# Vertical Shorts renderer (1080x1920). usage: APW_W=1080 APW_H=1920 python3 short.py A|B|C [preview]
import os, sys, json, math
os.environ.setdefault('APW_W', '1080'); os.environ.setdefault('APW_H', '1920')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'apw'))
from fx import *
from fx import _alpha
from foot import Foot
from chunks import SHORTS
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'src') + '/'
ANTON = '/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
CREDIT = {'SAN': 'Footage: Caradisiac'}
CREDIT.update({'TMA': 'Photo: Adam Cli · CC BY-SA 4.0', 'CC2': 'Photo: Farid Mernissi · CC BY 4.0', 'GOT': 'File photo: Keiichi Yasu · CC BY-SA 2.0'})
FILE = {k: k for k in CREDIT}
FILE.update({k: '../wm/' + k for k in ('TMA', 'CC2', 'GOT')})
# vertical crops (x0, y0, w): 9:16 windows that avoid logos, lower thirds and burned captions — tuned after viewing
VCROP = {'SAN': (0.33, 0.0, 0.31), 'TMA': (0.30, 0.0, 0.316), 'CC2': (0.42, 0.0, 0.316), 'GOT': (0.34, 0.0, 0.316)}
def V(key, ss, **kw):
    def f(dur): return Foot(SRC + FILE[key] + '.mp4', ss, dur, crop=VCROP[key], credit=CREDIT[key], zoom=kw.pop('zoom', (1.06, 1.16)), flash=kw.pop('flash', True), **kw), key
    return f
def CARD(fn):
    def f(dur): cd = fn(dur); cd.nofade = True; return cd, None
    return f

@functools.lru_cache(None)
def afont(size): f = skia.Font(skia.Typeface.MakeFromFile(ANTON), size); f.setSubpixel(True); f.setEdging(skia.Font.Edging.kAntiAlias); return f
EXTRA = [('M twenty-three', 'M23'), ('Twelve thousand tonnes', '12,000 tonnes'), ('twenty percent', '20%'), ('fifteen percent', '15%'), ('eighteen years', '18 years'), ('thirtieth of November', '30 November')]
def cap(s):
    from build import CAP
    for a, b in CAP + EXTRA: s = s.replace(a, b)
    return s
def word_times(sents, starts, durs):
    out = []
    for s, t0, d in zip(sents, starts, durs):
        s = cap(s); ws = s.split(); L = sum(len(w) + 1.5 for w in ws); t = t0
        for w in ws: dd = d*(len(w) + 1.5)/L; out.append((w, t, t + dd)); t += dd
    return out
def phrases(words, maxw=3):
    """group words into short caption phrases (break at punctuation or every 3 words)"""
    out, cur = [], []
    glue = {'to', 'a', 'the', 'of', 'about', 'than', 'from', 'and', 'more', 'million', 'billion'}
    for w in words:
        cur.append(w)
        last = w[0].lower().strip('.,?!')
        sticky = (any(ch.isdigit() for ch in last) or last in glue) and w[0][-1] not in '.,?!:'
        if w[0][-1] in '.,?!:' or (len(cur) >= maxw and not (sticky and len(cur) < maxw + 1)): out.append(cur); cur = []
    if cur: out.append(cur)
    return out

def draw_caption(c, t, groups, y=1470):
    for g in groups:
        if g[0][1] - 0.05 <= t < g[-1][2] + 0.08:
            size = 104; sp = 22; f = afont(size)
            toks = [w[0].upper() for w in g]; widths = [f.measureText(x) for x in toks]; total = sum(widths) + sp*(len(toks) - 1)
            if total > W - 2*SAFE_X: size = int(size*(W - 2*SAFE_X)/total); f = afont(size); widths = [f.measureText(x) for x in toks]; total = sum(widths) + sp*(len(toks) - 1)
            u = eback(prog(t, g[0][1] - 0.05, 0.18), 2.0); x = W/2 - total/2
            c.save(); c.translate(W/2, y); c.scale(0.85 + 0.15*u, 0.85 + 0.15*u); c.translate(-W/2, -y)
            for (w, a, b), tok, wd in zip(g, toks, widths):
                active = a <= t < b + 0.02
                st = paint((0, 0, 0), 1, stroke=14); c.drawString(tok, x, y, f, st)
                c.drawString(tok, x + 3, y + 6, f, paint((0, 0, 0), 0.5, blur=6))
                c.drawString(tok, x, y, f, paint(GOLD if active else WHITE, 1))
                x += wd + sp
            c.restore(); return

def ncard(value, caption, color=GOLD, sub=''):
    def mk(dur):
        cd = lookat(value, caption, dur, color, sub); return cd
    return CARD(mk)
def kin(s, color=WHITE, bg=RED):
    def mk(dur):
        def d(c, t):
            c.clear(skia.Color4f(bg[0]/255, bg[1]/255, bg[2]/255, 1)); c.drawImage(grain(W, H, 20), 0, 0, skia.SamplingOptions(), _alpha(0.3))
            u = eback(prog(t, 0.0, 0.3), 1.8); f = afont(170); lines = s.split('\n')
            for i, ln in enumerate(lines):
                wd = f.measureText(ln); sc = min(1, (W - 2*SAFE_X)/wd)
                c.save(); c.translate(W/2, H/2 - 300 + i*190); c.scale(sc*(0.7 + 0.3*u), sc*(0.7 + 0.3*u))
                c.drawString(ln, -wd/2, 60, f, paint(color, 1)); c.restore()
        return Card(dur, d)
    return CARD(mk)
def bars2(title, a, b):
    def mk(dur):
        def d(c, t):
            c.drawImage(card_bg(), 0, 0) if False else c.clear(skia.Color4f(0.03, 0.05, 0.09, 1))
            text(c, title, W/2, 420, 46, GOLD, eout(prog(t, 0, 0.3)), 'ExtraBold', 0.1, align='c')
            for i, (lab, val, frac, col) in enumerate([a, b]):
                x = 200 + i*420; bw = 260; top = 1240; hmax = 640; u = eout(prog(t, 0.2 + 0.35*i, 0.7)); h = hmax*frac*u
                c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, top - h, bw, h), 12, 12), paint(col, 0.95))
                text(c, numstr(val, u), x + bw/2, top - h - 30, 78, WHITE, clamp(u*3), 'Black', align='c', safe=False)
                text(c, lab, x + bw/2, top + 70, 38, MUTED, clamp(u*3), 'Bold', align='c', safe=False, maxw=380)
        return Card(dur, d)
    return CARD(mk)
def endcard(line):
    def mk(dur):
        def d(c, t):
            c.clear(skia.Color4f(0.02, 0.03, 0.06, 1)); a = eout(prog(t, 0, 0.3))
            text(c, 'AFRICA POWER WATCH', W/2, 760, 54, GOLD, a, 'Black', 0.12, align='c')
            c.drawRect(skia.Rect.MakeXYWH(W/2 - 240*a, 800, 480*a, 5), paint(GOLD, a))
            text(c, line, W/2, 900, 44, WHITE, clamp(prog(t, 0.2, 0.3)), 'Bold', align='c')
        return Card(dur, d)
    return CARD(mk)
def MAP(fn):
    def f(dur): m = fn(dur); m.prefetch(); return m, None
    return f

from plan import TANGIER, TMED, PLANT, TARIFA, KENITRA, AFZ, SAT, MOR, ESP
def m_strait(dur):
    m = PaperMap([(0, -5.55, 35.9, 8.9, 0, 0), (dur, -5.55, 35.88, 9.3, 6, 0)], dur, focus=[('Morocco', MOR), ('Spain', ESP)], lift=99, rivers=0, kicker='Strait of Gibraltar', title='14 km from Europe')
    m.add(Dot(*TANGIER, 0.3, 'Tangier', INK, 'L', 32, big=True), Dot(*TARIFA, 0.5, 'Spain', INK, 'R', 32))
    return m.add(Route([(35.80, -5.60), (36.00, -5.60)], 0.9, 1.6, RED, 8, arrow=True))
def m_kenitra(dur):
    m = Map([(0, -6.55, 34.25, 10.8, 0, 0), (dur, -6.53, 34.24, 11.6, 20, 0)], dur, kicker='Kenitra · location approx.', title='Gotion plant', hud=False, rivers=0, credit=SAT)
    return m.add(PinDrop(*AFZ, 0.4, 'Gotion', CYAN))
def profile(lines):
    def mk(dur):
        def d(c, t):
            c.clear(skia.Color4f(0.05, 0.06, 0.08, 1)); a = eout(prog(t, 0, 0.35))
            r = skia.Rect.MakeXYWH(90, 520, W - 180, 820)
            c.drawRect(r.makeOffset(10, 16), paint((0, 0, 0), 0.6*a, blur=24)); c.drawRect(r, paint(PAPER, a))
            text(c, 'PROFILE', 150, 620, 44, (130, 30, 30), a, 'ExtraBold', 0.2, safe=False, shadow=False)
            for i, (k, v) in enumerate(lines):
                u = eout(prog(t, 0.2 + 0.35*i, 0.35)); y = 760 + i*230
                text(c, k, 150, y, 34, (110, 100, 90), u, 'Bold', 0.15, safe=False, shadow=False)
                text(c, v, 150, y + 84, 70, INK, u, 'Black', safe=False, shadow=False, maxw=W - 300)
        return Card(dur, d)
    return CARD(mk)

PLANS = {
'A': [kin('EUROPE’S\nBEST-SELLING\nCAR', WHITE, (24, 30, 44)), V('SAN', 18.0), MAP(m_strait), bars2('LABOUR PER CAR', ('Morocco', '≈€100', 100/1450, GOLD), ('France', '€1,400+', 1.0, WHITE)),
      ncard('€900', 'labour per car in Spain', WHITE, 'Industry estimates via Motor16'), V('SAN', 125.0), V('TMA', 0.0), kin('CARS BEAT\nPHOSPHATES', WHITE, RED), endcard('Full story on our channel')],
'B': [kin('DID MOROCCO\nREALLY BEAT\nSOUTH AFRICA?', WHITE, RED), kin('“A MILLION\nCARS”', WHITE, (24, 30, 44)), ncard('501,965', 'vehicles Morocco built in 2025', GOLD, 'Figures via NAAMSA'),
      ncard('618,077', 'vehicles South Africa built in 2025', WHITE, 'Figures via NAAMSA'), kin('THE MILLION =\nCAPACITY', WHITE, RED), ncard('−13%', 'finished car exports in 2025', RED, 'Office des changes data'),
      V('CC2', 0.0), endcard('Full story on our channel')],
'C': [kin('AFRICA’S FIRST\nBATTERY\nGIGAFACTORY', WHITE, (24, 30, 44)), MAP(m_kenitra), ncard('20 GWh', 'of battery cells a year, built in 13 months', CYAN, 'Gotion Power Morocco'),
      V('SAN', 104.0), kin('“MADE IN\nEUROPE”?', WHITE, RED), ncard('70%', 'of a car’s parts must be European. Morocco does not count.', RED, 'Franco-German proposal'), endcard('Full story on our channel')],
}
def build(key):
    dur = json.load(open(os.path.join(HERE, 'vo_dur.json')))['SH' + key]; sents = SHORTS[key]
    G = 0.14; t = 0.12; starts = []
    for d in dur: starts.append(t); t += d + G
    total = t + 0.6
    plan = PLANS[key]; assert len(plan) == len(sents), (len(plan), len(sents))
    shots = []
    for i, fac in enumerate(plan):
        a = 0 if i == 0 else starts[i] - 0.08; b = (starts[i + 1] - 0.08) if i + 1 < len(plan) else total
        shots.append([a, b, fac, None, None])
    words = word_times(sents, starts, dur); groups = phrases(words)
    return dict(starts=starts, dur=dur, total=total, shots=shots, groups=groups)

def render_short(key, preview=False):
    B = build(key); out = os.path.join(HERE, f'short_{key}_video.mp4')
    surf = skia.Surface(W, H); enc = Encoder(out); n = int(round(B['total']*FPS)); sfx = []
    for k in range(n):
        t = k/FPS; c = surf.getCanvas(); c.clear(skia.Color4f(0, 0, 0, 1))
        for sh in B['shots']:
            a, b, fac = sh[0], sh[1], sh[2]
            if a <= t < b:
                if sh[3] is None:
                    sh[3], sh[4] = fac(b - a); sfx.append((a, 'whoosh' if sh[4] is None else 'tick'))
                sh[3].draw(c, t - a)
                if sh[4] and CREDIT.get(sh[4]): text(c, CREDIT[sh[4]], W - SAFE_X, SAFE_Y - 60, 24, WHITE, 0.75, 'SemiBold', align='r', shadow=True, safe=False)
            elif t >= b and sh[3] is not None and hasattr(sh[3], 'close'): sh[3].close()
        draw_caption(c, t, B['groups'])
        # progress bar keeps the viewer oriented
        c.drawRect(skia.Rect.MakeXYWH(0, 0, W*t/B['total'], 10), paint(GOLD, 0.95))
        enc.write(surf)
        if preview and k % int(FPS*1.5) == 0: surf.makeImageSnapshot().convert(alphaType=skia.kUnpremul_AlphaType).save(os.path.join(HERE, f'chk/sh{key}_{k//45:02d}.png'))
    enc.close()
    json.dump(dict(sfx=sfx, starts=B['starts'], dur=B['dur'], total=B['total'], words=[w for g in B['groups'] for w in g]), open(os.path.join(HERE, f'short_{key}.json'), 'w'))
    print('rendered', out, B['total'])

if __name__ == '__main__':
    os.makedirs(os.path.join(HERE, 'chk'), exist_ok=True)
    render_short(sys.argv[1], len(sys.argv) > 2)
