# Dangote IPO shot plan (16:9). Faster cutting (~3.5 s), anchor-then-context, new map styles and cards.
import sys, os
BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(BASE, '..', 'apw'))
from fx import *
from fx import _alpha
from foot import Foot, Over, overlays
S = os.path.join(BASE, 'src') + '/'

SRC = {  # (x0, y0, w) crops remove logos, tickers, lower thirds and watermarks
    'REF_TRIP':  ((0.0, 0.08, 0.84), 'Footage: Ekingz Visuals'),
    'REF_JETTY': ((0.04, 0.12, 0.78), 'Footage: Play House Africa'),
    'REF_2021':  ((0.06, 0.0, 0.86), 'Footage: Ludo Liu (2021)'),
    'REF_CRUDE': ((0.17, 0.30, 0.66), 'Footage: YouTube (ivL5RW1q2mo)'),
    'NGX_DEC1':  ((0.08, 0.0, 0.80), 'Footage: Bloomberg'),
    'NGX_47BN':  ((0.10, 0.0, 0.76), 'Footage: Al Jazeera English'),
    'FUEL_PINCH':((0.10, 0.0, 0.72), 'Footage: CGTN Africa'),
    'FUEL_QUEUE':((0.16, 0.09, 0.68), 'Footage: TVC News'),
}
def F(key, ss, **kw):
    crop, credit = SRC[key]
    def f(dur, offs): return Foot(S + key + '.mp4', ss, dur, crop=crop, credit=credit, **kw), ([(0, 'whoosh')] if kw.get('flash') else [])
    f.kind = 'foot'; return f
def C(card_fn, sfx=('whoosh',), **over):
    def f(dur, offs):
        d = card_fn(dur, offs); d.dur = dur
        return (Over(d, **over) if over else d), [(0, s) for s in sfx]
    f.kind = 'card'; return f
def M(map_fn, sfx=('whoosh',), **over):
    def f(dur, offs):
        m = map_fn(dur, offs); m.prefetch()
        return (Over(m, **over) if over else m), [(0, s) for s in sfx]
    f.kind = 'map'; return f
def at(offs, i, d=0.0): return (offs[i] if i < len(offs) else offs[-1]) + d
def seqc(maker):
    def mk(dur, offs): cd = maker(dur, offs); cd.nofade = True; return cd
    return mk

# ---------------- cards ----------------
def L(value, caption, color=GOLD, sub='', circle=True): return lambda d, o: lookat(value, caption, d, color, sub, circle)
def K(k, s, sub='', color=GOLD, size=130): return lambda d, o: kinetic(k, s, sub, color, d, size)
def bars_t(k, rows, note=''):
    def mk(dur, offs): return bars(k, [(l, v, f, col, at(offs, si, 0.1)) for l, v, f, col, si in rows], dur, note)
    return mk
def punch(word, bg=RED, color=WHITE):
    ANTON = '/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
    def mk(dur, offs):
        def d(c, t):
            c.clear(skia.Color4f(bg[0]/255, bg[1]/255, bg[2]/255, 1)); c.drawImage(grain(W, H, 20), 0, 0, skia.SamplingOptions(), _alpha(0.3))
            f = skia.Font(skia.Typeface.MakeFromFile(ANTON), 300); wd = f.measureText(word); sc = min(1, (W - 2*SAFE_X)/wd)
            u = eback(prog(t, 0, 0.3), 1.8); z = sc*(0.75 + 0.25*u + 0.03*t)
            c.save(); c.translate(W/2, H/2); c.scale(z, z); c.drawString(word, -wd/2, 105, f, paint(color, 1)); c.restore()
        cd = Card(dur, d); return cd
    return mk
def ipo_to_close(dur, offs):
    def d(c, t):
        kicker(c, 'NIGERIAN EXCHANGE · DANGREF', W/2, 330, t, 0.05, GOLD, 'c')
        a1 = eout(prog(t, 0.15, 0.4)); a2 = eout(prog(t, 0.9, 0.4)); u = eout(prog(t, 0.6, 0.4))
        text(c, '₦525', W/2 - 380, 600, 170, MUTED, a1, 'Black', align='c'); text(c, 'IPO price', W/2 - 380, 680, 34, MUTED, a1, 'SemiBold', align='c')
        c.drawLine(W/2 - 160, 545, W/2 - 160 + 320*u, 545, paint(GREEN, 1, stroke=10));
        if u > 0.95:
            p = skia.Path(); p.moveTo(W/2 + 170, 545); p.lineTo(W/2 + 130, 515); p.lineTo(W/2 + 130, 575); p.close(); c.drawPath(p, paint(GREEN, 1))
        text(c, '₦629', W/2 + 380, 600, 170, WHITE, a2, 'Black', align='c'); text(c, 'Close, 1 Dec 2026', W/2 + 380, 680, 34, GREEN, a2, 'SemiBold', align='c')
        pill(c, '+19.8% in one day', W/2, 820, t, 1.4, GREEN, 40, 'c')
    return Card(dur, d)
