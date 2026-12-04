# Bishoftu shot plan: every shot is tied to narration sentences. Factories take (dur, offs) -> drawable, sfx list.
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'apw'))
from apw import *
from foot import Foot, Over, overlays
BIS = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(BIS, 'src') + '/'

SRC = {  # crop (x0, y0, w) removes burned-in subtitles / lower thirds / watermarks; credit shown on screen
    'BIS_ET':   ((0.10, 0.0, 0.80), 'Render: Ethiopian Airlines / Zaha Hadid Architects'),
    'BIS_PMO':  ((0.04, 0.04, 0.92), 'Footage: Office of the Prime Minister of Ethiopia'),
    'BIS_SITE': ((0.04, 0.04, 0.92), 'Footage: Future City World'),
    'BOLE_EA':  ((0.04, 0.04, 0.92), 'Footage: Ethiopian Airlines'),
    'BOLE_WALK':((0.03, 0.03, 0.94), 'Footage: Cabin Insights'),
    'ET_RUNWAY':((0.15, 0.165, 0.70), 'Footage: Just Planes'),
    'DXB_7N':   ((0.13, 0.0, 0.74), 'Footage: 7NEWS Australia'),
}
def F(key, ss, **kw):
    crop, credit = SRC[key]
    if key == 'BIS_ET': kw.setdefault('tag', 'ARCHITECT RENDER')
    def f(dur, offs):
        return Foot(S + key + '.mp4', ss, dur, crop=crop, credit=credit, **kw), []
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

def at(offs, i, d=0.0):  # relative time of sentence i inside the shot
    return (offs[i] if i < len(offs) else offs[-1]) + d

# ---------------- custom cards ----------------
def pills_t(k, items, head=''):
    def mk(dur, offs):
        def d(c, t):
            kicker(c, k, SAFE_X + 60, 300, t)
            if head: rise(c, head, SAFE_X + 60, 400, 64, WHITE, t, 0.2, 'Black')
            y0 = 520 if head else 430
            for i, (s, col, si) in enumerate(items): pill(c, s, SAFE_X + 60, y0 + i*120, t, at(offs, si, 0.1), col, 44)
        return Card(dur, d)
    return mk
def stats2(k, a, b):
    """a/b: (label, value, sub, color, sentence_idx)"""
    def mk(dur, offs):
        def d(c, t):
            kicker(c, k, W/2, 300, t, 0.05, GOLD, 'c')
            for i, (lab, val, sub, col, si) in enumerate([a, b]):
                x = W/2 + (-1 if i == 0 else 1)*430; t0 = at(offs, si, 0.15); al = eout(prog(t, t0, 0.4))
                text(c, lab, x, 440, 34, col, al, 'ExtraBold', 0.12, align='c', maxw=760)
                u = prog(t, t0 + 0.1, 1.0); size = fit(val, 150, 'Black', 760)
                text(c, numstr(val, u), x, 610, size, WHITE, clamp(u*4), 'Black', align='c', maxw=760)
                for j, ln in enumerate(wrap(sub, 32, 'SemiBold', 700)): rise(c, ln, x, 690 + j*42, 32, MUTED, t, t0 + 0.5, 'SemiBold', align='c')
            al = eout(prog(t, 0.4, 0.4)); c.drawRect(skia.Rect.MakeXYWH(W/2 - 1.5, 390, 3, 400*al), paint(GOLD, 0.4))
        return Card(dur, d)
    return mk
def bars_t(k, rows, note=''):
    """rows: (label, value, frac, color, sentence_idx)"""
    def mk(dur, offs):
        return bars(k, [(l, v, f, col, at(offs, si, 0.1)) for l, v, f, col, si in rows], dur, note)
    return mk
