# How Morocco became Europe's car factory — shot plan (16:9). Reuses the Russia episode's card/map helpers.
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
    'SAN': ((0.15, 0.12, 0.70), 'Footage: Caradisiac'),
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
 'TM1': 'Photo: HrAd · CC BY-SA 3.0 · Wikimedia Commons', 'TM2': 'Photo: HrAd · CC BY-SA 3.0 · Wikimedia Commons', 'TM3': 'Photo: HrAd · CC BY-SA 3.0 · Wikimedia Commons',
 'TMP': 'Photo: Hiroo Yamagata · CC BY-SA 2.0 · Wikimedia Commons', 'TMK': 'Photo: NAC · CC BY-SA 4.0 · Wikimedia Commons', 'TMC': 'Photo: NAC · CC BY-SA 4.0 · Wikimedia Commons',
 'TMA': 'Photo: Adam Cli · CC BY-SA 4.0 · Wikimedia Commons', 'MAE': 'Photo: Bertrand Soubeyrand · CC BY-SA 4.0 · Wikimedia Commons',
 'GIB': 'Image: NASA Earth Observatory · public domain', 'ISS': 'Image: NASA (ISS) · public domain',
 'CC1': 'Photo: Farid Mernissi · CC BY-SA 4.0 · Wikimedia Commons', 'CC2': 'Photo: Farid Mernissi · CC BY 4.0 · Wikimedia Commons',
 'SN1': 'File photo: Mihnea Lazăr · CC BY-SA 4.0 · Wikimedia Commons', 'SN2': 'File photo: Alexander-93 · CC BY-SA 4.0 · Wikimedia Commons',
 'P208': 'File photo: Alexander Migl · CC BY-SA 4.0 · Wikimedia Commons', 'AMI': 'File photo: Diego Delso · CC BY-SA 4.0 · Wikimedia Commons',
 'TOP': 'File photo: Alexander-93 · CC BY-SA 4.0 · Wikimedia Commons', 'GOT': 'File photo (Gotion office, Japan): Keiichi Yasu · CC BY-SA 2.0',
 'SEW': 'File photo (harness maker, Hungary): Globetrotter19 · CC BY-SA 3.0', 'KGR': 'Photo: Rachid Baya · CC BY-SA 4.0 · Wikimedia Commons',
 'KEN': 'Photo: Hakim Dahoune · public domain · Wikimedia Commons',
}
def PH(key, status=None, lower=None, zoom=(1.0, 1.10), pan=(0, 0), **kw):
    path = os.path.join(BASE, 'wm', key + '.mp4')
    def f(dur, offs): return Foot(path, 0.0, dur, crop=(0, 0, 1), credit=WM[key], zoom=zoom, pan=pan, status=status, lower=lower, **kw), [(0, 'whoosh')]
    f.kind = 'foot'; return f

# ---------------- cards ----------------
def title_sting(dur, offs):
    def d(c, t):
        a = eout(prog(t, 0.15, 0.5)); text(c, 'AN AFRICA POWER WATCH INVESTIGATION', W/2, 390, 26, GOLD, a, 'ExtraBold', 0.3, align='c')
        u = eout(prog(t, 0.3, 0.6)); c.drawRect(skia.Rect.MakeXYWH(W/2 - 380*u, 430, 760*u, 4), paint(GOLD, u))
        pop(c, 'MOROCCO', W/2, 560, 110, WHITE, t, 0.45, align='c')
        pop(c, 'EUROPE’S CAR FACTORY', W/2, 680, 76, GOLD, t, 0.75, align='c')
    return Card(dur, d)
def question(dur, offs):
    def d(c, t):
        pop(c, 'Should Europe count Morocco', W/2, 450, 76, WHITE, t, 0.15, align='c')
        pop(c, 'as part of Europe?', W/2, 560, 76, GOLD, t, 0.45, align='c')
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
        text(c, 'Ethiopia’s $12.5bn Airport', SAFE_X + 80 + bw/2, 370 + bh/2 + 18, 48, WHITE, a, 'Black', align='c', safe=False)
        text(c, 'AFRICA POWER WATCH', W - SAFE_X - 80, 620, 54, WHITE, a, 'Black', 0.1, align='r')
        text(c, 'Subscribe for the next investigation', W - SAFE_X - 80, 680, 32, MUTED, a, 'SemiBold', align='r')
    return Card(dur, d)

