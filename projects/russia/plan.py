# Russia in the Sahel shot plan (16:9). New this episode: stamped X / flag map markers, pulse strikes,
# a leaked-dossier card with redaction reveals, a year "rewind" counter, a scorecard verdict.
import sys, os
BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(BASE, '..', 'apw'))
from fx import *
from fx import _alpha
from foot import Foot, Over, overlays
S = os.path.join(BASE, 'src') + '/'

SRC = {  # (x0, y0, w) crops remove logos, tickers, lower thirds, burned captions
    'APRIL':   ((0.03, 0.03, 0.92), 'Footage: FLA video via social media'),
    'AC_REL':  ((0.22, 0.05, 0.56), 'Footage: released by Russia’s Africa Corps'),
    'MERCS':   ((0.04, 0.04, 0.82), 'Footage: France 24'),
    'MERCS_V': ((0.34, 0.22, 0.32), 'Footage: Africa Corps via Telegram / France 24'),
    'FUEL':    ((0.04, 0.05, 0.82), 'Footage: France 24'),
    'F24K':    ((0.04, 0.0, 0.70), 'Footage: France 24 (November 2023)'),
    'KOCT':    ((0.0, 0.16, 0.84), 'Footage: Africanews'),
    'KTOWN':   ((0.27, 0.12, 0.64), 'Footage: ORTM (Mali state TV)'),
    'MOD':     ((0.10, 0.02, 0.72), 'Footage: Russian MoD images via WION'),
}
FILE = {'APRIL': 'RU_APRIL', 'AC_REL': 'RU_APRIL', 'MERCS': 'RU_F24_MERCS', 'MERCS_V': 'RU_F24_MERCS', 'FUEL': 'RU_F24_FUEL',
        'F24K': 'RU_F24_KIDAL', 'KOCT': 'RU_KIDAL_OCT', 'KTOWN': 'RU_KIDAL_TOWN', 'MOD': 'RU_MOD'}
def F(key, ss, **kw):
    crop, credit = SRC[key]
    def f(dur, offs): return Foot(S + FILE[key] + '.mp4', ss, dur, crop=crop, credit=credit, **kw), ([(0, 'whoosh')] if kw.get('flash') else [])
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

ANTON = '/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
def L(value, caption, color=GOLD, sub='', circle=True): return lambda d, o: lookat(value, caption, d, color, sub, circle)
def K(k, s, sub='', color=GOLD, size=120): return lambda d, o: kinetic(k, s, sub, color, d, size)
def bars_t(k, rows, note=''):
    def mk(dur, offs): return bars(k, [(l, v, f, col, at(offs, si, 0.1)) for l, v, f, col, si in rows], dur, note)
    return mk
def punch(word, bg=RED, color=WHITE):
    def mk(dur, offs):
        def d(c, t):
            c.clear(skia.Color4f(bg[0]/255, bg[1]/255, bg[2]/255, 1)); c.drawImage(grain(W, H, 20), 0, 0, skia.SamplingOptions(), _alpha(0.3))
            f = skia.Font(skia.Typeface.MakeFromFile(ANTON), 300); wd = f.measureText(word); sc = min(1, (W - 2*SAFE_X)/wd)
            u = eback(prog(t, 0, 0.3), 1.8); z = sc*(0.75 + 0.25*u + 0.03*t)
            c.save(); c.translate(W/2, H/2); c.scale(z, z); c.drawString(word, -wd/2, 105, f, paint(color, 1)); c.restore()
        return Card(dur, d)
    return mk

# ---------------- new cards ----------------
def rewind(y0, y1, label):
    """year counter that spins backwards with tape-rewind lines"""
    def mk(dur, offs):
        def d(c, t):
            u = ease(prog(t, 0.15, min(1.2, dur*0.5))); yr = round(y0 + (y1 - y0)*u)
            for k in range(14):
                yy = (k*97 + t*1400*(1 - u)) % H; c.drawRect(skia.Rect.MakeXYWH(0, yy, W, 2), paint(WHITE, 0.08*(1 - u)))
            f = skia.Font(skia.Typeface.MakeFromFile(ANTON), 330); s = str(yr); wd = f.measureText(s)
            jit = (1 - u)*6*math.sin(t*90)
            c.drawString(s, W/2 - wd/2 + jit, H/2 + 120, f, paint(GOLD if u >= 1 else WHITE, 1))
            if u < 1:
                p = skia.Path(); x, y = SAFE_X + 40, SAFE_Y + 40
                for dx in (0, 34): p.moveTo(x + dx + 30, y); p.lineTo(x + dx, y + 22); p.lineTo(x + dx + 30, y + 44); p.close()
                c.drawPath(p, paint(WHITE, 0.9 if (t*3) % 1 < 0.6 else 0.3))
            rise(c, label, W/2, H/2 + 230, 40, MUTED, t, min(1.3, dur*0.55), 'SemiBold', align='c')
        return Card(dur, d)
    return mk