def pricechart(dur, offs):
    """IPO price, then day-one open / high / close (only these points are reported; line between them is illustrative)"""
    pts = [('IPO', 525), ('Open', 650), ('High', 682), ('Close', 629)]
    def d(c, t):
        kicker(c, 'LISTING DAY · 1 DECEMBER 2026', SAFE_X + 60, 300, t)
        x0, x1, y0, y1 = SAFE_X + 120, W - SAFE_X - 120, 840, 400; lo, hi = 480, 720
        def P(i, v): return x0 + (x1 - x0)*i/3, y0 - (v - lo)/(hi - lo)*(y0 - y1)
        c.drawLine(x0, P(0, 525)[1], x1, P(0, 525)[1], paint(MUTED, 0.5, stroke=2))
        text(c, 'IPO price ₦525', x1, P(0, 525)[1] + 40, 26, MUTED, eout(prog(t, 0.2, 0.3)), 'SemiBold', align='r')
        u = prog(t, 0.4, max(0.5, at(offs, 0, 2.6) - 0.4)); path = skia.Path(); k = u*3
        for i in range(4):
            if i > k + 1e-6: break
            x, y = P(i, pts[i][1]); (path.moveTo if i == 0 else path.lineTo)(x, y)
        if k < 3:
            i = int(k); f = k - i; xa, ya = P(i, pts[i][1]); xb, yb = P(i + 1, pts[i + 1][1]); path.lineTo(xa + (xb - xa)*f, ya + (yb - ya)*f)
        c.drawPath(path, paint(GREEN, 0.4, stroke=14, blur=6)); c.drawPath(path, paint(GREEN, 1, stroke=6))
        for i, (lab, v) in enumerate(pts):
            if k >= i - 0.02:
                x, y = P(i, v); a = eout(prog(t, 0.4 + i*(max(0.5, at(offs, 0, 2.6) - 0.4))/3, 0.3))
                c.drawCircle(x, y, 10, paint(WHITE, a)); text(c, f'₦{v}', x, y - 30, 40, WHITE, a, 'Black', align='c'); text(c, lab, x, y + 56, 26, MUTED, a, 'SemiBold', align='c')
        text(c, 'Only the open, high and close are shown; the line between them is illustrative.', W/2, H - SAFE_Y - 40, 22, MUTED, 0.8, 'Medium', align='c')
    return Card(dur, d)
def donut(k, slices, center, sub='', t0s=None):
    """slices: (label, frac, color)"""
    def mk(dur, offs):
        def d(c, t):
            kicker(c, k, W/2, 260, t, 0.05, GOLD, 'c'); cx, cy, r = W/2 - 330, 600, 230; a0 = -90
            u = eout(prog(t, 0.2, 1.0))
            for i, (lab, fr, col) in enumerate(slices):
                sweep = 360*fr*u; rect = skia.Rect.MakeXYWH(cx - r, cy - r, 2*r, 2*r)
                c.drawArc(rect, a0, sweep, False, paint(col, 1, stroke=90, cap=False)); a0 += 360*fr*u
                text(c, f'{lab}', W/2 + 60, 470 + i*110, 40, col, clamp(prog(t, 0.6 + 0.3*i, 0.3)), 'ExtraBold')
            text(c, center, cx, cy + 30, 90, WHITE, u, 'Black', align='c', safe=False)
            if sub: text(c, sub, W/2, H - SAFE_Y - 60, 26, MUTED, clamp(prog(t, 1.4, 0.4)), 'SemiBold', align='c')
        return Card(dur, d)
    return mk