def split_bar(dur, offs):
    def d(c, t):
        kicker(c, 'HOW PHASE ONE IS FUNDED', SAFE_X + 60, 330, t)
        x0, x1, y = SAFE_X + 60, W - SAFE_X - 60, 520; bw = x1 - x0; h = 120
        u1 = eout(prog(t, at(offs, 0, 0.4), 0.8)); u2 = eout(prog(t, at(offs, 1, 0.3), 0.9))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x0, y, bw, h), 10, 10), paint(WHITE, 0.06))
        c.drawRect(skia.Rect.MakeXYWH(x0, y, bw*0.3*u1, h), paint(GREEN, 0.9))
        c.drawRect(skia.Rect.MakeXYWH(x0 + bw*0.3, y, bw*0.7*u2, h), paint(RED, 0.85))
        text(c, numstr('30%', u1), x0 + 30, y + 84, 64, WHITE, u1, 'Black', safe=False, shadow=False)
        text(c, numstr('70%', u2), x0 + bw*0.3 + 30, y + 84, 64, WHITE, u2, 'Black', safe=False, shadow=False)
        rise(c, 'Ethiopian Airlines equity', x0, y + h + 70, 36, GREEN, t, at(offs, 0, 0.6), 'Bold')
        rise(c, 'Borrowed: ≈ $8.75 billion', x0 + bw*0.3 + 10, y + h + 70, 36, RED, t, at(offs, 1, 0.6), 'Bold')
        rise(c, 'Phase one budget: $12.5 billion', x0, y - 60, 30, MUTED, t, 0.3, 'SemiBold')
    return Card(dur, d)
def chain(dur, offs):
    boxes = [('Bishoftu project company', 'holds the airport debt', GOLD, 0), ('Ethiopian Airlines', 'owns the company', CYAN, 1), ('The Ethiopian state', 'owns the airline', RED, 1)]
    def d(c, t):
        kicker(c, 'WHO CARRIES THE RISK', W/2, 300, t, 0.05, GOLD, 'c')
        bw, bh, gap = 460, 170, 90; x0 = (W - 3*bw - 2*gap)/2; y = 430
        for i, (ti, sub, col, si) in enumerate(boxes):
            t0 = at(offs, si, 0.2 + (0.9 if i == 2 else 0)); a = eout(prog(t, t0, 0.45)); x = x0 + i*(bw + gap)
            c.save(); c.translate(0, 30*(1 - a))
            r = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, bw, bh), 14, 14); c.drawRRect(r, paint(NAVY, 0.9*a)); c.drawRRect(r, paint(col, a, stroke=3))
            text(c, ti, x + bw/2, y + 78, 36, WHITE, a, 'Black', align='c', maxw=bw - 40, safe=False)
            text(c, sub, x + bw/2, y + 126, 28, col, a, 'SemiBold', align='c', maxw=bw - 40, safe=False); c.restore()
            if i < 2:
                u = eout(prog(t, at(offs, boxes[i + 1][3], 0.0 + (0.7 if i == 1 else 0)), 0.5)); ax = x + bw + 12
                c.drawLine(ax, y + bh/2, ax + (gap - 24)*u, y + bh/2, paint(GOLD, u, stroke=5))
        if len(offs) > 2:
            pop(c, 'If traffic disappoints, someone pays.', W/2, 800, 58, GOLD, t, at(offs, 2, 0.1), 'Black', align='c')
    return Card(dur, d)
def title_sting(dur, offs):
    def d(c, t):
        a = eout(prog(t, 0.15, 0.5)); text(c, 'AN AFRICA POWER WATCH INVESTIGATION', W/2, 380, 26, GOLD, a, 'ExtraBold', 0.3, align='c')
        u = eout(prog(t, 0.3, 0.6)); c.drawRect(skia.Rect.MakeXYWH(W/2 - 380*u, 420, 760*u, 4), paint(GOLD, u))
        pop(c, "INSIDE ETHIOPIA'S", W/2, 540, 90, WHITE, t, 0.45, align='c')
        pop(c, '$12.5 BILLION MEGA AIRPORT', W/2, 660, 104, GOLD, t, 0.7, align='c')
        rise(c, 'Can Bishoftu beat Dubai?', W/2, 760, 42, WHITE, t, 1.2, 'SemiBold', align='c')
    return Card(dur, d)