def enemies(dur, offs):
    rows = [('FLA', 'Azawad Liberation Front', 'Tuareg separatists who want an independent north', CYAN, 1),
            ('JNIM', 'Jama’at Nusrat al-Islam wal-Muslimin', 'al-Qaeda’s affiliate in the Sahel', RED, 2)]
    def d(c, t):
        kicker(c, '25 APRIL 2026 · TWO ENEMIES, ONE DAY', W/2, 250, t, 0.05, GOLD, 'c')
        cw, ch = 700, 460; gap = 80; x0 = (W - 2*cw - gap)/2
        for i, (ab, name, desc, col, si) in enumerate(rows):
            t0 = at(offs, si, -0.1) if len(offs) > si else 0.3 + 0.5*i
            u = eback(prog(t, t0, 0.45), 1.3); a = clamp(prog(t, t0, 0.2))
            if a <= 0: continue
            x = x0 + i*(cw + gap); y = 330 + 60*(1 - u)
            r = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, cw, ch), 18, 18)
            c.drawRRect(r, paint((0, 0, 0), 0.5*a, blur=20)); c.drawRRect(r, paint(NAVY, 0.95*a)); c.drawRRect(r, paint(col, a, stroke=4))
            text(c, ab, x + 50, y + 170, 140, col, a, 'Black', safe=False, shadow=False)
            text(c, name, x + 50, y + 250, 34, WHITE, a, 'ExtraBold', safe=False, shadow=False, maxw=cw - 100)
            for j, ln in enumerate(wrap(desc, 34, 'SemiBold', cw - 100)): text(c, ln, x + 50, y + 320 + j*46, 34, MUTED, a, 'SemiBold', safe=False, shadow=False)
        a = eout(prog(t, at(offs, 2, 0.3) if len(offs) > 2 else 1.4, 0.4))
        if a > 0: text(c, 'Rivals with different goals, attacking at the same time', W/2, H - SAFE_Y - 50, 30, GOLD, a, 'SemiBold', align='c')
    return Card(dur, d)
def dossier(dur, offs):
    """leaked file: rows of redacted entries, then the three figures un-redact as the narration reaches them"""
    rows = [('Russian fighters dead in Mali, 2023–2026', '349', 1), ('Killed in the April 2026 offensive', '43', 2), ('Share of the force (investigator’s estimate)', '10%+', 3)]
    def d(c, t):
        c.clear(skia.Color4f(0.05, 0.06, 0.08, 1))
        a = eout(prog(t, 0.0, 0.4)); z = 1.0 + 0.04*ease(t/dur)
        c.save(); c.translate(W/2, H/2 + 30*(1 - a)); c.rotate(-1.5 + 0.6*t/dur); c.scale(z, z); c.translate(-W/2, -H/2)
        r = skia.Rect.MakeXYWH(300, 110, W - 600, 880)
        c.drawRect(r.makeOffset(12, 18), paint((0, 0, 0), 0.6*a, blur=26)); c.drawRect(r, paint(PAPER, a))
        c.drawImage(grain(int(r.width()), int(r.height()), 22), r.x(), r.y(), skia.SamplingOptions(), _alpha(0.35*a))
        text(c, 'LEAKED RECORDS · RUSSIAN DEATHS IN MALI', 380, 200, 30, (130, 30, 30), a, 'ExtraBold', 0.14, safe=False, shadow=False)
        text(c, 'Tally: The Guardian · records obtained by hackers', 380, 246, 24, (90, 90, 96), a, 'SemiBold', safe=False, shadow=False)
        c.drawLine(380, 275, W - 380, 275, paint(INK, 0.5*a, stroke=2))
        rng = np.random.default_rng(4)
        for k in range(7):   # filler lines, permanently redacted
            y = 320 + k*34; w1 = 200 + rng.random()*700
            c.drawRect(skia.Rect.MakeXYWH(380, y, w1, 18), paint(INK, 0.85*a))
        for i, (lab, val, si) in enumerate(rows):
            y = 600 + i*118; t0 = at(offs, si, 0.1) if len(offs) > si else 0.6 + 0.8*i
            u = eout(prog(t, t0, 0.5))
            text(c, lab, 380, y, 34, INK, a, 'SemiBold', safe=False, shadow=False)
            vw = tw(val, 80, 'Black'); vx = W - 380 - vw
            text(c, val, vx, y + 14, 80, (180, 20, 20), u, 'Black', safe=False, shadow=False)
            bw = (vw + 30)*(1 - u)          # black bar slides away to reveal the number
            if bw > 1: c.drawRect(skia.Rect.MakeXYWH(vx - 15 + (vw + 30)*u, y - 60, bw, 86), paint(INK, a))
        u = prog(t, at(offs, 3, 0.8) if len(offs) > 3 else dur - 1.2, 0.22)
        if u > 0:
            sc = 1.8 - 0.8*eout(u); aa = clamp(u*1.6); c.save(); c.translate(W - 560, 200); c.rotate(10); c.scale(sc, sc)
            rr = skia.Rect.MakeXYWH(-190, -60, 380, 110); c.drawRect(rr, paint(RED, 0.9*aa, stroke=8))
            text(c, 'NOT PUBLISHED', 0, 22, 54, RED, aa, 'Black', 0.08, align='c', safe=False, shadow=False); c.restore()
        c.restore()
    return Card(dur, d)