def profitchart(dur, offs, part=2):
    rows = [('2024', -1.5, 'loss', 0), ('2025', -0.476, 'loss', 1)] if part == 1 else [('2024', -1.5, 'loss', -9), ('2025', -0.476, 'loss', -9), ('H1 2026', 1.8, 'profit', 0), ('9M 2026*', 4.73, 'profit', 1)]
    def d(c, t):
        kicker(c, 'NET RESULT, US$ BILLIONS', SAFE_X + 60, 280, t)
        base = 700; sc = 75; bw = 230; x0 = SAFE_X + 200
        c.drawLine(SAFE_X + 120, base, W - SAFE_X - 80, base, paint(MUTED, 0.6, stroke=2))
        for i, (lab, v, kind, si) in enumerate(rows):
            u = 1.0 if si < 0 else eout(prog(t, at(offs, si, 0.15), 0.6)); h = abs(v)*sc*u; x = x0 + i*330; col = RED if v < 0 else GREEN
            r = skia.Rect.MakeXYWH(x, base - h if v > 0 else base, bw, h); c.drawRect(r, paint(col, 0.95))
            if u > 0:
                text(c, ('−' if v < 0 else '+') + f'${abs(v):g}bn', x + bw/2, (base - h - 24) if v > 0 else (base + h + 56), 46, WHITE, clamp(u*3), 'Black', align='c', safe=False)
                text(c, lab, x + bw/2, base + (40 if v > 0 else -20), 30, MUTED, clamp(u*3), 'Bold', align='c', safe=False)
        text(c, '*Unaudited, first nine months. H1 and 9M overlap: 9M includes H1.', W/2, H - SAFE_Y - 40, 22, MUTED, 0.8, 'Medium', align='c')
    return Card(dur, d)
def two_ups(dur, offs):
    def d(c, t):
        for i, (lab, col, si) in enumerate([('Record local production', GREEN, 1), ('Rising imports', RED, 2)]):
            u = eback(prog(t, at(offs, si, 0.05), 0.4)); a = clamp(prog(t, at(offs, si, 0.0), 0.15))
            x = W/2 + (-1 if i == 0 else 1)*400; y = 560
            p = skia.Path(); p.moveTo(x, y - 170*u); p.lineTo(x - 90*u, y - 60*u); p.lineTo(x - 35*u, y - 60*u); p.lineTo(x - 35*u, y + 60*u)
            p.lineTo(x + 35*u, y + 60*u); p.lineTo(x + 35*u, y - 60*u); p.lineTo(x + 90*u, y - 60*u); p.close(); c.drawPath(p, paint(col, a))
            text(c, lab, x, y + 160, 50, WHITE, a, 'Black', align='c', maxw=760)
        kicker(c, 'NIGERIA · OCTOBER 2026', W/2, 250, t, 0.05, GOLD, 'c')
    return Card(dur, d)
def bets(dur, offs):
    items = [('Crude', 'Feed the refinery with Nigerian oil at a fair price', GOLD, 0), ('Margins', 'Profits survive after the Gulf war fades', CYAN, 1), ('Competition', 'One empire stays open to rivals', RED, 2)]
    def d(c, t):
        kicker(c, 'WHAT IPO BUYERS ARE BETTING ON', W/2, 250, t, 0.05, GOLD, 'c')
        cw, ch = 470, 470; gap = 60; x0 = (W - 3*cw - 2*gap)/2
        for i, (h, s_, col, si) in enumerate(items):
            u = eback(prog(t, at(offs, si, 0.05), 0.45), 1.3); a = clamp(prog(t, at(offs, si, 0), 0.2))
            if a <= 0: continue
            x = x0 + i*(cw + gap); y = 360 + 60*(1 - u)
            c.save(); c.translate(x + cw/2, y + ch/2); c.rotate((i - 1)*2.5*(1 - 0.5*u)); c.translate(-(x + cw/2), -(y + ch/2))
            r = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, cw, ch), 18, 18); c.drawRRect(r, paint((0, 0, 0), 0.5*a, blur=20)); c.drawRRect(r, paint(NAVY, 0.95*a)); c.drawRRect(r, paint(col, a, stroke=4))
            text(c, f'BET {i + 1}', x + 40, y + 80, 28, col, a, 'ExtraBold', 0.2, safe=False, shadow=False)
            text(c, h, x + 40, y + 170, 64, WHITE, a, 'Black', safe=False, shadow=False, maxw=cw - 80)
            for j, ln in enumerate(wrap(s_, 34, 'SemiBold', cw - 80)): text(c, ln, x + 40, y + 250 + j*46, 34, MUTED, a, 'SemiBold', safe=False, shadow=False)
            c.restore()
    return Card(dur, d)