# ---------------- places (lat, lon) ----------------
TANGIER = (35.77, -5.81); TMED = (35.885, -5.50); PLANT = (35.735, -5.625); TARIFA = (36.01, -5.60)
KENITRA = (34.26, -6.58); AFZ = (34.24, -6.52); RABAT = (34.02, -6.84); CASA = (33.57, -7.59)
BRUSSELS = (50.85, 4.35); PARIS = (48.86, 2.35); MADRID = (40.42, -3.70); MILAN = (45.46, 9.19); BERLIN = (52.52, 13.40)
INKC = (40, 36, 30)
SAT = 'Imagery: EOX Sentinel-2 cloudless 2023 (contains modified Copernicus data) · Animation: Africa Power Watch'
MOR = (214, 196, 160); ESP = (196, 206, 222)

def pm_strait(dur, offs, title='Fourteen kilometres from Europe'):
    m = PaperMap([(0, -5.55, 35.95, 8.4, 0, 0), (dur, -5.55, 35.92, 8.7, 6, 0)], dur, focus=[('Morocco', MOR), ('Spain', ESP)], lift=99, rivers=0,
                 kicker='Strait of Gibraltar', title=title, labels_serif=[('SPAIN', -5.75, 36.45, 40, 0.3), ('MOROCCO', -5.45, 35.35, 40, 0.3)])
    m.add(Dot(*TANGIER, 0.3, 'Tangier', INKC, 'L', 28, big=True), Dot(*TARIFA, 0.5, 'Tarifa', INKC, 'R', 26))
    return m.add(Route([(35.80, -5.60), (36.00, -5.60)], 0.9, 1.6, RED, 6, arrow=True), Badge(35.80, -5.05, 1.6, '14 KM', RED, 40))
def m_strait(dur, offs):
    m = Map([(0, -5.55, 35.95, 9.6, 0, 0), (dur, -5.50, 35.92, 10.0, 15, 0)], dur, kicker='One of the busiest shipping lanes on Earth', title='Strait of Gibraltar', rivers=0, credit=SAT)
    return m.add(Ship([(35.97, -6.30), (35.95, -5.80), (35.93, -5.30), (36.0, -4.80)], 0.2, dur, WHITE, 1.0),
                 Ship([(36.02, -4.70), (35.98, -5.40), (35.96, -6.20)], 0.6, dur, WHITE, 0.9))
def m_tangermed(dur, offs, title='Tanger Med', kick='Opened 2007 · built from scratch'):
    m = Map([(0, -5.50, 35.88, 11.8, 0, 0), (dur, -5.50, 35.885, 12.6, 25, 0)], dur, kicker=kick, title=title, rivers=0, credit=SAT)
    return m.add(PinDrop(*TMED, 0.4, 'Tanger Med', GOLD))
def m_plant(dur, offs):
    m = Map([(0, -5.60, 35.76, 11.0, 0, 0), (dur, -5.62, 35.74, 11.8, 20, 0)], dur, kicker='Melloussa · opened February 2012 · location approximate', title='Renault Tangier plant', rivers=0, credit=SAT)
    return m.add(PinDrop(*PLANT, 0.4, 'Renault Tangier', GOLD))
def m_rail(dur, offs):
    m = Map([(0, -5.56, 35.81, 10.4, 0, 0), (dur, -5.56, 35.81, 10.7, 10, 0)], dur, kicker='Factory to quay · simplified', title='One machine: plant and port', rivers=0, credit=SAT)
    m.add(Dot(*PLANT, 0.2, 'Renault plant', GOLD, 'L', 26, big=True), Dot(*TMED, 0.4, 'Tanger Med', GOLD, 'R', 26, big=True))
    return m.add(Route([PLANT, (35.80, -5.57), (35.86, -5.52), TMED], 0.7, 2.2, GOLD, 7, dashed=True, arrow=True))