def scorecard(dur, offs):
    rows = [('Controlling territory', 'LOSING', RED, 0), ('Keeping friendly governments in power', 'WINNING', GREEN, 1)]
    def d(c, t):
        kicker(c, 'IS RUSSIA LOSING AFRICA?', SAFE_X + 80, 300, t)
        for i, (lab, verdict, col, si) in enumerate(rows):
            t0 = at(offs, si, 0.2); a = eout(prog(t, t0, 0.35)); y = 470 + i*190
            if a <= 0: continue
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(SAFE_X + 80, y - 90, W - 2*SAFE_X - 160, 150), 14, 14), paint(NAVY, 0.9*a))
            text(c, 'If winning means', SAFE_X + 130, y - 30, 28, MUTED, a, 'SemiBold')
            text(c, lab, SAFE_X + 130, y + 26, 50, WHITE, a, 'Black', maxw=1050)
            u = prog(t, t0 + 0.5, 0.22)
            if u > 0:
                sc = 1.7 - 0.7*eout(u); aa = clamp(u*1.6); c.save(); c.translate(W - SAFE_X - 300, y - 15); c.rotate(-7); c.scale(sc, sc)
                w_ = tw(verdict, 64, 'Black', 0.1) + 60; c.drawRect(skia.Rect.MakeXYWH(-w_/2, -55, w_, 100), paint(col, 0.15*aa)); c.drawRect(skia.Rect.MakeXYWH(-w_/2, -55, w_, 100), paint(col, aa, stroke=7))
                text(c, verdict, 0, 22, 64, col, aa, 'Black', 0.1, align='c', safe=False, shadow=False); c.restore()
    return Card(dur, d)
def estimates(dur, offs):
    rows = [('One estimate', '1,700–2,000', 'Russians across Mali, Burkina Faso and Niger', CYAN, 0.3), ('French sources', '≈2,500', 'Russians in Mali alone', ORANGE, 1.0)]
    def d(c, t):
        kicker(c, 'HOW MANY RUSSIANS? THE NUMBERS DISAGREE', W/2, 280, t, 0.05, GOLD, 'c')
        for i, (who, val, sub, col, t0) in enumerate(rows):
            x = W/2 + (-1 if i == 0 else 1)*420; a = eout(prog(t, t0, 0.4))
            text(c, who.upper(), x, 430, 34, col, a, 'ExtraBold', 0.1, align='c')
            pop(c, val, x, 600, fit(val, 140, 'Black', 760), WHITE, t, t0 + 0.1, align='c')
            for j, ln in enumerate(wrap(sub, 32, 'SemiBold', 680)): rise(c, ln, x, 690 + j*42, 32, MUTED, t, t0 + 0.4, 'SemiBold', align='c')
        a = eout(prog(t, 0.6, 0.4)); c.drawRect(skia.Rect.MakeXYWH(W/2 - 1.5, 380, 3, 420*a), paint(GOLD, 0.5))
    return Card(dur, d)
def title_sting(dur, offs):
    def d(c, t):
        a = eout(prog(t, 0.15, 0.5)); text(c, 'AN AFRICA POWER WATCH INVESTIGATION', W/2, 390, 26, GOLD, a, 'ExtraBold', 0.3, align='c')
        u = eout(prog(t, 0.3, 0.6)); c.drawRect(skia.Rect.MakeXYWH(W/2 - 380*u, 430, 760*u, 4), paint(GOLD, u))
        pop(c, 'IS RUSSIA LOSING AFRICA?', W/2, 560, 104, WHITE, t, 0.45, align='c')
        pop(c, 'INSIDE THE SAHEL WAR', W/2, 680, 76, GOLD, t, 0.75, align='c')
    return Card(dur, d)