def title_sting(dur, offs):
    def d(c, t):
        a = eout(prog(t, 0.15, 0.5)); text(c, 'AN AFRICA POWER WATCH INVESTIGATION', W/2, 390, 26, GOLD, a, 'ExtraBold', 0.3, align='c')
        u = eout(prog(t, 0.3, 0.6)); c.drawRect(skia.Rect.MakeXYWH(W/2 - 380*u, 430, 760*u, 4), paint(GOLD, u))
        pop(c, 'DANGOTE WENT PUBLIC', W/2, 560, 110, WHITE, t, 0.45, align='c')
        pop(c, 'WAS IT WORTH THE HYPE?', W/2, 680, 84, GOLD, t, 0.75, align='c')
    return Card(dur, d)
def question(dur, offs):
    def d(c, t):
        pop(c, 'At that price,', W/2, 470, 90, WHITE, t, at(offs, 1, 0.0), align='c')
        pop(c, 'would you have bought?', W/2, 590, 90, GOLD, t, at(offs, 1, 0.4), align='c')
        rise(c, 'Not financial advice', W/2, 330, 30, MUTED, t, 0.1, 'SemiBold', align='c')
        a = clamp(prog(t, at(offs, 2, 0.0), 0.3))
        if a > 0:
            bx, by = W/2 - 260, 700; c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(bx, by, 520, 100), 50, 50), paint(WHITE, 0.95*a))
            text(c, 'Tell me in the comments', W/2, by + 64, 38, NAVY, a, 'ExtraBold', align='c', shadow=False)
    return Card(dur, d)
def endscreen(dur, offs):
    def d(c, t):
        text(c, 'WATCH NEXT', SAFE_X + 80, 330, 30, GOLD, eout(prog(t, 0, 0.3)), 'ExtraBold', 0.25)
        a = eout(prog(t, 0.2, 0.4)); bw, bh = 840, 472
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(SAFE_X + 80, 370, bw, bh), 14, 14), paint(WHITE, 0.08*a))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(SAFE_X + 80, 370, bw, bh), 14, 14), paint(GOLD, 0.8*a, stroke=3))
        text(c, 'Dangote Refinery Explained', SAFE_X + 80 + bw/2, 370 + bh/2 + 18, 46, WHITE, a, 'Black', align='c', safe=False)
        text(c, 'AFRICA POWER WATCH', W - SAFE_X - 80, 600, 54, GOLD, a, 'Black', 0.1, align='r')
        text(c, 'Subscribe for the next investigation', W - SAFE_X - 80, 660, 32, WHITE, a, 'SemiBold', align='r')
    return Card(dur, d)
def subscribe_extra(c, t, t0):
    u = eback(prog(t, t0, 0.5)); a = clamp(prog(t, t0, 0.2))
    if a <= 0: return
    w, h = 420, 96; x, y = W/2 - w/2, H/2 + 120
    c.save(); c.translate(W/2, y + h/2); c.scale(u, u); c.translate(-W/2, -(y + h/2))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), 14, 14), paint(RED, 0.95*a))
    text(c, 'SUBSCRIBE', W/2, y + 64, 48, WHITE, a, 'Black', 0.06, align='c', shadow=False); c.restore()
class FootX(Foot):
    def __init__(self, *a, extra=None, **k): super().__init__(*a, **k); self.extra = extra
    def draw(self, c, t):
        super().draw(c, t)
        if self.extra: self.extra(c, t)
def FX(key, ss, extra, **kw):
    crop, credit = SRC[key]
    def f(dur, offs): return FootX(S + key + '.mp4', ss, dur, crop=crop, credit=credit, extra=lambda c, t: extra(c, t, offs), **kw), [(0.4, 'pop')]
    f.kind = 'foot'; return f