def subscribe_extra(c, t, t0):
    u = eback(prog(t, t0, 0.5)); a = clamp(prog(t, t0, 0.2))
    if a <= 0: return
    w, h = 420, 96; x, y = W/2 - w/2, H/2 + 120
    c.save(); c.translate(W/2, y + h/2); c.scale(u, u); c.translate(-W/2, -(y + h/2))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), 14, 14), paint(RED, 0.95*a))
    text(c, 'SUBSCRIBE', W/2, y + 64, 48, WHITE, a, 'Black', 0.06, align='c', shadow=False); c.restore()
    text(c, 'Deep dives on Africa’s biggest projects', W/2, y - 30, 38, WHITE, a, 'Bold', align='c')
class FootX(Foot):
    def __init__(self, *a, extra=None, **k): super().__init__(*a, **k); self.extra = extra
    def draw(self, c, t):
        super().draw(c, t)
        if self.extra: self.extra(c, t)
def FX(key, ss, extra, **kw):
    crop, credit = SRC[key]
    def f(dur, offs): return FootX(S + key + '.mp4', ss, dur, crop=crop, credit=credit, extra=lambda c, t: extra(c, t, offs), **kw), [(at(offs, 0, 0.3), 'pop')]
    f.kind = 'foot'; return f
def endcard(dur, offs):
    def d(c, t):
        kicker(c, 'AFRICA POWER WATCH', W/2, 330, t, 0.05, GOLD, 'c')
        pop(c, 'Which megaproject next?', W/2, 480, 96, WHITE, t, 0.2, align='c')
        rise(c, 'Tell us in the comments', W/2, 570, 44, MUTED, t, 0.6, 'SemiBold', align='c')
        u = eback(prog(t, at(offs, 1, 0.2), 0.5)); a = clamp(prog(t, at(offs, 1, 0.2), 0.2))
        if a > 0:
            w, h = 460, 104; x, y = W/2 - w/2, 660
            c.save(); c.translate(W/2, y + h/2); c.scale(u, u); c.translate(-W/2, -(y + h/2))
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), 14, 14), paint(RED, 0.95*a))
            text(c, 'SUBSCRIBE', W/2, y + 70, 52, WHITE, a, 'Black', 0.06, align='c', shadow=False); c.restore()
    return Card(dur, d)
def seq(card_maker):   # sequential cards without black fades between them
    def mk(dur, offs):
        cd = card_maker(dur, offs); cd.nofade = True; return cd
    return mk
def chk(k, items, active, marks=None):
    return seq(lambda dur, offs: checklist(k, items, active, dur, marks))

# ---------------- maps ----------------
ADD = (8.98, 38.80); SITE = (8.75, 38.98); DXB = (25.253, 55.365); DWC = (24.896, 55.161)
def m_zoom(dur, offs):
    m = Map([(0, 38.9, 8.9, 4.2, 0, 0), (dur, 38.95, 8.85, 10.5, 35, -4)], dur, kicker='Oromia, Ethiopia', title='Bishoftu International Airport', focus=[('Ethiopia', GOLD)])
    return m.add(Dot(*ADD, 0.6, 'Addis Ababa', WHITE, 'L'), PinDrop(*SITE, dur*0.55, 'Bishoftu site', RED, sub='Abusera'), Badge(8.55, 39.3, dur*0.75, '≈40 km south-east of Addis', GOLD, 30))
