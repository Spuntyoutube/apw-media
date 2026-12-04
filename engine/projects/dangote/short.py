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
CREDIT = {'REF_TRIP': 'Footage: Ekingz Visuals', 'REF_CRUDE': 'Footage: YouTube (ivL5RW1q2mo)', 'REF_JETTY': 'Footage: Play House Africa',
          'REF_2021': 'Footage: Ludo Liu', 'NGX_47BN': 'Footage: Al Jazeera English', 'NGX_DEC1': 'Footage: Bloomberg',
          'FUEL_PINCH': 'Footage: CGTN Africa', 'FUEL_QUEUE': 'Footage: TVC News'}
# vertical crops (x0, y0, w) as fractions of the source; full-height 9:16 windows that avoid logos / lower thirds
VCROP = {'REF_TRIP': (0.30, 0.0, 0.316), 'REF_CRUDE': (0.17, 0.0, 0.66), 'REF_JETTY': (0.20, 0.08, 0.27), 'REF_2021': (0.34, 0.0, 0.29),
         'NGX_47BN': (0.40, 0.0, 0.27), 'NGX_DEC1': (0.34, 0.0, 0.27), 'FUEL_PINCH': (0.34, 0.0, 0.26), 'FUEL_QUEUE': (0.36, 0.09, 0.24)}
def V(key, ss, **kw):
    def f(dur): return Foot(SRC + key + '.mp4', ss, dur, crop=VCROP[key], credit='', zoom=kw.pop('zoom', (1.06, 1.16)), flash=kw.pop('flash', True), **kw), key
    return f
def CARD(fn):
    def f(dur): return fn(dur), None
    return f

@functools.lru_cache(None)
def afont(size): f = skia.Font(skia.Typeface.MakeFromFile(ANTON), size); f.setSubpixel(True); f.setEdging(skia.Font.Edging.kAntiAlias); return f
EXTRA = [('Three point seven million', '3.7 million'), ('three point seven million', '3.7 million'), ('one hundred and twenty', '120'), ('fifteen million', '15 million'),
         ('nearly three times', 'nearly 3x'), ('more than eighty percent', 'more than 80%'), ('just over four', 'just over 4%'), ('Ten shares', '10 shares')]
def cap(s):
    from build import CAP
    for a, b in EXTRA + CAP: s = s.replace(a, b)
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

ADD = (6.458, 4.015); LAGOS = (6.45, 3.4); TEX = (27.8, -97.3)
def g_world(dur):   # applicants from about 120 countries: arcs into Lagos
    src = [(51.5, -0.1), (40.7, -74), (25.2, 55.3), (-26.2, 28.0), (5.6, -0.2), (-1.3, 36.8), (48.9, 2.35), (19.1, 72.9), (31.2, 121.5), (-23.5, -46.6)]
    return Globe([(0, 20, 15, 330), (dur, 8, 8, 470)], dur, focus=[('Nigeria', RED, 0.3)], arcs=[(s, LAGOS, 0.2 + 0.18*i, 1.0, GOLD) for i, s in enumerate(src)], credit='')
def g_texas(dur):
    return Globe([(0, -80, 22, 420), (dur, -20, 14, 470)], dur, focus=[('Nigeria', RED, dur*0.55), ('United States of America', CYAN, 0.2)], arcs=[(TEX, LAGOS, 0.4, dur*0.8, GOLD)], credit='')
def m_refinery(dur):
    m = Map([(0, 4.0, 6.45, 10.8, 0, 0), (dur, 4.015, 6.455, 13.4, 30, 0)], dur, kicker='Lekki, Lagos', title='Dangote refinery', hud=False, credit='Imagery: EOX Sentinel-2 cloudless 2023')
    m.clouds = True; return m.add(PinDrop(*ADD, dur*0.5, '650,000 barrels/day', RED))
def m_atlantic(dur):
    m = Map([(0, -48, 18, 3.05, 0, 0), (dur, -40, 16, 3.25, 0, 0)], dur, layer='bm', kicker='Over one year', title='~30% of its crude: from the US', hud=False, rivers=0, credit='Imagery: NASA Blue Marble via EOX')
    way = [TEX, (24.5, -84), (20, -60), (12, -30), (5.5, -5), (6.3, 3.6)]
    return m.add(Ship(way, 0.3, dur - 0.3, GOLD, 1.3), Dot(*TEX, 0.2, 'Texas', CYAN, 'R', 30, big=True), Dot(*LAGOS, 0.2, 'Lagos', RED, 'L', 30, big=True))

PLANS = {
'A': [V('REF_TRIP', 17, flash=False), V('NGX_47BN', 25), ncard('$4', 'for 10 shares'), MAP(g_world) if False else CARD(lambda d: g_world(d)),
      bars2('SHARES WANTED VS OFFERED', ('Wanted', '11BN', 1.0, GOLD), ('Offered', '4.1BN', 4.1/11, MUTED)),
      ncard('$58BN', 'value at the close, day one', GREEN, 'up 19.8% on the IPO price'), V('NGX_47BN', 101), kin('THE\nCATCH'),
      ncard('80%+', 'still controlled by Aliko Dangote', GOLD), ncard('4%', 'shared by everyone who bought in', CYAN), V('REF_2021', 60)],
'B': [V('REF_CRUDE', 0.3, zoom=(1.0, 1.08), flash=False), CARD(g_texas), ncard('1.6M', "barrels a day: Nigeria's output"), MAP(m_refinery), kin('SO WHY\nIMPORT?'),
      V('FUEL_PINCH', 31, speed=0.55), ncard('30–40%', 'of its crude comes from abroad', RED), MAP(m_atlantic), V('REF_2021', 75), endcard('Follow for more')],
'C': [V('REF_TRIP', 19, flash=False), ncard('+47%', 'petrol imports, October 2026', RED), V('REF_CRUDE', 14.5, zoom=(1.0, 1.08)), ncard('42%', 'of its petrol went abroad', ORANGE),
      V('FUEL_PINCH', 31, speed=0.55), ncard('₦1,000+', 'per litre at the pump', RED), V('REF_JETTY', 9.5), V('NGX_47BN', 30), kin('NOT SO\nGREAT FOR\nDRIVERS', WHITE, (24, 30, 44)), endcard('Full story on our channel')],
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