# ---------------- maps ----------------
REF = (6.458, 4.015); PORT = (6.421, 4.006); LAGOS = (6.45, 3.4); TEX = (27.8, -97.3)
AFRICA = ['Zimbabwe', 'Zambia', 'Uganda', 'Tunisia', 'Togo', 'United Republic of Tanzania', 'eSwatini', 'South Sudan', 'Sudan', 'South Africa', 'Somalia', 'Sierra Leone', 'Senegal', 'Rwanda', 'Nigeria', 'Niger', 'Namibia', 'Mozambique', 'Morocco', 'Mauritania', 'Mali', 'Malawi', 'Madagascar', 'Libya', 'Liberia', 'Lesotho', 'Kenya', 'Guinea-Bissau', 'Guinea', 'Ghana', 'Gambia', 'Gabon', 'Ethiopia', 'Eritrea', 'Equatorial Guinea', 'Egypt', 'Djibouti', 'Ivory Coast', 'Democratic Republic of the Congo', 'Republic of the Congo', 'Chad', 'Central African Republic', 'Cameroon', 'Burundi', 'Burkina Faso', 'Botswana', 'Benin', 'Angola', 'Algeria']
def g_applicants(dur, offs):
    src = [(51.5, -0.1), (40.7, -74), (25.2, 55.3), (-26.2, 28.0), (5.6, -0.2), (-1.3, 36.8), (48.9, 2.35), (19.1, 72.9), (31.2, 121.5), (-23.5, -46.6), (52.5, 13.4), (43.7, -79.4)]
    return Globe([(0, 25, 18, 360), (dur, 10, 10, 470)], dur, focus=[('Nigeria', RED, 0.3)], arcs=[(s, LAGOS, 0.3 + 0.15*i, 1.0, GOLD) for i, s in enumerate(src)],
                 kicker='Almost 3.7 million applications', title='From about 120 countries')
def g_texas(dur, offs):
    return Globe([(0, 0, 10, 430), (dur, -45, 18, 520)], dur, focus=[('Nigeria', RED, 0.1), ('United States of America', CYAN, dur*0.4)], arcs=[(TEX, LAGOS, dur*0.45, dur*0.5, GOLD)],
                 kicker='Where the crude comes from', title='Texas → Lagos')
def g_jamnagar(dur, offs):
    return Globe([(0, 20, 12, 430), (dur, 40, 15, 470)], dur, focus=[('Nigeria', RED, 0.2), ('India', ORANGE, 0.8)], arcs=[(LAGOS, (22.35, 69.87), 1.0, 1.6, GOLD)],
                 kicker='The record to beat', title="India's Jamnagar refinery")
def m_lekki(dur, offs):
    m = Map([(0, 3.6, 6.5, 9.2, 0, 0), (dur*0.55, 3.95, 6.46, 12.0, 15, 0), (dur, 4.012, 6.452, 13.3, 35, -3)], dur, kicker='Lekki Free Zone, Lagos', title='Dangote Petroleum Refinery', rivers=0)
    m.clouds = True
    zone = [(6.485, 3.988), (6.488, 4.012), (6.452, 4.046), (6.438, 4.040), (6.437, 3.985)]
    return m.add(Dot(*LAGOS, 0.3, 'Lagos', WHITE, 'L', big=True), Zone(zone, at(offs, 1, 0.2), GOLD, 'Refinery', 0.18), PinDrop(*PORT, at(offs, 1, 1.2), 'Jetty & port', CYAN))
def m_refinery(dur, offs):
    m = Map([(0, 4.0, 6.47, 11.6, 0, 0), (dur, 4.015, 6.455, 13.2, 30, 0)], dur, kicker='Dangote refinery', title='650,000 barrels a day', rivers=0)
    m.clouds = True; return m.add(PinDrop(*REF, 0.8, 'Crude capacity: ~650,000 b/d', RED))
def m_atlantic(dur, offs):
    m = Map([(0, -48, 22, 3.25, 0, 0), (dur, -44, 18, 3.45, 10, 0)], dur, layer='bm', kicker='Over one year', title='About 30% of its crude: American', rivers=0)
    way = [TEX, (24.5, -84), (21.5, -72), (16, -45), (9, -18), (5.0, -2), (6.3, 3.9)]
    return m.add(Ship(way, 0.4, dur - 0.2, GOLD, 1.2), Dot(*TEX, 0.2, 'Texas, USA', CYAN, 'R', 30, big=True), Dot(*LAGOS, 0.2, 'Lagos', RED, 'L', 30, big=True),
                 Badge(30, -30, dur*0.5, 'WTI Midland crude', GOLD, 32))
def m_gulf(dur, offs):
    m = Map([(0, 50.5, 28.5, 4.4, 0, 0), (dur, 53, 26.5, 5.2, 25, 0)], dur, layer='bm', kicker='2026', title='War in the Gulf', header='TR', hud=False, focus=[('Iran', RED)], dim=0.25, rivers=0)
    return m.add(Badge(26.5, 52.5, dur*0.45, 'Fuel supply disrupted', RED, 32))
