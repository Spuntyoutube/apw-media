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
CREDIT = {'APRIL': 'Footage: FLA video via social media', 'MERCS': 'Footage: France 24', 'MERCS_V': 'Footage: Africa Corps via France 24', 'FUEL': 'Footage: France 24',
          'KOCT': 'Footage: Africanews', 'MOD': 'Russian MoD images via WION'}
FILE = {'APRIL': 'RU_APRIL', 'MERCS': 'RU_F24_MERCS', 'MERCS_V': 'RU_F24_MERCS', 'FUEL': 'RU_F24_FUEL', 'KOCT': 'RU_KIDAL_OCT', 'MOD': 'RU_MOD'}
# vertical crops (x0, y0, w): 9:16 windows that avoid logos, tickers and burned captions
VCROP = {'APRIL': (0.36, 0.0, 0.31), 'MERCS': (0.30, 0.0, 0.31), 'MERCS_V': (0.345, 0.0, 0.31), 'FUEL': (0.30, 0.0, 0.31), 'KOCT': (0.10, 0.04, 0.30), 'MOD': (0.36, 0.0, 0.24)}
def V(key, ss, **kw):
    def f(dur): return Foot(SRC + FILE[key] + '.mp4', ss, dur, crop=VCROP[key], credit='', zoom=kw.pop('zoom', (1.06, 1.16)), flash=kw.pop('flash', True), **kw), key
    return f
def CARD(fn):
    def f(dur): cd = fn(dur); cd.nofade = True; return cd, None
    return f

@functools.lru_cache(None)
def afont(size): f = skia.Font(skia.Typeface.MakeFromFile(ANTON), size); f.setSubpixel(True); f.setEdging(skia.Font.Edging.kAntiAlias); return f
EXTRA = [('Three hundred and forty-nine', '349'), ('Seventy', '70'), ('More than three hundred', 'More than 300')]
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

KIDAL = (18.44, 1.41); TESSALIT = (20.20, 1.01); AGUELHOK = (19.46, 0.86); BAMAKO = (12.64, -8.00)
DAKAR = (14.69, -17.44); ABIDJAN = (5.32, -4.02); CONAKRY = (9.64, -13.58); KAYES = (14.45, -11.44); SIKASSO = (11.32, -5.67)
from plan import XMark, Pulse
def m_kidal(dur):
    m = Map([(0, 2.0, 15.0, 3.6, 0, 0), (dur, 1.4, 18.4, 7.4, 25, 0)], dur, kicker='Northern Mali', title='Kidal', hud=False, rivers=0, focus=[('Mali', RED)], dim=0.3,
            credit='Imagery: EOX Sentinel-2 cloudless 2023')
    return m.add(PinDrop(*KIDAL, dur*0.6, 'Kidal', RED))
def m_three(dur):
    m = Map([(0, 1.1, 19.3, 6.9, 0, 0), (dur, 1.1, 19.3, 7.3, 20, 0)], dur, kicker='April–May 2026', title='Three towns abandoned', hud=False, rivers=0, credit='Imagery: EOX Sentinel-2 cloudless 2023')
    m.clouds = True
    return m.add(XMark(*KIDAL, -1, 'Kidal', 'x'), XMark(*TESSALIT, 0.3, 'Tessalit', 'x'), XMark(*AGUELHOK, 0.3 + dur*0.35, 'Aguelhok', 'x'))
def m_landlocked(dur):
    m = PaperMap([(0, -9.0, 11.0, 5.4, 0, 0), (dur, -8.5, 11.5, 5.8, 10, 0)], dur, focus=[('Mali', (214, 48, 49))], lift=0.3, rivers=0, kicker='Mali', title='Landlocked', credit='Map: Natural Earth')
    m.add(Dot(*BAMAKO, 0.3, 'Bamako', (40, 36, 30), 'R', 30, big=True))
    return m.add(Route([DAKAR, (14.0, -14.5), KAYES, BAMAKO], 0.5, 1.6, (40, 36, 30), 6, dashed=True), Route([ABIDJAN, (8.0, -5.2), SIKASSO, BAMAKO], 0.6, 1.7, (40, 36, 30), 6, dashed=True),
                 Route([CONAKRY, (10.5, -10.5), BAMAKO], 0.7, 1.8, (40, 36, 30), 6, dashed=True))

PLANS = {
'A': [V('MERCS_V', 1.0, flash=False), V('KOCT', 28), MAP(m_kidal), V('APRIL', 0.5), V('MERCS_V', 5.5), MAP(m_three), kin('NEW\nTACTICS'), V('MOD', 124),
      bars2('AIR STRIKES PER WEEK', ('Before April', '7', 7/16, MUTED), ('After April', '16', 1.0, RED)), V('KOCT', 31), kin('LOSING AFRICA,\nOR FIGHTING\nDIRTIER?', WHITE, (24, 30, 44))],
'B': [kin('LEAKED\nDEATH\nRECORDS', WHITE, RED), V('MERCS', 28.5), ncard('349', 'Russian fighters dead in Mali, 2023–2026', RED, 'Tally: The Guardian'),
      ncard('≈70', 'killed in one ambush, July 2024', RED), ncard('43', 'killed in the April 2026 offensive', RED), ncard('10%+', 'of the force, one investigator says', ORANGE),
      V('MERCS_V', 3.0), endcard('Follow for more')],
'C': [V('FUEL', 8.5, flash=False), MAP(m_landlocked), V('FUEL', 48.5), V('FUEL', 96.0), ncard('300+', 'fuel tankers destroyed', RED), V('FUEL', 40.5),
      kin('RUSSIA\nPROMISED\nFUEL', WHITE, (24, 30, 44)), V('FUEL', 104.0), endcard('Full story on our channel')],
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
