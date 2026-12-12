# Ethiopia's gold gamble — shot plan (16:9). Reuses the Russia episode's card/map helpers.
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
def P(k, items, head=''): return lambda d, o: pills(k, items, d, head)
def CK(k, items, active=None, marks=None): return lambda d, o: checklist(k, items, active, d, marks)
def VS(k, left, right): return lambda d, o: versus(k, left, right, d)
def Q(kick, quote, who, size=50): return lambda d, o: source(kick, quote, who, d, size=size)



# ---------------- Wikimedia Commons photos (Ken Burns stills) ----------------
WM = {
 'NBE': 'Photo: Shagada · public domain · Wikimedia Commons', 'ADD': 'Photo: DaneyWiki · CC BY-SA 4.0 · Wikimedia Commons',
 'SKY': 'Photo: Simfan34 · CC BY-SA 3.0 · Wikimedia Commons', 'SUN': 'Photo: Jean Rebiffé · CC BY 2.0 · Wikimedia Commons',
 'GOP': 'Photo: DFID · CC BY 2.0 · Wikimedia Commons', 'BAG': 'Photo: DFID · CC BY 2.0 · Wikimedia Commons', 'SIF': 'Photo: DFID · CC BY 2.0 · Wikimedia Commons',
 'CER': 'Photo: Steve Evans · CC BY 2.0 · Wikimedia Commons', 'TLA': 'Photo: Rod Waddington · CC BY-SA 2.0 · Wikimedia Commons',
 'AXS': 'Photo: Rod Waddington · CC BY-SA 2.0 · Wikimedia Commons', 'CAX': 'Photo: Rod Waddington · CC BY-SA 2.0 · Wikimedia Commons',
 'HIK': 'Photo: Rod Waddington · CC BY-SA 2.0 · Wikimedia Commons', 'TNK': 'Image: Voice of America (2021) · public domain',
 'IDP': 'Photo: Rastakwere · CC BY-SA 4.0 · Wikimedia Commons', 'IDP2': 'Photo: Rastakwere · CC BY-SA 4.0 · Wikimedia Commons',
 'GLD': 'File photo: Stevebidmead · CC0 · Wikimedia Commons', 'SEN': 'File photo (artisanal miners, Senegal): Uzabiaga · CC BY-SA 4.0',
 'LGD': 'Photo: Mohammed · CC BY-SA 4.0 · Wikimedia Commons', 'TRN': 'Photo: Nahom366 · CC BY-SA 4.0 · Wikimedia Commons',
 'BNK': 'Photo: Flosegura · CC0 · Wikimedia Commons', 'CGO': 'Photo: Md Shaifuzzaman Ayon · CC BY-SA 4.0 · Wikimedia Commons',
}
FALLBACK = {}
def PH(key, status=None, lower=None, zoom=(1.0, 1.10), pan=(0, 0), alt=None, **kw):
    path = os.path.join(BASE, 'wm', key + '.mp4')
    if not os.path.exists(path):
        if alt: return alt
        return C(K(lower[0].upper(), lower[1], '', GOLD, 84))
    def f(dur, offs): return Foot(path, 0.0, dur, crop=(0, 0, 1), credit=WM[key], zoom=zoom, pan=pan, status=status, lower=lower, **kw), [(0, 'whoosh')]
    f.kind = 'foot'; return f

# ---------------- cards ----------------
def title_sting(dur, offs):
    def d(c, t):
        a = eout(prog(t, 0.15, 0.5)); text(c, 'AN AFRICA POWER WATCH INVESTIGATION', W/2, 390, 26, GOLD, a, 'ExtraBold', 0.3, align='c')
        u = eout(prog(t, 0.3, 0.6)); c.drawRect(skia.Rect.MakeXYWH(W/2 - 380*u, 430, 760*u, 4), paint(GOLD, u))
        pop(c, 'ETHIOPIA', W/2, 560, 110, WHITE, t, 0.45, align='c')
        pop(c, 'THE GOLD GAMBLE', W/2, 680, 76, GOLD, t, 0.75, align='c')
    return Card(dur, d)