def pm_nigeria(dur, offs):
    m = PaperMap([(0, 10, 6, 3.6, 0, 0), (dur, 7, 8.5, 5.0, 15, 0)], dur, focus=[('Nigeria', (214, 48, 49))], lift=0.6, rivers=4, kicker="Africa's biggest oil producer", title='Nigeria',
                 labels_serif=[('Gulf of Guinea', 1.5, 3.0, 34, 1.4), ('Niger', 9.5, 16.5, 30, 1.4), ('Chad', 18.5, 15.0, 30, 1.4), ('Cameroon', 13.6, 4.4, 30, 1.4)])
    return m.add(Badge(9.0, 8.0, at(offs, 1, 0.3), '≈1.6 million barrels/day', GOLD, 34))
def pm_africa_all(dur, offs):
    import random as _r
    rr = _r.Random(4); order = AFRICA[:]; rr.shuffle(order)
    m = PaperMap([(0, 18, 3, 2.75, 0, 0), (dur, 18, 3, 2.9, 0, 0)], dur, focus=[(n, GOLD, 0.4 + 2.2*i/len(order)) for i, n in enumerate(order)], rivers=0,
                 kicker='Applications came from', title='Every African country', header='TL')
    return m
def pm_refineries(dur, offs):
    m = PaperMap([(0, 6.2, 7.6, 6.1, 0, 0), (dur, 5.8, 7.4, 6.45, 12, 0)], dur, focus=[('Nigeria', (232, 220, 196))], lift=99, rivers=4, kicker='Nigeria', title='Who refines the fuel?')
    return m.add(Dot(4.82, 7.03, 0.4, 'Port Harcourt (state)', (40, 36, 30), 'R', 26, big=True), Dot(5.52, 5.75, 0.8, 'Warri (state)', (40, 36, 30), 'L', 26, big=True),
                 Dot(10.52, 7.44, 1.2, 'Kaduna (state)', (40, 36, 30), 'R', 26, big=True), PinDrop(6.46, 4.0, dur*0.55, 'Dangote (private)', RED),
                 Ring(6.46, 4.0, 60, dur*0.7, RED))
def m_lamu(dur, offs):
    m = Map([(0, 40.5, -1.5, 6.5, 0, 0), (dur, 40.85, -2.25, 10.6, 30, 0)], dur, kicker='Lamu, Kenya', title='Planned: a second Dangote refinery', rivers=0)
    m.clouds = True
    return m.add(PinDrop(-2.27, 40.90, dur*0.45, '700,000 b/d planned', GOLD), Badge(-1.95, 41.25, at(offs, 1, 0.2), 'Kenya: no commercial oil production', RED, 30))