def m_gulf(dur, offs):
    m = Map([(0, 50.5, 29.0, 4.4, 0, 0), (dur, 53.5, 26.5, 5.4, 28, 0)], dur, layer='bm', kicker='February 2026', title='War closes Gulf airspace', header='TR', hud=False, focus=[('Iran', RED)], dim=0.25, rivers=0)
    zone = [(39.5, 44.0), (38.5, 48.5), (37.5, 56.0), (36.5, 61.0), (31.0, 61.8), (25.5, 61.5), (25.2, 57.5), (27.0, 55.5), (30.0, 49.0), (33.5, 45.5), (37.0, 43.2)]
    return m.add(Zone(zone, 0.8, RED, 'Airspace closures', 0.16), Dot(*DXB, 1.2, 'Dubai', WHITE, 'L', big=True), Badge(DXB[0] - 1.6, DXB[1] - 1.5, min(dur*0.6, 3.5), 'Dubai: −28% passengers', RED, 32))
def m_hub(dur, offs, hl=None):
    m = Map([(0, 50, 18, 3.45, 0, 0), (dur, 50, 16, 3.65, 18, 0)], dur, layer='bm', kicker='The hub model', title='Everything connects through Addis Ababa', header='TL', rivers=0)
    dest = {'Lagos': (6.52, 3.38), 'Lusaka': (-15.39, 28.32), 'Johannesburg': (-26.2, 28.05), 'Kinshasa': (-4.32, 15.31), 'Accra': (5.6, -0.19), 'Dakar': (14.7, -17.47),
            'Cairo': (30.04, 31.24), 'London': (51.47, -0.45), 'Frankfurt': (50.11, 8.68), 'Mumbai': (19.09, 72.87), 'Beijing': (40.08, 116.6), 'Guangzhou': (23.13, 113.26), 'Bangkok': (13.69, 100.75), 'Nairobi': (-1.29, 36.82)}
    its = [Dot(*ADD, 0.3, 'Addis Ababa', GOLD, 'R', 26, big=True)]
    for i, (k, v) in enumerate(dest.items()): its.append(Arc(ADD, v, 0.6 + 0.12*i, 1.0, GOLD, 2.2, 0.2))
    if hl is not None:
        t0 = at(offs, hl, 0.2)
        its += [Arc((-15.39, 28.32), ADD, t0, 1.0, CYAN, 5, 0.22, False), Arc(ADD, (40.08, 116.6), t0 + 1.0, 1.3, CYAN, 5, 0.22),
                Arc((6.52, 3.38), ADD, t0 + 2.2, 1.0, WHITE, 5, 0.22, False), Arc(ADD, (19.09, 72.87), t0 + 3.2, 1.1, WHITE, 5, 0.22),
                Dot(-15.39, 28.32, t0, 'Lusaka', CYAN, 'L'), Dot(40.08, 116.6, t0 + 1.0, 'Beijing', CYAN, 'L'),
                Dot(6.52, 3.38, t0 + 2.2, 'Lagos', WHITE, 'L'), Dot(19.09, 72.87, t0 + 3.2, 'Mumbai', WHITE, 'R')]
    return m.add(*its)
def m_rail(dur, offs):
    m = Map([(0, 38.89, 8.87, 10.6, 0, 0), (dur, 38.89, 8.86, 11.0, 28, -3)], dur, kicker='Planned rail link', title='Bole to Bishoftu', rivers=0)
    way = [(8.977, 38.799), (8.93, 38.83), (8.86, 38.89), (8.80, 38.94), SITE]
    its = [Dot(8.977, 38.799, 0.4, 'Bole Airport', WHITE, 'L', big=True), PinDrop(*SITE, 0.8, 'Bishoftu site', RED), Route(way, 1.2, 3.2, CYAN, 6, dashed=True),
           Badge(8.91, 39.02, 2.6, '$954M rail link (planned)', CYAN, 32)]
    if len(offs) > 1: its.append(Badge(9.04, 38.78, at(offs, 1, 0.3), 'Bole → domestic flights only', ORANGE, 30))
    return m.add(*its)
