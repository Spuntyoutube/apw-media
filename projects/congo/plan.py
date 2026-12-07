# America's Congo deal, one year on — shot plan (16:9). Reuses the Russia episode's card/map helpers.
import sys, os, importlib.util
BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(BASE, '..', 'apw'))
from fx import *
from fx import _alpha
from foot import Foot, Over, overlays
_spec = importlib.util.spec_from_file_location('rusplan', os.path.join(BASE, '..', 'rus', 'plan.py')); R = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(R)
XMark, Pulse, punch, L, K, bars_t, at, ANTON, FootX, subscribe_extra = R.XMark, R.Pulse, R.punch, R.L, R.K, R.bars_t, R.at, R.ANTON, R.FootX, R.subscribe_extra
S = os.path.join(BASE, 'src') + '/'

# (x0, y0, w) crops remove channel logos, lower thirds and burned captions — set after viewing each source
SRC = {
    'SIGN': ((0.16, 0.12, 0.70), 'Footage: IGIHE'),
    'F24K': ((0.32, 0.11, 0.55), 'Footage: France 24'),
    'AJK':  ((0.12, 0.08, 0.76), 'Footage: Al Jazeera English'),
    'BBR':  ((0.10, 0.08, 0.78), 'Footage: BBC News Africa'),
    'BBL':  ((0.25, 0.06, 0.50), 'Footage: BBC News Africa'),
    'KCC':  ((0.17, 0.09, 0.66), 'Footage: Glencore (archive)'),
    'TFM':  ((0.17, 0.10, 0.66), 'Footage: CMOC'),
}
FILE = {k: k for k in SRC}
def F(key, ss, **kw):
    crop, credit = SRC[key]
    def f(dur, offs): return Foot(S + FILE[key] + '.mp4', ss, dur, crop=crop, credit=credit, **kw), ([(0, 'whoosh')] if kw.get('flash') else [])
    f.kind = 'foot'; return f
def FX(key, ss, extra, **kw):
    crop, credit = SRC[key]
    def f(dur, offs): return FootX(S + FILE[key] + '.mp4', ss, dur, crop=crop, credit=credit, extra=lambda c, t: extra(c, t, offs), **kw), [(0.4, 'pop')]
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
def stampc(year, word, line, color=RED): return lambda d, o: stamp(year, word, line, color, d)

# ---------------- cards ----------------
def title_sting(dur, offs):
    def d(c, t):
        a = eout(prog(t, 0.15, 0.5)); text(c, 'AN AFRICA POWER WATCH INVESTIGATION', W/2, 390, 26, GOLD, a, 'ExtraBold', 0.3, align='c')
        u = eout(prog(t, 0.3, 0.6)); c.drawRect(skia.Rect.MakeXYWH(W/2 - 380*u, 430, 760*u, 4), paint(GOLD, u))
        pop(c, 'AMERICA’S CONGO DEAL', W/2, 560, 110, WHITE, t, 0.45, align='c')
        pop(c, 'ONE YEAR LATER', W/2, 680, 76, GOLD, t, 0.75, align='c')
    return Card(dur, d)