# ---------------- plan ----------------
CO = dict(coming=True)
BLOOM = [('Dangote refinery (at offer price)', '$48BN', 1.0, GOLD, 0), ('Gold Fields', '$30BN', 30/48, MUTED, 0), ('Capitec', '$30BN', 30/48, MUTED, 0), ('FirstRand', '$29BN', 29/48, MUTED, 0), ('Naspers', '$28BN', 28/48, MUTED, 0)]
PLAN = {
'S00': [(0, C(L('₦629', 'one share, closing price, 1 December 2026'), ('impact_soft',), **CO)),
        (1, F('NGX_47BN', 24.0, lower=('Nigerian Exchange', 'Lagos'), coming=True)),
        (2, C(ipo_to_close, **CO)),
        (3, C(bars_t("AFRICA'S BIGGEST LISTED COMPANIES · MARKET VALUE", BLOOM, note='Source: Bloomberg, as of 24 Nov 2026'), **CO)),
        (4, C(g_applicants, **CO)),
        (5, C(L('80%+', 'still controlled by Aliko Dangote'), **CO)),
        (6, F('REF_TRIP', 17, coming=True, flash=True)),
        (7, F('REF_2021', 20, coming=True)),
        (8, F('REF_CRUDE', 0.5, frame='FIRST CRUDE DELIVERY', coming=True)),
        (9, C(g_texas, **CO))],
'TITLE': [(0, C(title_sting, ('riser', 'impact')))],
'S01': [(0, M(m_lekki)),
        (2, F('REF_TRIP', 24, lower=('Single-train refinery', 'One giant processing line'))),
        (3, F('REF_2021', 48, tag='CONSTRUCTION, 2021', status=('COST: ≈ $20 BILLION', GOLD))),
        (4, F('REF_TRIP', 66)),
        (5, F('NGX_DEC1', 92.5, flash=True))],
'CH1': [(0, C(lambda d, o: chapter(1, 'The frenzy', d), ('whoosh', 'impact_soft')))],
'S02': [(0, F('NGX_47BN', 101.5, frame='NEWS FOOTAGE')),
        (1, C(L('₦525', 'per share · about 39 US cents', circle=False))),
        (2, F('NGX_47BN', 125, status=('MINIMUM ORDER: 10 SHARES ≈ $4', GOLD))),
        (3, F('NGX_47BN', 31)),
        (4, M(pm_africa_all)),
        (5, C(bars_t('SHARES', [('Investors asked for', '11BN', 1.0, GOLD, 0), ('On offer', '4.1BN', 4.1/11, MUTED, 1)]))),
        (7, F('NGX_47BN', 36)),
        (8, C(punch('IT MADE MORE.', NAVY, GOLD), ('impact_soft',))),
        (9, C(bars_t('THE UPSIZED OFFER', [('Original offer', '4.1BN', 4.1/5.33, MUTED, 0), ('After upsizing (+30%)', '5.33BN', 1.0, GOLD, 0)], note='About $2.06 billion raised'))),
        (10, F('REF_TRIP', 15, status=("AFRICA'S BIGGEST IPO", GOLD))),
        (11, F('NGX_47BN', 95.5, flash=True)),
        (12, C(pricechart)),
        (13, C(L('$58BN', 'value at the close · up 19.8%', GREEN, circle=False))),
        (14, C(L('80%+', 'controlled by Aliko Dangote'))),
        (16, C(donut('WHO OWNS THE REFINERY AFTER THE IPO', [('Aliko Dangote: more than 80%', 0.835, GOLD), ('IPO buyers: about 4%', 0.0425, CYAN), ('NNPC and others', 0.1225, MUTED)], '80%+',
                     sub='Approximate. Dangote held 87.27% before the IPO; new shares diluted that.'))),
        (18, F('REF_JETTY', 1.0)),
        (19, C(bars_t('INVESTORS', [('Dangote hoped for', '10M', 1.0, MUTED, 0), ('He got', '3.69M', 0.369, GOLD, 1)]))),
        (21, F('FUEL_PINCH', 133, status=('10 SHARES ≈ 1/10 OF A MINIMUM MONTHLY WAGE (DW)', ORANGE))),
        (22, FX('REF_TRIP', 30, lambda c, t, o: subscribe_extra(c, t, 0.4)))],
'CH2': [(0, C(lambda d, o: chapter(2, 'Money machine, or lucky year?', d), ('whoosh', 'impact_soft')))],
'S03': [(0, C(K('THE QUESTION', 'Money machine, or lucky year?'))),
        (2, F('REF_TRIP', 35)),
        (3, C(lambda d, o: profitchart(d, o, 1))),
        (5, F('REF_2021', 30, flash=True)),
        (6, C(lambda d, o: profitchart(d, o, 2), ())),
        (8, C(bars_t('TOTAL DEBT, US$', [('End of 2025', '$6.2BN', 1.0, RED, 0), ('June 2026', '$5.7BN', 5.7/6.2, ORANGE, 0)]))),
        (9, C(L('$1.5BN', 'interim dividend declared (₦2.05 trillion)', GOLD, circle=False))),
        (10, C(bars_t('DIVIDENDS, ₦ TRILLION', [('Dangote refinery: interim dividend', '₦2.05TN', 1.0, GOLD, 0), ('All Nigerian banks: full year 2025', '₦1.27TN', 1.27/2.05, MUTED, 0)]))),
        (11, C(punch('THE LUCKY YEAR', NAVY, WHITE), ('impact_soft',))),
        (12, M(m_gulf)),
        (14, F('REF_CRUDE', 26, frame=False)),
        (15, F('REF_2021', 75)),
        (16, F('REF_TRIP', 54)),
        (17, F('REF_CRUDE', 2.5, frame='FIRST CRUDE DELIVERY'))],
'CH3': [(0, C(lambda d, o: chapter(3, 'Oil from Texas', d), ('whoosh', 'impact')))],
'S04': [(0, M(pm_nigeria)),
        (2, M(m_refinery)),
        (3, F('REF_CRUDE', 14, frame=False)),
        (4, C(L('30–40%', 'of its crude is imported', RED, 'according to CEO David Bird'))),
        (5, C(g_texas)),
        (6, M(m_atlantic)),
        (7, F('FUEL_PINCH', 31, frame='NEWS FOOTAGE', speed=0.7)),
        (8, C(lambda d, o: headline('Reuters', '26 August 2026', "As Nigeria's Dangote refinery nears record IPO, investors focus on oil supply costs", 'oil supply costs', d, 'Much of NNPC’s crude is tied to oil-backed loans and pre-export deals'))),
        (9, F('NGX_47BN', 161)),
        (10, C(lambda d, o: source('Alan Gelder, Wood Mackenzie, to Reuters', 'The main risk is the cost of importing these barrels.', 'August 2026', d, hl='cost of importing'), ('whoosh',))),
        (12, F('REF_TRIP', 21))],
'CH4': [(0, C(lambda d, o: chapter(4, 'The petrol paradox', d), ('whoosh', 'impact_soft')))],
'S05': [(0, F('FUEL_QUEUE', 12.5)),
        (2, F('REF_CRUDE', 20, frame=False)),
        (2.5, C(L('48M litres', 'of petrol a day · October 2026', GOLD, circle=False))),
        (3, C(donut('WHERE OCTOBER’S PETROL WENT', [('Exported: ~42%', 0.42, ORANGE), ('Nigeria: ~58%', 0.58, GREEN)], '42%', sub='Source: NMDPRA data via Nairametrics'))),
        (4, C(L('+47%', 'petrol imports, October 2026', RED))),
        (5, C(two_ups)),
        (8, C(K('TO BE FAIR', 'Imports have collapsed overall', '', GOLD, 110))),
        (8.4, C(bars_t('PETROL IMPORTS, BARRELS A DAY', [('2024', '400K', 1.0, RED, 0), ('2026', '83K', 83/400, GREEN, 0)], note='Estimate cited by Al Jazeera'))),
        (9, F('FUEL_PINCH', 44, status=('PUMP PRICE: ₦1,000+ A LITRE', RED))),
        (10, C(bars_t('PETROL, ₦ PER LITRE', [('Before subsidy removal', '₦185', 185/1000, MUTED, 0), ('Now', '₦1,000+', 1.0, RED, 0)]))),
        (11, F('REF_JETTY', 23)),
        (12, F('NGX_47BN', 29.5)),
        (13, F('FUEL_QUEUE', 28))],
'CH5': [(0, C(lambda d, o: chapter(5, 'The M-word', d), ('whoosh', 'impact_soft')))],
'S06': [(0, F('REF_TRIP', 27)),
        (1, C(punch('MONOPOLY'), ('stamp',))),
        (2, M(pm_refineries)),
        (3, F('REF_TRIP', 20)),
        (4, F('FUEL_PINCH', 27, frame='NEWS FOOTAGE', speed=0.6)),
        (5, C(L('30+', 'licensed refineries, says Dangote', circle=False))),
        (6, C(bars_t('NNPC STAKE IN THE REFINERY', [('Originally planned', '20%', 1.0, MUTED, 1), ('Today (about)', '6.6%', 6.6/20, RED, 2)]))),
        (9, C(lambda d, o: stamp('2026', 'REJECTED', "Dangote says he turned down NNPC's bid for a bigger stake", dur=d), ('stamp',)))],
'CH6': [(0, C(lambda d, o: chapter(6, 'The bet', d), ('whoosh', 'impact')))],
'S07': [(0, F('REF_TRIP', 44)),
        (1, C(bars_t('CRUDE CAPACITY, BARRELS A DAY', [('Today', '650K', 650/1400, GOLD, 0), ('Planned by 2029', '1.4M', 1.0, GREEN, 0)], note='Expansion cost: $14.3 billion'))),
        (2, C(g_jamnagar)),
        (3, M(m_lamu)),
        (5, F('NGX_47BN', 167)),
        (7, C(punch('NOT CONTROL.', NAVY, WHITE), ('impact_soft',))),
        (9, C(punch('NOT CHEAPER PETROL.', NAVY, WHITE), ('impact_soft',))),
        (10, F('FUEL_QUEUE', 33)),
        (11, F('REF_TRIP', 33)),
        (12, C(bets)),
        (15, F('REF_2021', 80)),
        (16, C(K('', 'What goes up with a war can come down with a ceasefire.', '', GOLD, 84))),
        (18, C(question)),
        (21, C(endscreen))],
}
SEQ = ['S00', 'TITLE', 'S01', 'CH1', 'S02', 'CH2', 'S03', 'CH3', 'S04', 'CH4', 'S05', 'CH5', 'S06', 'CH6', 'S07']
SILENT = {'TITLE': 3.2, 'CH1': 2.4, 'CH2': 2.4, 'CH3': 2.4, 'CH4': 2.4, 'CH5': 2.4, 'CH6': 2.4}