def pm_plants(dur, offs, kenitra_first=True):
    m = PaperMap([(0, -6.4, 34.6, 6.9, 0, 0), (dur, -6.5, 34.5, 7.1, 6, 0)], dur, focus=[('Morocco', MOR), ('Spain', ESP)], lift=99, rivers=0,
                 kicker='Morocco’s car plants', title='Three plants, two carmakers', labels_serif=[('SPAIN', -4.5, 37.3, 34, 0.3)])
    m.add(Dot(*TANGIER, 0.2, 'Tangier · Renault', INKC, 'R', 26, big=True), Dot(*RABAT, 0.4, 'Rabat', INKC, 'L', 22))
    m.add(Dot(*KENITRA, 0.6, 'Kenitra · Stellantis', RED, 'R', 28, big=True), Dot(*CASA, 0.9, 'Casablanca · Somaca', INKC, 'L', 24, big=True))
    return m
def m_kenitra(dur, offs, title='Kenitra', kick='Atlantic Free Zone · location approximate', pin='Kenitra'):
    m = Map([(0, -6.55, 34.25, 10.6, 0, 0), (dur, -6.53, 34.24, 11.4, 20, 0)], dur, kicker=kick, title=title, rivers=0, credit=SAT)
    return m.add(PinDrop(*AFZ, 0.4, pin, CYAN))
EUROPE = ['France', 'Spain', 'Portugal', 'Italy', 'Germany', 'Belgium', 'Netherlands', 'Poland', 'Austria', 'Czechia', 'Denmark', 'Ireland', 'Greece',
          'Hungary', 'Romania', 'Slovakia', 'Sweden', 'Finland', 'Bulgaria', 'Croatia', 'Slovenia', 'Luxembourg', 'Lithuania', 'Latvia', 'Estonia']
def pm_exports(dur, offs):
    m = PaperMap([(0, 1.0, 43.0, 4.35, 0, 0), (dur, 1.5, 43.5, 4.5, 6, 0)], dur, focus=[('Morocco', MOR)] + [(n, ESP) for n in EUROPE], lift=99, rivers=0,
                 kicker='Where Morocco’s cars go', title='About 85% to the European Union')
    m.add(Dot(*TANGIER, 0.2, 'Tangier', INKC, 'L', 26, big=True))
    for i, (p, lab) in enumerate([(PARIS, 'France'), (MADRID, 'Spain'), (MILAN, 'Italy'), (BERLIN, 'Germany')]):
        m.add(Route([TANGIER, p], 0.5 + 0.3*i, 1.6 + 0.3*i, GOLD, 5, arrow=True), Dot(*p, 1.4 + 0.3*i, lab, INKC, 'R', 22))
    return m.add(Badge(38.0, -2.0, 2.8, '≈85% TO THE EU', GOLD, 36))
def pm_madeineurope(dur, offs):
    inn = EUROPE + ['Norway', 'Iceland', 'Switzerland', 'United Kingdom']
    m = PaperMap([(0, 5.0, 46.0, 3.75, 0, 0), (dur, 4.0, 45.0, 3.9, 6, 0)], dur, focus=[(n, (120, 170, 220)) for n in inn] + [('Morocco', (225, 120, 110)), ('Turkey', (225, 120, 110))], lift=99, rivers=0,
                 kicker='Franco-German proposal for cars', title='Who counts as “made in Europe”')
    return m.add(Badge(47.0, 8.0, 0.8, 'COUNTS', (40, 110, 190), 40), Badge(32.0, -6.0, 1.6, 'DOES NOT COUNT', RED, 38), Badge(39.0, 35.0, 2.2, 'DOES NOT COUNT', RED, 34))
def g_brussels(dur, offs):
    return Globe([(0, -10, 30, 330), (dur, 0, 42, 400)], dur, focus=[('Morocco', GOLD, 0.2), ('Belgium', CYAN, 0.4)],
                 arcs=[(TANGIER, BRUSSELS, 0.6, 1.3, GOLD)], kicker='March 2026', title='Industrial Accelerator Act')