def question(dur, offs):
    def d(c, t):
        pop(c, 'Should central banks buy', W/2, 450, 76, WHITE, t, 0.15, align='c')
        pop(c, 'their own gold?', W/2, 560, 76, GOLD, t, 0.45, align='c')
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
        text(c, 'Sudan’s Missing Gold', SAFE_X + 80 + bw/2, 370 + bh/2 + 18, 48, WHITE, a, 'Black', align='c', safe=False)
        text(c, 'AFRICA POWER WATCH', W - SAFE_X - 80, 620, 54, WHITE, a, 'Black', 0.1, align='r')
        text(c, 'Subscribe for the next investigation', W - SAFE_X - 80, 680, 32, MUTED, a, 'SemiBold', align='r')
    return Card(dur, d)

# ---------------- places (lat, lon) ----------------
ADDIS = (9.03, 38.74); SHIRE = (14.10, 38.28); MEKELLE = (13.50, 39.47); AXUM = (14.12, 38.72)
DJIB = (11.59, 43.15); NAIROBI = (-1.29, 36.82); KHARTOUM = (15.50, 32.56); ASMARA = (15.33, 38.93); DUBAI = (25.20, 55.27)
INKC = (40, 36, 30)
SAT = 'Imagery: EOX Sentinel-2 cloudless 2023 (contains modified Copernicus data) · Animation: Africa Power Watch'
ETH = (214, 196, 160); NEI = (196, 206, 222); GOLDF = (232, 190, 80); REDF = (225, 120, 110)

def pm_tigray(dur, offs, title='Tigray', kick='Northern Ethiopia · war 2020–2022'):
    m = PaperMap([(0, 39.5, 10.5, 5.3, 0, 0), (dur, 39.2, 12.0, 5.9, 6, 0)], dur, focus=[('Ethiopia', ETH, 0.2), ('Tigray', REDF, 0.7)], lift=99, rivers=0,
                 kicker=kick, title=title, labels_serif=[('ETHIOPIA', 40.0, 6.3, 40, 0.3), ('ERITREA', 38.4, 15.9, 26, 0.5), ('SUDAN', 33.0, 13.5, 30, 0.5)])
    return m.add(Dot(*ADDIS, 0.4, 'Addis Ababa', INKC, 'R', 24, big=True), Dot(*MEKELLE, 1.0, 'Mekelle', INKC, 'R', 22))
def pm_smuggle(dur, offs):
    m = PaperMap([(0, 39.0, 7.0, 4.75, 0, 0), (dur, 39.0, 7.5, 4.9, 6, 0)], dur, focus=[('Ethiopia', ETH, 0.2)], lift=99, rivers=0,
                 kicker='Before the reforms · as described by officials', title='Where the gold went', labels_serif=[('ETHIOPIA', 40.8, 6.0, 36, 0.3)])
    m.add(Dot(*ADDIS, 0.2, 'Addis Ababa', INKC, 'L', 22, big=True))
    for i, (p, lab, side) in enumerate([(KHARTOUM, 'Sudan', 'L'), (NAIROBI, 'Kenya', 'R'), (DJIB, 'Djibouti', 'R')]):
        m.add(Route([ADDIS, p], 0.5 + 0.35*i, 1.5 + 0.35*i, RED, 6, dashed=True, arrow=True), Dot(*p, 1.3 + 0.35*i, lab, INKC, side, 24))
    return m
def pm_regions(dur, offs):
    m = PaperMap([(0, 37.6, 10.4, 5.55, 0, 0), (dur, 37.6, 10.4, 5.7, 5, 0)], dur,
                 focus=[('Ethiopia', ETH, 0.1), ('Tigray', GOLDF, 0.4), ('Gambela Peoples', (236, 214, 150), 1.0), ('Oromiya', (236, 214, 150), 1.3), ('Benshangul-Gumaz', (236, 214, 150), 1.6)],
                 lift=99, rivers=0, kicker='Gold delivered to the central bank · 2024/25', title='Where the gold came from')
    return m.add(Badge(13.9, 39.0, 0.7, 'TIGRAY ≈19 t', GOLD, 34), Badge(7.9, 33.4, 1.2, 'GAMBELLA 5.4 t', WHITE, 26),
                 Badge(6.8, 41.6, 1.5, 'OROMIA 5.2 t', WHITE, 26), Badge(11.4, 34.6, 1.8, 'BENISHANGUL 4.7 t', WHITE, 26))