def question(dur, offs):
    def d(c, t):
        pop(c, 'Is Russia winning', W/2, 470, 96, WHITE, t, 0.15, align='c')
        pop(c, 'or losing in Africa?', W/2, 590, 96, GOLD, t, 0.45, align='c')
        a = clamp(prog(t, 0.8, 0.3))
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
        text(c, 'Dangote Went Public', SAFE_X + 80 + bw/2, 370 + bh/2 + 18, 46, WHITE, a, 'Black', align='c', safe=False)
        text(c, 'NEXT: SUDAN’S GOLD WAR', W - SAFE_X - 80, 540, 40, GOLD, a, 'Black', 0.08, align='r')
        text(c, 'AFRICA POWER WATCH', W - SAFE_X - 80, 620, 54, WHITE, a, 'Black', 0.1, align='r')
        text(c, 'Subscribe for the next investigation', W - SAFE_X - 80, 680, 32, MUTED, a, 'SemiBold', align='r')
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
    def f(dur, offs): return FootX(S + FILE[key] + '.mp4', ss, dur, crop=crop, credit=credit, extra=lambda c, t: extra(c, t, offs), **kw), [(0.4, 'pop')]
    f.kind = 'foot'; return f

# ---------------- map items ----------------
class XMark:
    """a town marker that gets a stamped red X (lost) or a green flag (retaken)"""
    z = 8
    def __init__(self, lat, lon, t, label, kind='x', sub=''):
        self.ll, self.t, self.s, self.kind, self.sub = (lat, lon), t, label, kind, sub
    def draw(self, m, c, t):
        x, y = m.P(self.ll[1], self.ll[0])
        c.drawCircle(x, y, 8, paint(WHITE, 0.9)); c.drawCircle(x, y, 11, paint(NAVY, 0.8, stroke=2))
        text(c, self.s.upper(), x + 22, y + 10, 28, WHITE, 0.95, 'ExtraBold', 0.08)
        if t < self.t: return
        u = prog(t, self.t, 0.2); sc = 2.2 - 1.2*eout(u); a = clamp(u*2)
        col = RED if self.kind == 'x' else GREEN
        c.save(); c.translate(x, y); c.scale(sc, sc)
        if self.kind == 'x':
            for s_ in (1, -1): c.drawLine(-26, -26*s_, 26, 26*s_, paint(col, a, stroke=11))
        else:
            c.drawLine(0, 0, 0, -70, paint(WHITE, a, stroke=4)); p = skia.Path(); p.moveTo(0, -70); p.lineTo(44, -58); p.lineTo(0, -46); p.close(); c.drawPath(p, paint(col, a))
        c.restore()
        if 0 < t - self.t < 0.25: c.drawCircle(x, y, 40 + 200*(t - self.t), paint(col, 0.5*(1 - (t - self.t)/0.25), stroke=4))
        if self.sub: text(c, self.sub, x + 22, y + 44, 22, col, eout(prog(t, self.t + 0.2, 0.3)), 'ExtraBold', 0.06)
class Pulse:
    """attack marker: red flash + expanding rings"""
    z = 6
    def __init__(self, lat, lon, t, label='', color=RED, side='R'):
        self.ll, self.t, self.s, self.c, self.side = (lat, lon), t, label, color, side
    def draw(self, m, c, t):
        if t < self.t: return
        x, y = m.P(self.ll[1], self.ll[0]); u = prog(t, self.t, 0.25)
        for k in range(3):
            ph = ((t - self.t)/1.2 + k/3) % 1
            c.drawCircle(x, y, 8 + ph*70, paint(self.c, 0.6*(1 - ph), stroke=3))
        c.drawCircle(x, y, 22*eback(u), paint(self.c, 0.35, blur=12)); c.drawCircle(x, y, 9, paint(self.c, 1))
        if self.s:
            a = eout(prog(t, self.t + 0.1, 0.3)); wd = tw(self.s.upper(), 26, 'ExtraBold', 0.08)
            lx = x + 24 if self.side == 'R' else x - 24 - wd
            text(c, self.s.upper(), lx, y + 9, 26, WHITE, a, 'ExtraBold', 0.08)