# ---------------- plan ----------------
def ch(n, title, sfx=('whoosh', 'impact_soft')): return [(0, C(lambda d, o: chapter(n, title, d), sfx))]
PLAN = {
'S00': [(0, F('SAN', 3.0, status=('RENAULT TANGIER PLANT', GOLD), coming=True)),
        (1, F('SAN', 18.0, status=('DACIA SANDERO · BUILT IN TANGIER', GOLD), coming=True)),
        (2, M(pm_strait)),
        (3, C(bars_t('LABOUR COST PER CAR', [('Morocco', '≈ €100', 100/1450, GOLD, 0), ('Spain', '≈ €900', 900/1450, WHITE, 1), ('France', '€1,400+', 1.0, WHITE, 1)], note='Industry estimates via Motor16'))),
        (5, PH('CC1', lower=('Morocco’s biggest export', 'Cars, ahead of phosphates'))),
        (6, C(punch('BUT THIS YEAR…', NAVY, WHITE), ('impact_soft',))),
        (7, C(P('TWO THREATS', [('Electric cars', CYAN), ('A new law in Brussels', RED)]))),
        (8, F('SAN', 6.0, coming=True))],
'TITLE': [(0, C(title_sting, ('riser', 'impact')))],
'CH1': ch(1, 'The factory next door'),
'S01': [(0, PH('GIB', lower=('Strait of Gibraltar', 'Africa and Europe, 14 km apart'), zoom=(1.0, 1.14))),
        (1, M(m_strait)),
        (2, M(m_tangermed)),
        (3, C(stampc('FEBRUARY 2012', 'TANGIER', 'Renault opens its car plant inland from the port', GOLD), ('stamp',))),
        (4, M(m_plant)),
        (5, M(m_rail)),
        (6, PH('MAE', lower=('Renault Group', '8,000 cars leave Tangier every week'))),
        (7, F('SAN', 66.0, status=('TANGER MED · CAR TERMINAL: 1 MILLION VEHICLES A YEAR', GOLD))),
        (8, C(P('TANGER MED · 2025', [('11.1 million containers', CYAN), ('161 million tonnes of cargo', GOLD), ('895,341 vehicles', WHITE)], 'A record year'))),
        (9, F('SAN', 72.0, status=('TANGER MED · BUSIEST PORT IN THE MEDITERRANEAN', CYAN))),
        (10, PH('TMP', lower=('Tanger Med', 'Opened in 2007')))],
'CH2': ch(2, 'Two carmakers', ('whoosh', 'impact')),
'S02': [(0, PH('KGR', lower=('Kenitra', 'The second car town'))),
        (1, M(pm_plants)),
        (2, C(bars_t('STELLANTIS KENITRA · CARS PER YEAR', [('Built for', '100,000', 100/535, WHITE, 0), ('By 2020', '≈200,000', 200/535, GOLD, 0), ('Target', '535,000', 1.0, CYAN, 2)], note='Stellantis · Automotive Manufacturing Solutions'))),
        (3, PH('TOP', lower=('Built at Kenitra', 'Peugeot 208 · Citroën Ami · Fiat Topolino'))),
        (4, PH('P208', lower=('Stellantis', '€1.2bn to reach 535,000 cars a year')) if os.path.exists(os.path.join(BASE, 'wm', 'P208.mp4')) else C(L('€1.2bn', 'Stellantis expansion to reach 535,000 cars a year', GOLD, 'Announced 2025', circle=False))),
        (5, F('SAN', 104.0)),
        (6, C(L('394,474', 'vehicles built by Renault Group in Morocco in 2025', GOLD, 'Renault Group Morocco', circle=False))),
        (7, PH('SN2', lower=('Renault Group, 2025', '1 in 6 of its cars sold was built in Morocco'))),
        (8, C(bars_t('RENAULT IN MOROCCO · 2025', [('Tangier', '299,395', 1.0, GOLD, 0), ('Somaca, Casablanca', '95,079', 95/299.4, WHITE, 0)], note='Renault Group Morocco'))),
        (9, C(L('82%', 'exported, to 63 countries', GOLD, 'Renault Group Morocco, 2025', circle=False))),
        (10, C(K('RENAULT’S FACTORIES', 'Morocco now out-builds Spain', 'Only France builds more', GOLD, 84))),
        (11, F('SAN', 127.0)),
        (12, C(L('≈150', 'car-industry companies in Morocco, mostly European', CYAN, 'Euronews', circle=False))),
        (13, C(L('300,000', 'jobs in the sector, according to the industry', CYAN, 'Mehdi Tazi, GCME', circle=False))),
        (14, PH('SEW', lower=('Nearly half the jobs', 'Wiring harnesses'))),
        (15, F('SAN', 131.0)),
        (16, C(bars_t('MOROCCO’S EXPORTS, 2025', [('Car industry', '159.2bn dirhams', 1.0, GOLD, 0), ('Phosphates', '99.7bn dirhams', 99.7/159.2, WHITE, 1)], note='Office des changes'))),
        (18, C(L('≈⅓', 'of everything Morocco sells abroad', GOLD, 'Car industry share of exports', circle=False)))],
'CH3': ch(3, 'Why Morocco?'),
'S03': [(0, C(K('WHY MOROCCO?', 'Not Spain, Poland or Turkey', '', GOLD, 96))),
        (1, C(punch('WAGES.', NAVY, GOLD), ('impact_soft',))),
        (2, C(L('≈ ¼', 'of the French minimum wage: typical pay of a Moroccan car worker', GOLD, 'AP, 2024 · still above most Moroccan incomes', circle=False))),
        (3, F('SAN', 141.0)),
        (4, C(CK('MOROCCO ADDED THREE THINGS', ['Free trade', 'Free zones', 'Suppliers']))),
        (5, C(CK('MOROCCO ADDED THREE THINGS', ['Free trade: EU and USA', 'Free zones', 'Suppliers'], active=0))),
        (6, C(CK('MOROCCO ADDED THREE THINGS', ['Free trade: EU and USA', 'Free zones: Tangier, Kenitra', 'Suppliers'], active=1))),
        (7, C(CK('MOROCCO ADDED THREE THINGS', ['Free trade: EU and USA', 'Free zones: Tangier, Kenitra', 'Suppliers, pulled in on purpose'], active=2))),
        (8, C(bars_t('RENAULT’S LOCAL SOURCING IN MOROCCO', [('Today', '65.5%', 0.655, GOLD, 0), ('Target, 2030', '80%', 0.80, CYAN, 0)], note='Renault Group Morocco · excluding mechanical parts'))),
        (10, F('SAN', 146.0)),
        (11, C(L('3.2 million', 'hours of training since 2011', GOLD, 'Renault’s IFMIA institute, Tangier', circle=False))),
        (12, F('SAN', 153.0)),
        (13, C(P('THE FORMULA', [('Close to Europe', GOLD), ('Cheaper than Europe', GOLD), ('Inside Europe’s trade rules', GOLD)])))],
'CH4': ch(4, 'The million-car myth', ('whoosh', 'impact')),
'S04': [(0, C(punch('LOOK CLOSELY AT 2025.', NAVY, WHITE), ('impact_soft',))),
        (1, C(K('THE HEADLINES', '“A million cars”', '“Morocco overtakes South Africa”', WHITE, 110))),
        (2, C(punch('THE DATA SAYS SOMETHING ELSE.', RED, WHITE), ('impact',))),
        (3, C(bars_t('VEHICLES BUILT IN 2025', [('Morocco', '501,965', 501.965/618.077, GOLD, 0), ('South Africa', '618,077', 1.0, WHITE, 1)], note='Figures published via NAAMSA, Automotive Trade Manual 2026'))),
        (5, C(K('THE “MILLION”', 'is target capacity, not output', '', GOLD, 100))),
        (6, C(bars_t('FINISHED CARS EXPORTED', [('2024', '537,000', 1.0, WHITE, 1), ('2025', '457,000', 457/537, RED, 1)], note='Office des changes data · −13.5% in value'))),
        (8, PH('TMK', lower=('Tanger Med', 'Container terminal'))),
        (9, C(punch('A DEEPER PROBLEM.', NAVY, GOLD), ('impact_soft',))),
        (10, C(L('≈90%', 'of Moroccan cars exported still burn petrol or diesel', RED, '2025', circle=False))),
        (11, M(pm_exports)),
        (12, C(L('≈20%', 'China’s share of the EU electric car market', CYAN, '', circle=False))),
        (13, PH('CC2', lower=('Office des changes', 'Car exports +14.5%, January–August 2026'))),
        (14, F('SAN', 27.0))],
'CH5': ch(5, 'The battery bet'),
'S05': [(0, M(lambda d, o: m_kenitra(d, o, 'Kenitra', 'Atlantic Free Zone · location approximate', 'Gotion Power Morocco'))),
        (1, C(stampc('OCTOBER 2026', 'GIGAFACTORY', 'Gotion starts up Africa’s first battery cell plant', CYAN), ('stamp',))),
        (2, PH('GOT', lower=('Gotion Power Morocco', '20 GWh a year, first phase · ≈$1.3bn'))),
        (3, PH('AMI', lower=('20 GWh', 'Enough for a few hundred thousand EVs'))),
        (4, C(L('13', 'months to put up the buildings', CYAN, 'Construction began September 2025', circle=False))),
        (5, C(L('€100m', 'African Development Bank loan', GOLD, 'Approved July 2026', circle=False))),
        (6, C(L('€480m', 'planned cathode plant: Gotion with Volkswagen’s PowerCo', CYAN, '', circle=False))),
        (7, C(P('WHAT MOROCCO HAS', [('Phosphate: for LFP batteries', GOLD), ('Cobalt: from its own mines', CYAN)]))),
        (8, C(K('THE PLAN', 'Battery here. Car here. Sell to Europe.', '', GOLD, 84))),
        (9, F('SAN', 24.0, status=('HYBRID SANDERO FOR EUROPE · END OF 2026', GOLD))),
        (10, PH('SN1', lower=('Next', 'Electric Sandero, expected around 2028'))),
        (11, C(punch('BRUSSELS.', NAVY, WHITE), ('impact',)))],
'CH6': ch(6, 'Made in Europe?'),
'S06': [(0, C(g_brussels)),
        (1, C(K('THE IDEA', 'A “European preference”', 'Public money and EU-funded schemes favour products made in Europe', GOLD, 100))),
        (2, C(K('FRANCE + GERMANY', 'A rule for cars', '', GOLD, 110))),
        (3, C(L('70%', 'of a car’s parts must be made in Europe, battery excluded', GOLD, 'Franco-German proposal', circle=False))),
        (4, M(pm_madeineurope)),
        (5, C(punch('NOT MOROCCO.', RED, WHITE), ('impact',))),
        (6, F('SAN', 99.5)),
        (7, C(K('THE ELECTRIC SANDERO', 'Where will it be built?', '', CYAN, 100))),
        (8, C(bars_t('MOROCCO–EU CAR-INDUSTRY TRADE, PER YEAR', [('Morocco → EU', '≈ €13bn', 1.0, GOLD, 0), ('EU → Morocco', '≈ €11bn', 11/13, WHITE, 0)], note='Euronews, 6 December 2026'))),
        (9, C(Q('MEHDI TAZI · PRESIDENT, GCME', 'These factories and jobs would not relocate to Europe.', 'Morocco’s car-industry group, to Euronews'))),
        (11, C(K('RENAULT', 'The rules “fail” to account for Morocco and Turkey', '', MUTED, 76))),
        (12, C(stampc('6 DECEMBER 2026', 'SPLIT', 'EU industry ministers still disagree', RED), ('stamp',))),
        (13, C(P('“TRUSTED PARTNERS” SHOULD COUNT', [('The Netherlands', CYAN), ('The Nordic countries', CYAN), ('Several eastern states', CYAN)]))),
        (14, C(K('FRANCE', 'Strictly European', '', RED, 110))),
        (15, C(K('THE COUNCIL', 'Hoping for a deal by the end of the year', '', GOLD, 84)))],
'CH7': ch(7, 'The verdict', ('whoosh', 'impact')),
'S07': [(0, C(K('THE VERDICT', 'Can Morocco stay Europe’s car factory?', '', GOLD, 96))),
        (1, C(CK('WHAT MOROCCO HAS', ['The port', 'The plants', 'The suppliers', 'A battery factory'], marks=['v', 'v', 'v', 'v']))),
        (2, F('SAN', 69.0)),
        (3, C(CK('THE RISKS', ['Output dipped in 2025', 'Nine in ten cars burn fuel', 'Its biggest customer writes the rules'], marks=['x', 'x', 'x']))),
        (4, F('SAN', 125.0)),
        (5, PH('TMC', lower=('Tanger Med', 'The port that made it possible'))),
        (6, C(punch('MOROCCO HAS NO VOTE.', RED, WHITE), ('impact',))),
        (7, C(question))],
'END': [(0, C(endscreen, ('whoosh',)))],
}
SEQ = ['S00', 'TITLE', 'CH1', 'S01', 'CH2', 'S02', 'CH3', 'S03', 'CH4', 'S04', 'CH5', 'S05', 'CH6', 'S06', 'CH7', 'S07', 'END']
SILENT = {'TITLE': 3.2, 'CH1': 2.4, 'CH2': 2.4, 'CH3': 2.4, 'CH4': 2.4, 'CH5': 2.4, 'CH6': 2.4, 'CH7': 2.4, 'END': 7.0}