def reserve_list(dur, offs):
    """the strategic asset reserve as a typed list; one line per spoken item, the Rubaya line stamped red"""
    rows = [('Manono', 'Lithium', 1, 0), ('Lubumbashi', 'Germanium & gallium plant', 1, 1), ('Three refineries', 'Cobalt (planned)', 1, 2), ('Lobito railway', 'Congo’s section', 2, 0),
            ('Rubaya', 'Coltan · ~15% of world supply', 3, 1.4)]
    def d(c, t):
        c.clear(skia.Color4f(0.05, 0.06, 0.08, 1))
        a = eout(prog(t, 0.0, 0.4))
        r = skia.Rect.MakeXYWH(330, 120, W - 660, 840)
        c.drawRect(r.makeOffset(12, 18), paint((0, 0, 0), 0.6*a, blur=26)); c.drawRect(r, paint(PAPER, a))
        c.drawImage(grain(int(r.width()), int(r.height()), 22), r.x(), r.y(), skia.SamplingOptions(), _alpha(0.35*a))
        text(c, 'STRATEGIC ASSET RESERVE', 400, 205, 30, (130, 30, 30), a, 'ExtraBold', 0.2, safe=False, shadow=False)
        text(c, 'List presented to Washington · 5 Feb 2026', 400, 248, 26, (90, 90, 96), a, 'SemiBold', safe=False, shadow=False)
        c.drawLine(400, 272, W - 400, 272, paint(INK, 0.5*a, stroke=2))
        for i, (k, v, si, sub) in enumerate(rows):
            t0 = at(offs, si, 0.15 + 0.5*sub) if si < len(offs) else 0.3 + 0.5*i
            u = eout(prog(t, t0, 0.35)); y = 360 + i*118
            col = (180, 20, 20) if k == 'Rubaya' else INK
            text(c, k, 400, y, 50, col, u, 'Black', safe=False, shadow=False)
            text(c, v, 400, y + 44, 30, (90, 90, 96), u, 'SemiBold', safe=False, shadow=False)
        ru = clamp(prog(t, at(offs, 3, 0.9) + 1.2 if len(offs) > 3 else dur*0.8, 0.25))
        if ru > 0:
            c.save(); c.translate(1300, 850); c.rotate(-8); s = 1.6 - 0.6*eout(ru); c.scale(s, s)
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-210, -46, 420, 92), 8, 8), paint((190, 20, 20), 0.9*ru, stroke=6))
            text(c, 'HELD BY M23', 0, 18, 44, (190, 20, 20), 0.9*ru, 'Black', 0.08, align='c', safe=False, shadow=False)
            c.restore()
    return Card(dur, d)
def kabila_file(dur, offs):
    """profile file, no photo"""
    rows = [('NAME', 'Joseph Kabila'), ('RULED CONGO', '2001 – 2019 · 18 years'), ('2025', 'Sentenced to death in absentia'), ('OCTOBER 2026', 'Leader, FRN rebel front')]
    def d(c, t):
        c.clear(skia.Color4f(0.05, 0.06, 0.08, 1))
        a = eout(prog(t, 0.0, 0.4)); z = 1.0 + 0.04*ease(t/max(dur, 0.1))
        c.save(); c.translate(W/2, H/2 + 30*(1 - a)); c.rotate(-1.2 + 0.5*t/max(dur, 0.1)); c.scale(z, z); c.translate(-W/2, -H/2)
        r = skia.Rect.MakeXYWH(300, 150, W - 600, 780)
        c.drawRect(r.makeOffset(12, 18), paint((0, 0, 0), 0.6*a, blur=26)); c.drawRect(r, paint(PAPER, a))
        c.drawImage(grain(int(r.width()), int(r.height()), 22), r.x(), r.y(), skia.SamplingOptions(), _alpha(0.35*a))
        text(c, 'PROFILE', 380, 240, 30, (130, 30, 30), a, 'ExtraBold', 0.2, safe=False, shadow=False)
        c.drawLine(380, 268, W - 380, 268, paint(INK, 0.5*a, stroke=2))
        for i, (k, v) in enumerate(rows):
            t0 = at(offs, 0, 0.3 + 1.6*i) if offs else 0.35 + 0.35*i
            u = eout(prog(t, t0, 0.4)); y = 380 + i*130
            text(c, k, 380, y, 28, (90, 90, 96), u, 'ExtraBold', 0.12, safe=False, shadow=False)
            text(c, v, 380, y + 62, 56 if i == 0 else 44, INK if i != 2 else (180, 20, 20), u, 'Black', safe=False, shadow=False, maxw=W - 760)
        c.restore()
    return Card(dur, d)
def question(dur, offs):
    def d(c, t):
        pop(c, 'Can America buy Congo’s minerals', W/2, 450, 76, WHITE, t, 0.15, align='c')
        pop(c, 'without fixing Congo’s war?', W/2, 560, 76, GOLD, t, 0.45, align='c')
        a = clamp(prog(t, 0.8, 0.3))
        if a > 0:
            bx, by = W/2 - 260, 680; c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(bx, by, 520, 100), 50, 50), paint(WHITE, 0.95*a))
            text(c, 'Tell me in the comments', W/2, by + 64, 38, NAVY, a, 'ExtraBold', align='c', shadow=False)
    return Card(dur, d)