# ---------------- maps ----------------
KIDAL = (18.44, 1.41); TESSALIT = (20.20, 1.01); AGUELHOK = (19.46, 0.86); GAO = (16.27, -0.04); KATI = (12.74, -8.07); BAMAKO = (12.64, -8.00)
TINZA = (19.96, 2.92); NIAMEY = (13.51, 2.11); OUAGA = (12.37, -1.52); MOSCOW = (55.75, 37.62); SEVARE = (14.53, -4.10); ANEFIS = (18.05, 0.60)
DAKAR = (14.69, -17.44); ABIDJAN = (5.32, -4.02); CONAKRY = (9.64, -13.58); KAYES = (14.45, -11.44); SIKASSO = (11.32, -5.67)
def m_attack_cold(dur, offs):
    m = Map([(0, -3.0, 16.0, 5.0, 0, 0), (dur, -3.5, 15.5, 5.35, 20, 0)], dur, kicker='25 April 2026', title='Attacks across Mali', header='TR', focus=[('Mali', RED)], dim=0.4, rivers=0, hud=False)
    return m.add(Pulse(*KIDAL, 0.2, 'Kidal'), Pulse(*GAO, 0.5, 'Gao'), Pulse(*SEVARE, 0.8, 'Sévaré'), Pulse(*KATI, 1.1, 'Kati', side='L'))
def m_withdraw(dur, offs, t0s=None, title='Russian forces pulled out', header='TL'):
    t0s = t0s or [0.4, 0.4 + dur*0.25, 0.4 + dur*0.5]
    m = Map([(0, 1.1, 19.3, 7.2, 0, 0), (dur, 1.15, 19.35, 7.6, 25, 0)], dur, kicker='Northern Mali · April–May 2026', title=title, rivers=0, header=header)
    m.clouds = True
    return m.add(XMark(*KIDAL, t0s[0], 'Kidal', 'x', '26 APRIL'), XMark(*TESSALIT, t0s[1], 'Tessalit', 'x', '1 MAY'), XMark(*AGUELHOK, t0s[2], 'Aguelhok', 'x', 'MAY'))
def m_kidal2023(dur, offs):
    m = Map([(0, 0.4, 17.3, 6.0, 0, 0), (dur, 1.0, 18.0, 6.8, 25, 0)], dur, kicker='November 2023', title='Malian troops and Wagner take Kidal', rivers=0)
    m.clouds = True
    return m.add(Dot(*GAO, 0.2, 'Gao', WHITE, 'L', big=True), Route([GAO, (16.9, 0.3), ANEFIS, KIDAL], 0.4, dur*0.7, GOLD, 6, arrow=True), XMark(*KIDAL, dur*0.72, 'Kidal', 'flag', 'RETAKEN'))
def m_tinza(dur, offs):
    m = Map([(0, 1.6, 19.0, 6.0, 0, 0), (dur, 2.7, 19.9, 7.2, 25, 0)], dur, kicker='July 2024', title='Ambush at Tinzaouaten', rivers=0)
    m.clouds = True
    return m.add(Dot(*KIDAL, 0.2, 'Kidal', WHITE, 'L', big=True), Pulse(*TINZA, dur*0.4, 'Tinzaouaten'), Badge(20.6, 2.2, dur*0.6, 'Algerian border', MUTED, 26))
def m_offensive(dur, offs):
    m = Map([(0, -2.0, 17.5, 4.9, 0, 0), (dur, -5.5, 14.0, 5.6, 25, 0)], dur, kicker='25 April 2026', title='From the desert to the capital’s doorstep', focus=[('Mali', RED)], dim=0.4, rivers=0, hud=False)
    return m.add(Pulse(*KIDAL, 0.2, 'Kidal'), Pulse(*GAO, 0.5, 'Gao'), Pulse(*SEVARE, 0.9, 'Sévaré'), Dot(*BAMAKO, 0.3, 'Bamako', WHITE, 'R', big=True), Pulse(*KATI, dur*0.55, 'Kati', side='L'))
def m_gao(dur, offs):
    m = Map([(0, -0.6, 16.0, 6.2, 0, 0), (dur, -0.1, 16.3, 7.0, 25, 0)], dur, kicker='July 2026', title='Ambush near Gao', rivers=0)
    m.clouds = True
    return m.add(Pulse(*GAO, 0.4, 'Gao'), Badge(15.6, -0.05, dur*0.45, '50+ soldiers killed', RED, 32))