def m_reroute(dur, offs):
    m = Map([(0, 45, 30, 3.35, 0, 0), (dur, 47, 26, 3.6, 15, 0)], dur, layer='bm', kicker='Rerouted traffic', title='Europe–Asia passengers via Addis', rivers=0)
    LON, FRA, BKK, BOM = (51.47, -0.45), (50.11, 8.68), (13.69, 100.75), (19.09, 72.87)
    return m.add(Route([LON, DXB, BKK], 0.3, 1.6, RED, 4, dashed=True, glow=False), Badge(DXB[0] + 4, DXB[1], 1.2, 'Gulf route disrupted', RED, 28),
                 Dot(*ADD, 1.8, 'Addis Ababa', GOLD, 'L', 26, big=True), Arc(LON, ADD, 2.0, 1.2, GOLD, 4, 0.18), Arc(FRA, ADD, 2.3, 1.2, GOLD, 4, 0.18),
                 Arc(ADD, BKK, 3.2, 1.3, GOLD, 4, 0.2), Arc(ADD, BOM, 3.5, 1.2, GOLD, 4, 0.2))
def m_dxb(dur, offs):
    m = Map([(0, 55.26, 25.07, 9.0, 0, 0), (dur, 55.22, 25.02, 9.6, 30, 4)], dur, kicker='Dubai, UAE', title='Al Maktoum: Dubai’s next airport', rivers=0)
    t1 = at(offs, 1, 0.2) if len(offs) > 1 else dur*0.5
    return m.add(Dot(*DXB, 0.4, 'Dubai International (DXB)', WHITE, 'R', big=True), PinDrop(*DWC, 0.9, 'Al Maktoum (DWC)', GOLD),
                 Callout(DWC[0], DWC[1], 2.2, '$35 billion expansion', ['100,000+ workers on site'], GOLD, 'R', 130, 470),
                 Callout(DWC[0], DWC[1], t1, '≈260M passengers / year', ['First phase due 2032'], CYAN, 'L', 130, 470))
def m_eth(dur, offs):
    m = Map([(0, 39.0, 10.9, 6.0, 0, 0), (dur, 38.9, 10.6, 6.35, 25, 0)], dur, kicker='June 2026 election', title='Where the vote did not happen', focus=[('Tigray', RED), ('Amhara', ORANGE), ('Oromiya', ORANGE)], dim=0.35, rivers=0)
    return m.add(Badge(14.3, 41.6, dur*0.12, 'Tigray: no vote held', RED, 30), Badge(11.9, 35.0, dur*0.38, 'Amhara: voting failed in parts', ORANGE, 30),
                 Badge(7.6, 41.8, dur*0.6, 'Conflict: Amhara & Oromia', ORANGE, 30), PinDrop(*SITE, dur*0.75, 'Bishoftu site', GOLD))