def endscreen(dur, offs):
    def d(c, t):
        text(c, 'WATCH NEXT', SAFE_X + 80, 330, 30, GOLD, eout(prog(t, 0, 0.3)), 'ExtraBold', 0.25)
        a = eout(prog(t, 0.2, 0.4)); bw, bh = 840, 472
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(SAFE_X + 80, 370, bw, bh), 14, 14), paint(WHITE, 0.08*a))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(SAFE_X + 80, 370, bw, bh), 14, 14), paint(GOLD, 0.8*a, stroke=3))
        text(c, 'Sudan’s Gold War', SAFE_X + 80 + bw/2, 370 + bh/2 + 18, 50, WHITE, a, 'Black', align='c', safe=False)
        text(c, 'NEXT: THE NILE DAM FIGHT', W - SAFE_X - 80, 540, 40, GOLD, a, 'Black', 0.08, align='r')
        text(c, 'AFRICA POWER WATCH', W - SAFE_X - 80, 620, 54, WHITE, a, 'Black', 0.1, align='r')
        text(c, 'Subscribe for the next investigation', W - SAFE_X - 80, 680, 32, MUTED, a, 'SemiBold', align='r')
    return Card(dur, d)

# ---------------- places (lat, lon) ----------------
KINSHASA = (-4.32, 15.31); GOMA = (-1.68, 29.22); BUKAVU = (-2.51, 28.86); UVIRA = (-3.40, 29.14); LUVUNGI = (-2.87, 29.05)
RUBAYA = (-1.55, 28.88); KIGALI = (-1.95, 30.06); KOLWEZI = (-10.71, 25.47); LUBUMBASHI = (-11.66, 27.48); MANONO = (-7.30, 27.42)
TFM = (-10.58, 26.20); MUTANDA = (-10.80, 25.80); KAMOTO = (-10.72, 25.40); LOBITO = (-12.35, 13.55); DILOLO = (-10.70, 22.35)
DAR = (-6.79, 39.21); DURBAN = (-29.86, 31.02); LUSAKA = (-15.39, 28.32); WASHINGTON = (38.90, -77.04); KAPIRI = (-14.97, 28.68)
INKC = (40, 36, 30); DRCBLUE = (86, 150, 214)
SAT = 'Imagery: EOX Sentinel-2 cloudless 2023 (contains modified Copernicus data) · Animation: Africa Power Watch'
COUNTRY = 'Democratic Republic of the Congo'

def g_washington(dur, offs):
    return Globe([(0, -40, 12, 330), (dur, -20, 2, 380)], dur, focus=[('United States of America', CYAN, 0.2), (COUNTRY, GOLD, 0.4)],
                 arcs=[(KOLWEZI, WASHINGTON, 0.6, 1.3, GOLD)], kicker='4 December 2025', title='Peace for minerals')
def pm_drc(dur, offs):
    m = PaperMap([(0, 23.0, -4.5, 5.35, 0, 0), (dur, 23.6, -5.0, 5.55, 8, 0)], dur, focus=[(COUNTRY, (214, 196, 160))], lift=99, rivers=3, kicker='Democratic Republic of the Congo', title='Copper in the south · war in the east',
                 labels_serif=[('Angola', 17.0, -12.5, 30, 0.3), ('Zambia', 27.5, -14.5, 30, 0.3), ('Tanzania', 35.0, -7.5, 30, 0.3)])
    m.add(Dot(*KINSHASA, 0.3, 'Kinshasa', INKC, 'R', 26, big=True))
    return m.add(Badge(-10.0, 26.0, dur*0.35, 'COPPERBELT', GOLD, 36), Badge(-0.8, 26.6, dur*0.55, 'KIVU WAR', RED, 36))
def m_copperbelt(dur, offs, title='Congo’s copper belt', kick='Lualaba · locations approximate'):
    m = Map([(0, 25.9, -10.65, 8.2, 0, 0), (dur, 25.75, -10.70, 8.9, 25, 0)], dur, kicker=kick, title=title, rivers=0, credit=SAT)
    return m.add(PinDrop(*KAMOTO, 0.3, 'Kamoto', GOLD), PinDrop(*MUTANDA, 0.6, 'Mutanda', GOLD), PinDrop(*TFM, 0.9, 'Tenke Fungurume', CYAN))