def m_blockade(dur, offs):
    m = PaperMap([(0, -10.5, 11.5, 5.7, 0, 0), (dur, -10.0, 11.8, 6.0, 12, 0)], dur, focus=[('Mali', (214, 196, 160))], lift=99, rivers=0, kicker='Mali is landlocked', title='Fuel comes by road',
                 labels_serif=[('Senegal', -14.8, 14.3, 28, 0.3), ('Guinea', -11.0, 10.4, 28, 0.3), ('Ivory Coast', -5.6, 7.6, 28, 0.3), ('Atlantic Ocean', -16.5, 9.5, 28, 0.3)])
    m.add(Dot(*BAMAKO, 0.2, 'Bamako', (40, 36, 30), 'R', 28, big=True), Dot(*DAKAR, 0.3, 'Dakar', (40, 36, 30), 'L', 24), Dot(*ABIDJAN, 0.3, 'Abidjan', (40, 36, 30), 'R', 24), Dot(*CONAKRY, 0.3, 'Conakry', (40, 36, 30), 'L', 24))
    m.add(Route([DAKAR, (14.0, -14.5), KAYES, BAMAKO], 0.4, 1.6, (40, 36, 30), 5, dashed=True), Route([ABIDJAN, (8.0, -5.2), SIKASSO, BAMAKO], 0.5, 1.7, (40, 36, 30), 5, dashed=True),
          Route([CONAKRY, (10.5, -10.5), BAMAKO], 0.6, 1.8, (40, 36, 30), 5, dashed=True))
    return m.add(Pulse(14.2, -10.2, dur*0.5, '', RED), Pulse(11.8, -6.4, dur*0.5 + 0.3, '', RED), Pulse(13.2, -9.3, dur*0.5 + 0.6, '', RED), Badge(15.6, -6.0, dur*0.6, '300+ tankers burned', RED, 32))
def m_bamako(dur, offs):
    m = Map([(0, -8.0, 12.62, 9.5, 0, 0), (dur, -7.96, 12.55, 11.5, 30, 0)], dur, kicker='Bamako, Mali', title='A gold refinery, built with Russia', rivers=0)
    m.clouds = True
    return m.add(Dot(*BAMAKO, 0.2, 'Bamako', WHITE, 'L', big=True), PinDrop(12.54, -7.95, dur*0.4, 'Near the airport', GOLD, 'Refinery site (approximate)'))
def pm_aes(dur, offs, t_bf=None, t_ne=None, title='Russia’s footprint spreads'):
    t_bf = t_bf if t_bf is not None else dur*0.35; t_ne = t_ne if t_ne is not None else dur*0.55
    m = PaperMap([(0, -1.0, 15.5, 4.6, 0, 0), (dur, 0.5, 15.0, 4.85, 10, 0)], dur, focus=[('Mali', (214, 48, 49), 0.3), ('Burkina Faso', (214, 48, 49), t_bf), ('Niger', (214, 48, 49), t_ne)], rivers=3,
                 kicker='The Sahel', title=title, labels_serif=[('Algeria', 1.5, 26.0, 30, 0.3), ('Nigeria', 8.0, 9.5, 30, 0.3), ('Chad', 18.5, 15.5, 30, 0.3)])
    return m.add(Dot(*BAMAKO, 0.5, 'Bamako', (40, 36, 30), 'L', 24), Dot(*OUAGA, t_bf + 0.3, 'Ouagadougou', (40, 36, 30), 'L', 24), Dot(*NIAMEY, t_ne + 0.3, 'Niamey', (40, 36, 30), 'R', 24))
def pm_aes_bloc(dur, offs):
    m = pm_aes(dur, offs, 0.3, 0.3, 'Alliance of Sahel States')
    return m.add(Badge(19.5, -1.0, dur*0.45, 'French troops: out', GOLD, 32))
def pm_niger(dur, offs):
    m = PaperMap([(0, 6.0, 15.5, 5.0, 0, 0), (dur, 3.5, 14.0, 5.6, 12, 0)], dur, focus=[('Niger', (214, 48, 49))], lift=0.4, rivers=3, kicker='Late August 2026', title='Mutiny in Niamey',
                 labels_serif=[('Mali', -2.5, 17.5, 30, 0.3), ('Nigeria', 8.0, 10.0, 30, 0.3), ('Chad', 18.5, 15.5, 30, 0.3)])
    return m.add(Pulse(*NIAMEY, dur*0.45, 'Niamey', RED))
def g_moscow(dur, offs):
    return Globe([(0, 10, 25, 430), (dur, 15, 32, 500)], dur, focus=[('Mali', RED, 0.2), ('Russia', CYAN, dur*0.35)], arcs=[(BAMAKO, MOSCOW, dur*0.4, dur*0.45, GOLD)],
                 kicker='2021', title='Bamako turns to Moscow')