def m_shire(dur, offs):
    m = Map([(0, 38.4, 13.9, 7.2, 0, 0), (dur, 38.29, 14.09, 10.6, 25, 0)], dur, kicker='Tigray, northern Ethiopia', title='Shire', rivers=0, credit=SAT, focus=[('Tigray', GOLD)], dim=0.3)
    return m.add(PinDrop(*SHIRE, 1.2, 'Shire', GOLD))
def pm_inflow(dur, offs):
    m = PaperMap([(0, 36.0, 12.5, 5.2, 0, 0), (dur, 36.5, 13.2, 5.4, 5, 0)], dur, focus=[('Ethiopia', ETH, 0.1), ('Tigray', GOLDF, 0.3)], lift=99, rivers=0,
                 kicker='Allegations reported by The Reporter', title='Gold pulled into Shire', labels_serif=[('SUDAN', 32.0, 14.0, 30, 0.3), ('ERITREA', 38.0, 16.2, 26, 0.3)])
    m.add(Dot(*SHIRE, 0.3, 'Shire', INKC, 'R', 26, big=True))
    m.add(Route([(14.6, 32.5), (14.3, 35.5), SHIRE], 0.6, 1.8, RED, 6, arrow=True), Route([(15.9, 37.6), SHIRE], 0.9, 1.9, RED, 6, arrow=True))
    return m.add(Route([(4.0, 30.5), (9.0, 34.0), (13.0, 37.4)], 1.4, 2.8, RED, 5, dashed=True, arrow=True), Badge(5.2, 31.5, 2.6, 'FROM AS FAR AS CONGO', RED, 26))
def g_uae(dur, offs):
    return Globe([(0, 38, 10, 330), (dur, 46, 17, 400)], dur, focus=[('Ethiopia', GOLD, 0.2), ('United Arab Emirates', CYAN, 0.5)],
                 arcs=[(ADDIS, DUBAI, 0.6, 1.4, GOLD)], kicker='Main buyer of Ethiopia’s gold', title='United Arab Emirates')
def m_redsea(dur, offs):
    m = Map([(0, 41.0, 11.0, 6.4, 0, 0), (dur, 41.2, 10.6, 6.8, 15, 0)], dur, kicker='All of Ethiopia’s fuel arrives via the Red Sea', title='Djibouti to Addis Ababa', rivers=0, credit=SAT)
    m.add(Dot(*DJIB, 0.3, 'Djibouti', GOLD, 'R', 26, big=True), Dot(*ADDIS, 0.6, 'Addis Ababa', GOLD, 'L', 26, big=True))
    return m.add(Route([DJIB, (9.6, 41.9), ADDIS], 0.8, 2.2, RED, 7, arrow=True))