def m_tfm(dur, offs):
    m = Map([(0, 26.3, -10.5, 9.0, 0, 0), (dur, 26.2, -10.58, 10.2, 25, 0)], dur, kicker='Run by China’s CMOC · location approximate', title='Tenke Fungurume', rivers=0, credit=SAT)
    return m.add(PinDrop(*TFM, 0.4, 'Tenke Fungurume', CYAN))
def m_manono(dur, offs):
    m = Map([(0, 27.6, -7.2, 8.0, 0, 0), (dur, 27.45, -7.28, 9.2, 25, 0)], dur, kicker='April 2026 · $50 million lithium search', title='KoBold Metals at Manono', rivers=0, credit=SAT)
    return m.add(PinDrop(*MANONO, 0.4, 'Manono', CYAN))
def m_rubaya(dur, offs):
    m = Map([(0, 29.0, -1.7, 8.4, 0, 0), (dur, 28.9, -1.58, 9.6, 25, 0)], dur, kicker='North Kivu · location approximate', title='Rubaya coltan mines', rivers=0, credit=SAT)
    m.clouds = True
    return m.add(Dot(*GOMA, 0.3, 'Goma', WHITE, 'R', big=True), XMark(*RUBAYA, dur*0.4, 'Rubaya', 'flag', 'HELD BY M23'))
def pm_routes(dur, offs):
    m = PaperMap([(0, 26.5, -15.5, 4.75, 0, 0), (dur, 25.5, -15.0, 4.9, 8, 0)], dur, focus=[(COUNTRY, (214, 196, 160))], lift=99, rivers=0, kicker='How the copper leaves', title='East and south today · west tomorrow')
    t1, t2, t3 = at(offs, 0, 0.2), at(offs, 0, 1.6), at(offs, 1, 0.3)
    m.add(Dot(*KOLWEZI, 0.3, 'Kolwezi', INKC, 'R', 26, big=True))
    m.add(Route([KOLWEZI, LUBUMBASHI, KAPIRI, (-9.0, 33.5), DAR], t1, t1 + 1.6, INKC, 6, dashed=True, arrow=True), Dot(*DAR, t1 + 1.4, 'Dar es Salaam', INKC, 'R', 24))
    m.add(Route([LUBUMBASHI, LUSAKA, (-22.0, 29.5), DURBAN], t2, t2 + 1.6, INKC, 6, dashed=True, arrow=True), Dot(*DURBAN, t2 + 1.4, 'Durban', INKC, 'R', 24))
    return m.add(Route([KOLWEZI, DILOLO, (-12.0, 18.0), LOBITO], t3, t3 + 1.8, (200, 140, 0), 9, arrow=True), Dot(*LOBITO, t3 + 1.6, 'Lobito', (200, 140, 0), 'L', 28, big=True))
def m_lobito(dur, offs):
    m = Map([(0, 13.8, -12.2, 9.0, 0, 0), (dur, 13.6, -12.33, 10.4, 25, 0)], dur, kicker='Angola · Atlantic coast', title='Port of Lobito', rivers=0, credit=SAT)
    return m.add(PinDrop(*LOBITO, 0.4, 'Lobito', GOLD))
def pm_kivu(dur, offs):
    m = PaperMap([(0, 29.05, -2.55, 8.1, 0, 0), (dur, 29.05, -2.85, 8.4, 6, 0)], dur, focus=[(COUNTRY, (214, 196, 160))], lift=99, rivers=0, kicker='Eastern Congo · simplified', title='Rebels push south toward Uvira',
                 labels_serif=[('RWANDA', 29.75, -2.25, 34, 0.3), ('BURUNDI', 29.95, -3.55, 30, 0.3)])
    m.add(Dot(*BUKAVU, 0.4, 'Bukavu', INKC, 'L', 28, big=True))
    t1 = at(offs, 0, 0.2)
    m.add(Route([BUKAVU, (-2.70, 28.93), LUVUNGI], t1, t1 + 1.2, RED, 8, arrow=True), XMark(*LUVUNGI, t1 + 1.3, 'Luvungi', 'flag', '30 NOV · TAKEN BY FRN'))
    return m.add(Dot(*UVIRA, t1 + 2.2, 'Uvira', INKC, 'L', 28, big=True))