def g_three(dur, offs):
    return Globe([(0, 15, 28, 440), (dur, 10, 25, 500)], dur, focus=[('Mali', RED, 0.2), ('Burkina Faso', RED, 0.3), ('Niger', RED, 0.4), ('Russia', CYAN, 0.5)],
                 arcs=[(MOSCOW, BAMAKO, 0.7, 1.0, GOLD), (MOSCOW, OUAGA, 0.9, 1.0, GOLD), (MOSCOW, NIAMEY, 1.1, 1.0, GOLD)], kicker='Security partner', title='All three lean on Moscow')

# ---------------- plan ----------------
CO = dict(coming=True)
def ch(n, title, sfx=('whoosh', 'impact_soft')): return [(0, C(lambda d, o: chapter(n, title, d), sfx))]
PLAN = {
'S00': [(0, F('APRIL', 0.5, status=('KIDAL, NORTHERN MALI', RED), tag='FLA VIDEO', coming=True)),
        (1, F('MERCS_V', 1.0, frame='AFRICA CORPS VIDEO', coming=True)),
        (2, M(m_attack_cold, **CO)),
        (3, M(lambda d, o: m_withdraw(d, o, [0.3, 0.3 + d*0.22, 0.3 + d*0.44], header='TR'), **CO)),
        (4, F('KOCT', 28, status=('KIDAL · OCTOBER 2026', GREEN), coming=True, flash=True)),
        (5, C(punch('SO WHICH IS IT?', NAVY, WHITE), ('impact_soft',))),
        (6, C(K('', 'Losing Africa, or learning to win ugly?', '', GOLD, 110)))],
'TITLE': [(0, C(title_sting, ('riser', 'impact')))],
'CH1': ch(1, 'How Russia got in'),
'S01': [(0, C(rewind(2026, 2021, 'Mali · 2021'), ('riser',))),
        (1, F('MERCS', 48, status=('FRANCE: GONE BY 2022', MUTED))),
        (2, C(g_moscow)),
        (3, F('MERCS', 84.5, tag='WAGNER · ARCHIVE')),
        (4, C(L('$500–900M', 'paid by Mali for Russian support since 2022', GOLD, 'Estimate', circle=False))),
        (5, F('MERCS', 92)),
        (6, C(punch('A WIN.', NAVY, GOLD), ('impact_soft',))),
        (7, M(m_kidal2023)),
        (8, F('F24K', 73, tag='NOVEMBER 2023')),
        (9, F('F24K', 157)),
        (10, M(m_tinza)),
        (11, C(L('≈70', 'Russians killed at Tinzaouaten, July 2024', RED, 'Leaked records'))),
        (12, C(K('', 'The worst known Russian loss in Africa', 'until this year', RED, 100))),
        (13, F('MERCS', 28.5, status=('JUNE 2025: WAGNER → AFRICA CORPS', GOLD))),
        (14, C(L('≈2,000', 'Russians in Mali (estimate)', CYAN, circle=False)))],
'CH2': ch(2, 'The worst week', ('whoosh', 'impact')),
'S02': [(0, F('APRIL', 3.0, flash=True)),
        (1, C(enemies)),
        (4, M(m_offensive)),
        (5, C(lambda d, o: stamp('KATI', 'KILLED', 'Defence Minister Sadio Camara, the man who invited the Russians in', RED, d), ('stamp',))),
        (6, F('MOD', 120.5, tag='RUSSIAN MOD IMAGES', status=('HELICOPTER REPORTEDLY DOWNED NEAR GAO', ORANGE))),
        (7, C(L('6 : 1', 'outnumbered, says the Africa Corps', RED, circle=False))),
        (8, F('MERCS_V', 5.5, frame='AFRICA CORPS VIDEO · KIDAL')),
        (9, M(lambda d, o: m_withdraw(d, o, [-1, at(o, 0, 0.1), at(o, 1, 0.1)], 'Three towns in two weeks'))),
        (11, M(m_blockade)),
        (11.6, F('FUEL', 48.5, status=('ARMY ESCORTS FOR FUEL CONVOYS', GOLD))),
        (12, C(K('', 'What Moscow didn’t want anyone to see', '', RED, 100), ('impact_soft',))),
        (13, C(dossier, ('whoosh', 'click'))),
        (17, FX('KOCT', 40, lambda c, t, o: subscribe_extra(c, t, 0.4)))],
'CH3': ch(3, 'The comeback'),
'S03': [(0, C(punch('SO RUSSIA RAN.', NAVY, WHITE), ('impact_soft',))),
        (1, C(punch('RIGHT?', NAVY, GOLD), ())),
        (2, C(punch('NOT QUITE.', RED, WHITE), ('impact',))),
        (3, F('MOD', 124, tag='RUSSIAN MOD IMAGES')),
        (4, C(bars_t('AIR STRIKES IN MALI, PER WEEK', [('Before April', '≈7', 7/16, MUTED, 0), ('After April', '≈16', 1.0, RED, 0)], note='Analysis shared with Reuters'))),
        (5, C(L('60+', 'recorded deaths a week from air strikes', RED))),
        (6, C(K('LANCET DRONES', 'The same kamikaze drones Russia uses in Ukraine', '', ORANGE, 96))),
        (6.6, F('MOD', 128.5, tag='RUSSIAN MOD IMAGES')),
        (7, C(K('HUMAN RIGHTS WATCH', 'At least 8 civilians killed in one strike', 'Blamed on the Africa Corps', RED, 100))),
        (8, F('AC_REL', 106.5, tag='AFRICA CORPS VIDEO')),
        (9, M(m_gao)),
        (10, F('KTOWN', 561.5, frame='ORTM FOOTAGE · KIDAL', status=('6 OCTOBER 2026', GREEN))),
        (10.6, F('KOCT', 8.5)),
        (11, C(K('THE SEPARATISTS', '“A strategic withdrawal”', 'They blamed Russian air power', CYAN, 110))),
        (12, C(K('ONE ANALYST', 'Symbolic, not decisive.', '', GOLD, 120))),
        (13, M(pm_niger)),
        (14, C(K('RUSSIA’S AMBASSADOR TO NIGER', 'Mutineers “neutralised”, thanks to the Africa Corps', '', GOLD, 90)))],
'CH4': ch(4, 'What Moscow wants'),
'S04': [(0, F('MOD', 136.5, tag='RUSSIAN MOD IMAGES')),
        (1, C(punch('GOLD.', GOLD, NAVY), ('impact_soft',))),
        (2, M(m_bamako)),
        (3, C(lambda d, o: donut_card(d, o))),
        (5, C(L('200 t', 'of gold a year: designed capacity', GOLD, circle=False))),
        (6, C(punch('A BASE.', NAVY, WHITE), ('impact_soft',))),
        (7, M(pm_aes)),
        (8, M(pm_aes_bloc)),
        (9, C(g_three)),
        (10, C(estimates)),
        (11, F('KTOWN', 609.5, frame='ORTM FOOTAGE', status=('PRESTIGE', GOLD))),
        (12, C(K('', 'That last point is the key to this whole story.', '', GOLD, 96)))],
'CH5': ch(5, 'The verdict', ('whoosh', 'impact')),
'S05': [(0, C(K('THE VERDICT', 'Is Russia losing Africa?', '', GOLD, 120))),
        (1, C(scorecard)),
        (3, F('MOD', 144.5, tag='RUSSIAN MOD IMAGES')),
        (3.5, F('MERCS', 96.5)),
        (4, F('KOCT', 44.5)),
        (5, F('FUEL', 8.5)),
        (6, F('FUEL', 40.5)),
        (7, C(K('', 'What happens to a government that can only survive with foreign guns?', '', GOLD, 84))),
        (8, C(question)),
        (9, C(endscreen))],
}
def donut_card(dur, offs):
    slices = [('Mali: 62%', 0.62, GOLD), ('Yadran (Russia): 38%', 0.38, CYAN)]
    def d(c, t):
        kicker(c, 'WHO OWNS THE GOLD REFINERY', W/2, 260, t, 0.05, GOLD, 'c'); cx, cy, r = W/2 - 330, 600, 230; a0 = -90
        for i, (lab, fr, col) in enumerate(slices):
            u = eout(prog(t, at(offs, i, 0.1), 0.8)); sweep = 360*fr*u
            c.drawArc(skia.Rect.MakeXYWH(cx - r, cy - r, 2*r, 2*r), a0, sweep, False, paint(col, 1, stroke=90, cap=False)); a0 += 360*fr
            text(c, lab, W/2 + 60, 560 + i*110, 46, col, clamp(prog(t, at(offs, i, 0.3), 0.3)), 'ExtraBold')
        text(c, 'Up to 200 tonnes a year', W/2, H - SAFE_Y - 60, 28, MUTED, clamp(prog(t, 1.4, 0.4)), 'SemiBold', align='c')
    return Card(dur, d)
SEQ = ['S00', 'TITLE', 'CH1', 'S01', 'CH2', 'S02', 'CH3', 'S03', 'CH4', 'S04', 'CH5', 'S05']
SILENT = {'TITLE': 3.2, 'CH1': 2.4, 'CH2': 2.4, 'CH3': 2.4, 'CH4': 2.4, 'CH5': 2.4}