# ---------------- plan ----------------
def ch(n, title, sfx=('whoosh', 'impact_soft')): return [(0, C(lambda d, o: chapter(n, title, d), sfx))]
V, X = ['v'], ['x']
PLAN = {
'S00': [(0, PH('GLD', lower=('Ethiopia · year to July 2026', '44 tonnes of gold produced'), coming=True)),
        (1, C(L('$5.65bn', 'from gold exports, Ethiopia’s biggest earner', GOLD, 'Ministry of Mines · 2025/26', circle=False))),
        (2, C(stampc('DECEMBER 2023', 'DEFAULT', 'Ethiopia misses a $33m bond payment', RED), ('stamp',))),
        (3, C(K('THE QUESTION', 'Where did the gold come from?', '', GOLD, 96))),
        (4, M(pm_tigray)),
        (5, PH('NBE', lower=('The buyer', 'Ethiopia’s own central bank'), coming=True)),
        (6, PH('SUN', lower=('Addis Ababa', 'One of Africa’s boldest money experiments'))),
        (7, C(punch('RESCUE, OR TRAP?', NAVY, GOLD), ('impact',)))],
'TITLE': [(0, C(title_sting, ('riser', 'impact')))],
'CH1': ch(1, 'Broke'),
'S01': [(0, PH('SKY', lower=('Addis Ababa', 'End of 2023'))),
        (1, PH('TNK', lower=('Axum, Tigray · June 2021', 'A war that may have killed 500,000+'), alt=M(lambda d, o: pm_tigray(d, o, 'A war in Tigray', '2020–2022')))),
        (2, C(L('0.7', 'months of imports covered by reserves', RED, 'IMF · 2023/24', circle=False))),
        (3, C(L('$33m', 'Eurobond coupon missed', RED, 'December 2023', circle=False))),
        (4, C(P('AFRICAN DEFAULTS SINCE 2020', [('Zambia · 2020', WHITE), ('Ghana · 2022', WHITE), ('Ethiopia · 2023', RED)]))),
        (5, C(bars_t('BIRR PER US DOLLAR · BEFORE THE FLOAT', [('Official rate', '≈57', 0.5, WHITE, 0), ('On the street', '≈ twice that', 1.0, RED, 0)], note='Approximate, 2023–24'))),
        (6, C(L('26.6%', 'average inflation', RED, 'IMF · 2023/24', circle=False))),
        (7, PH('BNK', lower=('The incentive', 'Sell on the black market, or smuggle it out'))),
        (8, M(pm_smuggle)),
        (9, C(L('4.2 t', 'gold delivered to the central bank in a whole year', WHITE, 'Ministry of Mines via The Reporter · 2023/24', circle=False)))],
'CH2': ch(2, 'The gold switch', ('whoosh', 'impact')),
'S02': [(0, C(K('THEN', 'Ethiopia did two things', '', GOLD, 100))),
        (1, PH('NBE', lower=('Step one', 'The central bank pays a premium for gold'), zoom=(1.12, 1.0))),
        (2, C(L('35–60%', 'above the world price, offered to artisanal miners', GOLD, 'From May 2023', circle=False))),
        (3, C(stampc('29 JULY 2024', 'FLOAT', 'Ethiopia lets the birr float', GOLD), ('stamp',))),
        (4, C(bars_t('BIRR PER US DOLLAR', [('Before the float', '≈57', 57/161, WHITE, 0), ('Now', '≈160', 1.0, GOLD, 1)], note='Official rate · Ethiopian Economics Association, Sept 2026'))),
        (5, C(L('$3.4bn', 'IMF programme, approved July 2024', CYAN, '48-month Extended Credit Facility', circle=False))),
        (6, C(K('THE RESULT', 'Smuggling stopped paying', '', GOLD, 100))),
        (7, C(bars_t('GOLD DELIVERED TO THE CENTRAL BANK', [('2023/24 · full year', '4.2 t', 4.2/26, WHITE, 0), ('2024/25 · first 9 months', '26 t', 1.0, GOLD, 0)], note='Ministry of Mines via The Reporter'))),
        (9, M(lambda d, o: pm_tigray(d, o, '≈10 tonnes from one region', 'First nine months of 2024/25')))],
'CH3': ch(3, 'Tigray'),
'S03': [(0, PH('TLA', lower=('Tigray', 'Northern Ethiopia'))),
        (1, C(L('≈100,000', 'small miners, producing about 2 tonnes a year', WHITE, 'Tigray officials, early 2024', circle=False))),
        (2, C(K('', 'Almost none reached the state', '', WHITE, 96))),
        (3, PH('SEN', lower=('Artisanal gold mining', 'File photo · not Tigray'))),
        (4, M(m_shire)),
        (5, C(bars_t('ONE BANK BRANCH IN SHIRE', [('Gold bought in 3 months', '$132m', 1.0, GOLD, 0), ('Tigray’s yearly budget', '≈$100m', 100/132, WHITE, 1)], note='Voice of America'))),
        (6, C(K('GETACHEW REDA · THEN TIGRAY’S INTERIM PRESIDENT', 'Not a single penny', 'What he said Tigray received, to VOA', WHITE, 96)))],
'CH4': ch(4, 'The gold pipeline', ('whoosh', 'impact')),
'S04': [(0, PH('HIK', lower=('Tigray', 'How much gold came out?'))),
        (1, C(L('≈19 t', 'delivered to the central bank’s Shire branch in 2024/25', GOLD, 'Birikti Gebremedhin, head of Tigray’s mining bureau', circle=False))),
        (2, C(L('≈39 t', 'received by the central bank nationwide, 2024/25', GOLD, 'Ministry of Mines via The Reporter', circle=False))),
        (3, M(pm_regions)),
        (4, C(Q('BIRIKTI GEBREMEDHIN · TIGRAY MINING BUREAU', 'We’re not sure how this much gold was supplied.', 'To The Reporter, August 2025'))),
        (5, M(pm_inflow)),
        (6, C(L('18,000+ kg', 'bought from Tigray in one year', GOLD, 'Internal Ministry of Mines report, via The Globe and Mail', circle=False))),
        (7, C(L('≈30×', 'Tigray’s projected legal output', RED, '', circle=False))),
        (8, C(K('INVESTIGATION · 2024–2025', 'Illegal mining at two licensed sites', 'The Globe and Mail · Bureau of Investigative Journalism', WHITE, 76))),
        (9, C(K('', 'The licence holder denies wrongdoing', '', MUTED, 72))),
        (10, C(P('REPORTED BY OFFICIALS IN TIGRAY', [('Mercury', RED), ('Cyanide', RED), ('Harm to livestock', RED)]))),
        (11, PH('CAX', lower=('Axum, Tigray · 2023', 'A region still recovering from war'))),
        (12, C(g_uae))],
'CH5': ch(5, 'The record'),
'S05': [(0, C(punch('SPECTACULAR.', NAVY, GOLD), ('impact_soft',))),
        (1, PH('CGO', lower=('2025/26', 'Exports pass $11bn, a record'))),
        (2, C(bars_t('ETHIOPIA’S EXPORTS', [('2024/25', '$8.3bn', 8.3/11, WHITE, 0), ('2025/26', '$11bn+', 1.0, GOLD, 0)], note='Government figures via Capital Ethiopia'))),
        (3, C(bars_t('GOLD EXPORTS', [('2024/25', '$3.4bn', 3.4/5.5, WHITE, 0), ('2025/26', '≈$5.5bn · +62%', 1.0, GOLD, 0)], note='Capital Ethiopia'))),
        (4, PH('BAG', lower=('Coffee', '$3.1bn, up 19%'))),
        (5, C(L('78%', 'of exports came from gold and coffee', GOLD, '2025/26', circle=False))),
        (6, C(bars_t('FOREIGN RESERVES', [('2023', '≈$2.0bn', 2/6.8, RED, 0), ('End of 2025', '≈$6.8bn', 1.0, GOLD, 1)], note='Afreximbank, African Trade Report 2026'))),
        (7, C(L('9.2%', 'IMF growth forecast for Ethiopia, 2026', GOLD, 'IMF, October 2026', circle=False))),
        (8, C(L('$8.4bn', 'of official debt restructured', CYAN, 'Global Sovereign Debt Roundtable, October 2026', circle=False))),
        (9, C(bars_t('RESERVES · MONTHS OF IMPORTS', [('2023/24', '0.7', 0.7/3.5, RED, 0), ('2025/26', '2.1', 2.1/3.5, GOLD, 0), ('IMF target, 2028', '3.5', 1.0, CYAN, 1)], note='IMF'))),
        (10, C(punch('PROBLEM SOLVED?', NAVY, WHITE), ('impact',)))],
'CH6': ch(6, 'The catch', ('whoosh', 'impact')),
'S06': [(0, PH('NBE', lower=('National Bank of Ethiopia', 'How did it pay for the gold?'))),
        (1, C(bars_t('CENTRAL BANK GOLD · YEAR TO JUNE 2025', [('Bought, incl. refining', '315.6bn birr', 1.0, RED, 0), ('Sold', '275.2bn birr', 275.2/315.6, WHITE, 1)], note='Audited accounts, via Addis Fortune'))),
        (3, C(L('57.2bn birr', 'loss on gold sales and write-downs', RED, 'NBE auditors', circle=False))),
        (4, C(K('THE AUDITORS', 'Negative equity', 'and going-concern risks if losses persist', RED, 100))),
        (5, PH('BNK', lower=('Every gold purchase', 'Paid with newly created birr'), zoom=(1.12, 1.0))),
        (6, C(L('+87%', 'central bank base money, year on year', RED, 'NBE · September 2026', circle=False))),
        (7, C(L('14.9%', 'inflation', RED, 'September 2026', circle=False))),
        (8, C(K('GHANA', 'Tried gold for reserves', 'The IMF warned about the losses', WHITE, 100))),
        (9, C(stampc('END OF 2026', 'DEADLINE', 'IMF: gold exit strategy due', CYAN), ('stamp',))),
        (10, C(P('THE IMF PLAN', [('Private banks buy the gold', CYAN), ('The premium is phased out', CYAN)]))),
        (11, C(K('NBE VICE GOVERNOR · AUGUST 2026', 'The premium stays', 'Fekadu Degafe, as reported', WHITE, 96)))],
'CH7': ch(7, 'The oil shock'),
'S07': [(0, C(K('2026', 'The world got more dangerous', '', RED, 100))),
        (1, C(L('$97', 'average oil price per barrel, July–Sept 2026 · +40%', RED, 'Ethiopian Economics Association', circle=False))),
        (2, M(m_redsea)),
        (3, C(K('EARLY MARCH 2026', 'Force majeure', 'declared by one of Ethiopia’s two fuel suppliers', RED, 100))),
        (4, C(L('286bn birr', 'to recapitalise the state fuel importer', RED, '≈ $1.8bn · June 2026', circle=False))),
        (5, C(bars_t('FUEL IMPORT BILL', [('2025/26', '$4.1bn', 4.1/4.8, WHITE, 0), ('2026/27 · IMF', '$4.8bn', 1.0, RED, 1)], note='IMF, June 2026 · retail diesel ≈ +40% since March'))),
        (6, PH('SIF', lower=('Coffee prices', 'Down about 35% since late 2025'))),
        (7, PH('GOP', lower=('Addis Ababa', 'Gold doing more of the work'))),
        (8, C(L('$4,268', 'average gold price per ounce, July–Sept 2026 · +23%', GOLD, 'Ethiopian Economics Association', circle=False))),
        (9, C(punch('ONE PRICE.', NAVY, GOLD), ('impact_soft',)))],
'CH8': ch(8, 'The verdict', ('whoosh', 'impact')),
'S08': [(0, C(K('THE VERDICT', 'Did gold save Ethiopia?', '', GOLD, 96))),
        (1, C(CK('WHAT GOLD BOUGHT', ['Reserves up', 'Smuggling down', 'Record exports'], marks=['v', 'v', 'v']))),
        (2, C(CK('WHAT IT COST', ['Central bank losses', 'Money creation, inflation', 'Gold from a post-war region'], marks=['x', 'x', 'x']))),
        (3, PH('ADD', lower=('If gold holds', 'Time to build factories and diversify'))),
        (4, C(punch('IF GOLD FALLS…', RED, WHITE), ('impact',))),
        (5, C(question))],
'END': [(0, C(endscreen, ('whoosh',)))],
}
SEQ = ['S00', 'TITLE', 'CH1', 'S01', 'CH2', 'S02', 'CH3', 'S03', 'CH4', 'S04', 'CH5', 'S05', 'CH6', 'S06', 'CH7', 'S07', 'CH8', 'S08', 'END']
SILENT = {'TITLE': 3.2, 'CH1': 2.4, 'CH2': 2.4, 'CH3': 2.4, 'CH4': 2.4, 'CH5': 2.4, 'CH6': 2.4, 'CH7': 2.4, 'CH8': 2.4, 'END': 7.0}