def m_goma(dur, offs):
    m = Map([(0, 29.3, -1.8, 9.0, 0, 0), (dur, 29.22, -1.68, 10.4, 25, 0)], dur, kicker='12 October 2026 · rebel-held', title='Goma', rivers=0, credit=SAT)
    m.clouds = True
    return m.add(PinDrop(*GOMA, 0.4, 'Goma', RED))

# ---------------- plan ----------------
def ch(n, title, sfx=('whoosh', 'impact_soft')): return [(0, C(lambda d, o: chapter(n, title, d), sfx))]
PLAN = {
'S00': [(0, F('SIGN', 5.0, status=('WASHINGTON · 4 DEC 2025', GOLD), coming=True)),
        (1, C(g_washington)),
        (2, F('KCC', 5.5, tag='ARCHIVE', coming=True)),
        (3, C(punch('WHAT DID AMERICA GET?', NAVY, GOLD), ('impact_soft',))),
        (4, F('TFM', 80.0, status=('RUN BY A CHINESE COMPANY', CYAN), coming=True)),
        (5, F('AJK', 86.0, tag='EASTERN CONGO', coming=True)),
        (6, F('F24K', 70.5, coming=True))],
'TITLE': [(0, C(title_sting, ('riser', 'impact')))],
'CH1': ch(1, 'What was signed'),
'S01': [(0, F('SIGN', 20.0)),
        (1, F('SIGN', 155.0, status=('THE WASHINGTON ACCORDS', GOLD))),
        (2, C(K('THE WASHINGTON ACCORDS', 'Ceasefire · disarmament · refugees home', 'Congo and Rwanda · 4 December 2025', GOLD, 90))),
        (3, C(K('SIGNED THE SAME DAY', 'US–Congo Strategic Partnership Agreement', 'Congo and the United States only', CYAN, 84))),
        (4, C(K('STRATEGIC ASSET RESERVE', 'A list of mines where US firms get the first offer', 'Right of first offer', GOLD, 80))),
        (5, C(K('ANALYSTS', 'What it did not do', '', MUTED, 110))),
        (6, C(K('THE AGREEMENT', 'No asset transferred · no security guaranteed · no fixed sum', 'Analysts’ reading of the terms', RED, 74))),
        (7, C(punch('A DOOR, NOT A DEAL.', NAVY, WHITE), ('impact_soft',))),
        (8, M(pm_drc)),
        (9, C(L('>50%', 'of Congo’s cobalt production owned by Chinese companies', CYAN, 'Benchmark Mineral Intelligence', circle=False))),
        (10, F('TFM', 0.5))],
'CH2': ch(2, 'The list and the money', ('whoosh', 'impact')),
'S02': [(0, C(reserve_list, ('whoosh', 'click'))),
        (4, M(m_rubaya)),
        (6, C(punch('THEN THE MONEY MOVED.', NAVY, GOLD), ('impact_soft',))),
        (7, F('KCC', 43.0, status=('GLENCORE · 40% OF MUTANDA & KAMOTO', GOLD))),
        (8, C(L('$9bn', 'total value of the Glencore deal with a US-backed consortium', GOLD, 'Orion CMC · backed by the US DFC and Abu Dhabi’s ADQ', circle=False))),
        (9, C(bars_t('MUTANDA + KAMOTO, ONE YEAR', [('Copper', '247,800 t', 1.0, GOLD, 0), ('Cobalt', '35,100 t', 35.1/247.8, CYAN, 0)], note='Glencore figures'))),
        (10, C(K('GLENCORE · THIS WEEK', 'Aiming for a key milestone in March', '', GOLD, 96))),
        (11, M(m_manono)),
        (12, C(stampc('OCTOBER 2026', 'VAULT', 'First Congolese copper enters America’s minerals stockpile', GOLD), ('stamp',))),
        (13, C(L('12,000 t', 'delivered, of a promised 100,000 t in 2026', GOLD, 'Mercuria · Gécamines', circle=False))),
        (14, C(punch('BUT LOOK WHERE IT CAME FROM.', NAVY, WHITE), ('impact_soft',))),
        (15, M(m_tfm)),
        (16, F('TFM', 64.0, status=('OPERATOR: CMOC (CHINA)', CYAN))),
        (17, FX('KCC', 89.0, lambda c, t, o: subscribe_extra(c, t, 0.4)))],
'CH3': ch(3, 'The long road west'),
'S03': [(0, F('BBL', 65.6)),
        (1, M(pm_routes)),
        (3, C(L('$553m', 'US development bank loan for the Angolan end', GOLD, 'US DFC', circle=False))),
        (4, C(K('AUGUST 2026 · MOTA-ENGIL', 'Concession for Congo’s section of the line', 'About $1.3 billion, according to Kinshasa', GOLD, 84))),
        (5, C(stampc('5 NOVEMBER 2026', 'PARIS', 'US–Congo review: Lobito, Grand Inga, processing', CYAN), ('stamp',))),
        (6, C(K('CONGO’S DEPUTY PRIME MINISTER', 'His test for the deal', 'Daniel Mukoko Samba', GOLD, 96))),
        (7, C(K('THE TEST', 'Finished projects · jobs · local processing · power · peace', 'Paraphrased from his ministry’s statement', GOLD, 74))),
        (8, F('BBL', 86.8))],
'CH4': ch(4, 'Peace in the east?'),
'S04': [(0, F('AJK', 68.0, tag='DR CONGO')),
        (1, C(stampc('MARCH 2026', 'SANCTIONED', 'US Treasury: Rwanda Defence Force', RED), ('stamp',))),
        (2, C(K('OCTOBER 2026 · US TREASURY', 'Rwanda’s Ministry of Defence + Zigama bank', 'Accused of moving gold from rebel territory to Kigali', RED, 76))),
        (3, C(K('US TREASURY SECRETARY SCOTT BESSENT', '“Rwanda must halt its support for M23 and withdraw its troops”', 'October 2026', MUTED, 74))),
        (4, C(K('RWANDA', 'Denies backing the rebels', '', MUTED, 120))),
        (5, M(m_goma)),
        (6, F('AJK', 38.5, tag='JOSEPH KABILA · GOMA', status=('FRONT FOR THE REFOUNDATION OF THE NATION', RED))),
        (7, C(kabila_file, ('whoosh', 'click'))),
        (8, C(K('HIS DEPUTY', 'Corneille Nangaa', 'Former head of the AFC, the M23’s political alliance', RED, 110))),
        (9, M(pm_kivu)),
        (10, F('AJK', 90.0)),
        (11, C(L('100,000+', 'people displaced in South Kivu by the end of October', RED, 'UN OCHA', circle=False))),
        (12, C(bars_t('COBALT HYDROXIDE PRICE, 2026', [('January', '≈$25/lb', 1.0, CYAN, 0), ('24 November', '$13/lb', 13/25.1, RED, 0)], note='S&P Global · export ban from 23 November'))),
        (13, C(L('80%+', 'of EV batteries installed in China this year use no cobalt', CYAN, 'China Global South Project', circle=False)))],
'CH5': ch(5, 'The verdict', ('whoosh', 'impact')),
'S05': [(0, C(K('THE VERDICT', 'Who is winning America’s Congo deal?', '', GOLD, 104))),
        (1, F('KCC', 98.0, status=('GLENCORE: $9BN PARTNER · US: COPPER', GOLD))),
        (2, F('TFM', 70.0, status=('CHINA STILL RUNS THE BIGGEST COBALT MINES', CYAN))),
        (3, F('AJK', 99.0)),
        (4, C(K('', 'The minerals are starting to move.', '', GOLD, 96))),
        (5, C(punch('THE PEACE IS NOT.', RED, WHITE), ('impact',))),
        (6, C(K('', 'So here’s the question.', '', GOLD, 96))),
        (7, C(question)),
        (9, C(endscreen))],
}
SEQ = ['S00', 'TITLE', 'CH1', 'S01', 'CH2', 'S02', 'CH3', 'S03', 'CH4', 'S04', 'CH5', 'S05']
SILENT = {'TITLE': 3.2, 'CH1': 2.4, 'CH2': 2.4, 'CH3': 2.4, 'CH4': 2.4, 'CH5': 2.4}