# ---------------- the plan ----------------
CO = dict(coming=True)
PLAN = {
'S00': [(0, F('DXB_7N', 4.6, lower=('Dubai International', 'World’s busiest international airport, 2025'), coming=True)),
        (1, M(m_gulf, **CO)),
        (2, F('BIS_SITE', 212, status=('≈4,000 TRUCKS ON SITE', GOLD), coming=True)),
        (3, C(lambda d, o: kinetic('', '$12.5 BILLION', dur=d, size=170), ('whoosh', 'impact_soft'), **CO)),
        (4, C(lambda d, o: stamp('2023', 'DEFAULT', 'Ethiopia defaulted on its only international bond', dur=d), ('stamp',), **CO)),
        (5, F('BIS_ET', 17, coming=True, zoom=(1.0, 1.12)))],
'TITLE': [(0, C(title_sting, ('riser', 'impact')))],
'S01': [(0, M(m_zoom)),
        (1, F('BIS_SITE', 93.2, lower=('Abusera, near Bishoftu', 'Until recently: farmland'))),
        (2, F('BIS_ET', 22.9)),
        (2.5, C(bars_t('PASSENGERS PER YEAR', [('Addis Ababa Bole (today)', '25M', 25/110, MUTED, 0), ('Bishoftu: phase one', '60M', 60/110, GOLD, 0), ('Bishoftu: full build', '110M', 1.0, GREEN, 0)]))),
        (3, C(pills_t('BISHOFTU AT A GLANCE', [('4 runways', GOLD, 0), ('Stands for 270 aircraft', CYAN, 1), ('Target opening: 2030', GREEN, 2)]))),
        (6, C(lambda d, o: checklist('IN THIS VIDEO', ['Why Ethiopia wants it', 'Who is paying', 'What the Gulf crisis changed', 'The risks the brochures leave out'], None, d)))],
'CH1': [(0, C(lambda d, o: chapter(1, 'Why build it?', d), ('whoosh', 'impact_soft')))],
'S02': [(0, F('BOLE_EA', 15.9, lower=('Addis Ababa', 'Bole International Airport'))),
        (1, F('BOLE_WALK', 150, status=('CAPACITY ≈ 25M PASSENGERS / YEAR', ORANGE))),
        (2, F('BOLE_WALK', 330, status=('CLOSE TO THE LIMIT', RED))),
        (3, F('ET_RUNWAY', 93.5)),
        (4, F('ET_RUNWAY', 61, lower=('Ethiopian Airlines', 'Africa’s largest airline by revenue'))),
        (5, C(lambda d, o: big('ETHIOPIAN AIRLINES · FY 2025/26', '$9.1BN', 'Record revenue', GOLD, d, '+20% on the previous year'), ('whoosh', 'blip'))),
        (6, C(stats2('ETHIOPIAN AIRLINES · FY 2025/26', ('PASSENGERS', '20.7M', 'carried in the year', GOLD, 0), ('CARGO', '≈900K t', 'tonnes of freight', CYAN, 0)))),
        (7, F('ET_RUNWAY', 160, status=('OPERATING PROFIT, PREVIOUS YEAR: $1.5BN', GREEN))),
        (8, F('ET_RUNWAY', 250)),
        (9, M(lambda d, o: m_hub(d, o, hl=1))),
        (11, C(bars_t('ETHIOPIAN AIRLINES · PASSENGERS PER YEAR', [('Carried, FY 2025/26', '20.7M', 20.7/65, GOLD, 0), ('Bole capacity', '25M', 25/65, ORANGE, 0), ('Vision 2035 target', '65M', 1.0, GREEN, 0)]))),
        (12, F('BOLE_WALK', 700, status=('BOLE CAN’T HOLD THAT', RED))),
        (13, F('BIS_ET', 28.6))],
'CH2': [(0, C(lambda d, o: chapter(2, 'The build', d), ('whoosh', 'impact_soft')))],
'S03': [(0, F('BIS_ET', 5.7, lower=('Design', 'Zaha Hadid Architects'))),
        (1, F('BIS_PMO', 18.2, status=('CONSTRUCTION BEGAN: JANUARY 2026', GOLD))),
        (2, C(bars_t('ESTIMATED COST', [('Phase one, early estimate', '$10BN', 10/21, MUTED, 1), ('Phase one, today', '$12.5BN', 12.5/21, GOLD, 0), ('All phases', '$21BN', 1.0, RED, 2)]))),
        (5, F('BIS_SITE', 330, lower=('Early earthworks', '$620M · 3 contractors · due Dec 2026'))),
        (6, F('BIS_PMO', 290, status=('NOV 2026: ≈4,000 HEAVY TRUCKS AT ONCE', GOLD))),
        (7, F('BIS_PMO', 322, status=('MAIN CONTRACTOR: “WITHIN TWO MONTHS”', ORANGE))),
        (8, F('BIS_SITE', 495)),
        (9, C(pills_t('THE CONTRACTOR RACE', [('≈ Half of shortlisted bidders: Chinese state-linked', RED, 0), ('Webuild (Italy) + Lane (US): 3 of 4 packages', CYAN, 1)]))),
        (11, M(m_rail, tag='ROUTE ILLUSTRATIVE')),
        (13, FX('BIS_SITE', 600, lambda c, t, o: subscribe_extra(c, t, 0.4)))],
'CH3': [(0, C(lambda d, o: chapter(3, 'The money', d), ('whoosh', 'impact_soft')))],
'S04': [(0, F('BIS_SITE', 140)),
        (1, C(split_bar)),
        (3, C(pills_t('THE LENDERS', [('African Development Bank: lead arranger · $500M', GOLD, 0), ('Financial adviser: KPMG', CYAN, 1)]))),
        (5, C(stats2('THE SEARCH FOR LENDERS · BY MARCH 2026', ('APPROACHED', '59', 'financial institutions', MUTED, 0), ('INTERESTED', '12', 'letters of interest', GREEN, 1)))),
        (7, C(lambda d, o: big('PLEDGE · ACCORDING TO THE AIRLINE’S CEO', '$500M', 'From a Chinese financial institution', RED, d, 'Not publicly named'))),
        (9, F('ET_RUNWAY', 41, status=('US DFC & EXIM: INTEREST', CYAN))),
        (10, F('ET_RUNWAY', 10.5, lower=('Washington', 'Wants Boeing jets and US engines in the deal'))),
        (11, C(bars_t('THE BORROWING PLAN (ON PAPER)', [('Total package', '$7BN', 1.0, GOLD, 0), ('From export credit agencies', '$4.4BN', 4.4/7, CYAN, 1)]))),
        (13, C(lambda d, o: timeline('THE CALENDAR', [('Jan 2026', 'Construction begins', GOLD), ('Dec 2026', 'Early works due', CYAN), ('Mar 2027', 'Final lender approvals', RED), ('2030', 'Target opening', GREEN)], d))),
        (14, C(lambda d, o: stamp('TODAY', 'NOT SIGNED', 'The main financing is still not signed', dur=d), ('stamp',))),
        (15, C(lambda d, o: source('Ethiopian Airlines chief commercial officer', 'It might not be right to take another loan without paying this one.', 'quoted by Addis Fortune, 2026', d, hl='without paying this one'), ('whoosh',)))],
'CH4': [(0, C(lambda d, o: chapter(4, 'The Gulf shock', d), ('whoosh', 'impact')))],
'S05': [(0, M(m_gulf)),
        (3, C(lambda d, o: big('DUBAI INTERNATIONAL · JAN–SEP 2026', '50.4M', 'Passengers in nine months', RED, d, '−28% on the year before'), ('whoosh', 'blip'))),
        (5, C(bars_t('DUBAI INTERNATIONAL · PASSENGERS', [('2025 (record)', '95.2M', 1.0, GOLD, 0), ('2026 (expected)', '70M+', 70/95.2, RED, 0)]))),
        (6, F('DXB_7N', 8.6)),
        (7, M(m_reroute)),
        (8, F('BOLE_WALK', 60, status=('SPARE DREAMLINER LEASED TO UGANDA AIRLINES', GOLD))),
        (9, C(lambda d, o: kinetic('THE CATCH', 'The boost is temporary', 'Traffic returns to the Gulf when the fighting stops', ORANGE, d, 120))),
        (11, F('DXB_7N', 12.6)),
        (12, M(m_dxb)),
        (14, C(lambda d, o: versus('THE HONEST COMPARISON', ('BISHOFTU', '110M', 'passengers/yr at full build · $12.5BN phase one · 2030', GOLD), ('AL MAKTOUM', '260M', 'passengers/yr design · $35BN · first phase 2032', RED), d)))],
'CH5': [(0, C(lambda d, o: chapter(5, 'Four risks', d), ('whoosh', 'impact_soft')))],
'S06': [(0, C(chk('WHAT COULD GO WRONG', ['Debt', 'People', 'Stability', 'Demand'], None))),
        (2, C(chk('WHAT COULD GO WRONG', ['Debt', 'People', 'Stability', 'Demand'], 0), ('click',))),
        (3, C(lambda d, o: stamp('2023', 'DEFAULT', 'December 2023: Ethiopia defaulted on its only international bond', dur=d), ('stamp',))),
        (4, C(stats2('THE BOND SWAP · JUNE 2026', ('OLD BOND', '$1BN', 'defaulted December 2023', RED, 0), ('NEW BOND', '$880M', 'matures 2029', GREEN, 0)))),
        (5, F('BOLE_WALK', 480, status=('IMF WELCOMED IT · CREDITOR SIGN-OFF STILL NEEDED', ORANGE))),
        (6, C(chain)),
        (9, C(chk('WHAT COULD GO WRONG', ['Debt', 'People', 'Stability', 'Demand'], 1), ('click',))),
        (10, F('BIS_SITE', 470, status=('2,000+ FARMING HOUSEHOLDS MOVED', ORANGE))),
        (11, C(lambda d, o: big('RESETTLEMENT', '$350M', 'Budget for resettlement and livelihoods', GOLD, d, 'New housing being built, says the airline'))),
        (12, F('BIS_PMO', 245)),
        (13, C(chk('WHAT COULD GO WRONG', ['Debt', 'People', 'Stability', 'Demand'], 2), ('click',))),
        (14, C(lambda d, o: kinetic('JUNE 2026 ELECTION', 'Prosperity Party: another huge majority', '', GOLD, d, 100))),
        (15, M(m_eth)),
        (16, F('ET_RUNWAY', 268)),
        (17, C(chk('WHAT COULD GO WRONG', ['Debt', 'People', 'Stability', 'Demand'], 3), ('click',))),
        (18, C(bars_t('THE DEMAND TEST', [('Ethiopian today', '20.7M', 20.7/60, GOLD, 0), ('Bishoftu phase one', '60M', 1.0, RED, 0)], note='Roughly three times today’s traffic'))),
        (19, F('BIS_ET', 154, speed=0.7))],
'CH6': [(0, C(lambda d, o: chapter(6, 'The verdict', d), ('whoosh', 'impact')))],
'S07': [(0, F('BIS_ET', 17.5)),
        (1, C(lambda d, o: kinetic('CAN IT BEAT DUBAI?', 'In raw numbers: no', 'Not this decade, and probably not the next', RED, d, 130), ('whoosh', 'impact_soft'))),
        (3, F('BOLE_WALK', 760)),
        (4, M(lambda d, o: m_hub(d, o, None))),
        (5, C(chk('THREE THINGS TO WATCH', ['The main contractor (due within weeks)', 'Signed loans (expected by March 2027)', 'Growth after the Gulf reopens'], None))),
        (6, C(chk('THREE THINGS TO WATCH', ['The main contractor (due within weeks)', 'Signed loans (expected by March 2027)', 'Growth after the Gulf reopens'], 0), ('click',))),
        (7, C(chk('THREE THINGS TO WATCH', ['The main contractor (due within weeks)', 'Signed loans (expected by March 2027)', 'Growth after the Gulf reopens'], 1), ('click',))),
        (8, C(chk('THREE THINGS TO WATCH', ['The main contractor (due within weeks)', 'Signed loans (expected by March 2027)', 'Growth after the Gulf reopens'], 2), ('click',))),
        (9, F('BIS_ET', 155, speed=0.7, lower=('If it all goes right', 'Africa’s gateway, around 2030'))),
        (10, F('BIS_SITE', 170, speed=0.8, status=('OR: A RUNWAY TO NOWHERE', RED))),
        (11, C(lambda d, o: kinetic('AFRICA POWER WATCH', 'Series complete', 'The projects reshaping Africa’s economy', GOLD, d, 130))),
        (12, C(endcard))],
}
SEQ = ['S00', 'TITLE', 'S01', 'CH1', 'S02', 'CH2', 'S03', 'CH3', 'S04', 'CH4', 'S05', 'CH5', 'S06', 'CH6', 'S07']
SILENT = {'TITLE': 3.4, 'CH1': 2.6, 'CH2': 2.6, 'CH3': 2.6, 'CH4': 2.6, 'CH5': 2.6, 'CH6': 2.6}
