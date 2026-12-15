# Uganda: the $5.6bn pipeline and the missing oil — shot plan (16:9). Reuses the Russia episode's card helpers.
import sys, os, importlib.util
BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(BASE, '..', 'apw'))
from fx import *
from fx import _alpha
from foot import Foot, Over, overlays
_spec = importlib.util.spec_from_file_location('rusplan', os.path.join(BASE, '..', 'rus', 'plan.py')); R = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(R)
XMark, Pulse, punch, L, K, bars_t, at, ANTON, FootX, subscribe_extra = R.XMark, R.Pulse, R.punch, R.L, R.K, R.bars_t, R.at, R.ANTON, R.FootX, R.subscribe_extra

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
def Q(kick, quote, who, size=50): return lambda d, o: source(kick, quote, who, d, size=size)
def TL(k, events): return lambda d, o: timeline(k, events, d)
def HL(src, date, title, hl='', note=''): return lambda d, o: headline(src, date, title, hl, d, note)

import pro

# ---------------- photos (filled in as they arrive) ----------------
import json as _json
_CRED = os.path.join(BASE, 'wm', 'credits.json')
WM = _json.load(open(_CRED)) if os.path.exists(_CRED) else {}
def PH(key, status=None, lower=None, zoom=(1.0, 1.10), pan=(0, 0), alt=None, **kw):
    path = os.path.join(BASE, 'wm', key + '.mp4')
    if not os.path.exists(path) or key not in WM:
        if alt: return alt
        return C(K(lower[0].upper(), lower[1], '', GOLD, 84))
    def f(dur, offs): return Foot(path, 0.0, dur, crop=(0, 0, 1), credit=WM[key], zoom=zoom, pan=pan, status=status, lower=lower, **kw), [(0, 'whoosh')]
    f.kind = 'foot'; return f
def PR(build, sfx=('whoosh',)):
    def f(dur, offs): return Card(dur, build(dur)), [(0, s) for s in sfx]
    f.kind = 'card'; return f
def WD(lines, hl=(), size=118, sub=''): return PR(lambda d: pro.words(lines, dur=d, hl=hl, size=size, sub=sub), ('sub_drop',))
def OD(kick, value, sub, color=GOLD): return PR(lambda d: pro.odometer(kick, value, sub, dur=d, color=color), ('counter',))
def SL(kick, items, final=None): return PR(lambda d: pro.strike_list(kick, items, dur=d, final=final), ('whoosh',))

# ---------------- cards ----------------
def title_sting(dur, offs):
    def d(c, t):
        a = eout(prog(t, 0.15, 0.5)); text(c, 'AN AFRICA POWER WATCH INVESTIGATION', W/2, 390, 26, GOLD, a, 'ExtraBold', 0.3, align='c')
        u = eout(prog(t, 0.3, 0.6)); c.drawRect(skia.Rect.MakeXYWH(W/2 - 380*u, 430, 760*u, 4), paint(GOLD, u))
        pop(c, 'UGANDA', W/2, 560, 110, WHITE, t, 0.45, align='c')
        pop(c, 'THE MISSING OIL', W/2, 680, 76, GOLD, t, 0.75, align='c')
    return Card(dur, d)
def question(dur, offs):
    def d(c, t):
        pop(c, 'Should Uganda have built', W/2, 450, 76, WHITE, t, 0.15, align='c')
        pop(c, 'this pipeline at all?', W/2, 560, 76, GOLD, t, 0.45, align='c')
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
        text(c, 'South Africa’s Leaked Letter', SAFE_X + 80 + bw/2, 370 + bh/2 + 18, 48, WHITE, a, 'Black', align='c', safe=False)
        text(c, 'AFRICA POWER WATCH', W - SAFE_X - 80, 620, 54, WHITE, a, 'Black', 0.1, align='r')
        text(c, 'Subscribe for the next investigation', W - SAFE_X - 80, 680, 32, MUTED, a, 'SemiBold', align='r')
    return Card(dur, d)


# ---------------- places (lat, lon) ----------------
KABAALE = (1.43, 31.35); TILENGA = (2.15, 31.45); KINGF = (1.25, 30.78); KAMPALA = (0.35, 32.58); TANGA = (-5.07, 39.10)
MURCH = (2.28, 31.68); TURKANA = (2.38, 35.65); MOMBASA = (-4.04, 39.67); LINDI = (-10.0, 39.7); AGADEM = (16.4, 13.4); SEME = (6.37, 2.62)
ROUTE = [KABAALE, (0.9, 31.4), (0.1, 31.5), (-0.6, 31.45), (-1.0, 31.42), (-1.5, 31.6), (-2.4, 31.9), (-3.1, 32.5), (-3.66, 33.42), (-4.3, 34.1),
         (-4.82, 34.74), (-5.05, 35.7), (-5.35, 36.8), (-5.4, 37.9), (-5.2, 38.6), TANGA]
UGF = (232, 190, 80)

def m_route(dur, offs, kick='East African Crude Oil Pipeline · route approximate', title='1,443 km to the sea', tilt=(18, 30), z=(6.0, 6.25), center=(35.0, -2.0), lift=True):
    m = Map([(0, center[0] - 1.0, center[1] + 0.6, z[0], tilt[0], 0), (dur, center[0], center[1], z[1], tilt[1], -2)], dur, kicker=kick, title=title, dim=0.5)
    if lift: m.add(pro.Lift('Uganda', 0.2, GOLD, 10))
    m.add(Route(ROUTE, 0.4, min(3.2, dur*0.55), (255, 170, 60), 6, glow=True), pro.PipeFlow(ROUTE, min(3.2, dur*0.55)),
          Dot(*KABAALE, 0.5, 'Kabaale, Hoima', WHITE, 'L', 24, big=True), Dot(*TANGA, min(3.0, dur*0.5), 'Tanga', WHITE, 'R', 24, big=True))
    return m
def m_albertine(dur, offs):
    m = Map([(0, 31.0, 1.5, 7.2, 0, 0), (dur, 30.9, 1.7, 7.7, 30, -3)], dur, kicker='Albertine Graben · western Uganda', title='Where the oil is', dim=0.35)
    return m.add(Dot(*TILENGA, 0.9, 'Tilenga · TotalEnergies', WHITE, 'R', 24, big=True),
                 Dot(1.30, 30.88, 1.4, 'Kingfisher · CNOOC', WHITE, 'R', 24, big=True), Badge(1.75, 30.55, 2.0, 'LAKE ALBERT', CYAN, 24))
def m_landlocked(dur, offs):
    m = Map([(0, 33.5, 0.5, 4.6, 0, 0), (dur, 35.5, -1.5, 4.9, 20, 0)], dur, kicker='Uganda is landlocked', title='No coast', dim=0.5)
    return m.add(pro.Lift('Uganda', 0.3, GOLD, 10), Arc(KABAALE, TANGA, 1.0, 1.4, WHITE), Badge(-8.0, 44.0, 2.0, '1,000+ KM TO THE INDIAN OCEAN', WHITE, 26))
def m_split(dur, offs):
    m = m_route(dur, offs, 'Route approximate', '296 km in Uganda · 1,147 km in Tanzania', lift=False)
    return m.add(pro.Lift('United Republic of Tanzania', 0.6, CYAN, 6), Badge(0.6, 29.6, 1.6, 'UGANDA 296 KM', GOLD, 24), Badge(-7.6, 34.0, 2.2, 'TANZANIA 1,147 KM', CYAN, 24))
def m_victoria(dur, offs):
    m = Map([(0, 32.6, -1.6, 6.2, 10, 0), (dur, 32.4, -2.2, 6.5, 32, -2)], dur, kicker='The route skirts Lake Victoria’s basin', title='≈230 rivers crossed', dim=0.45)
    return m.add(Route(ROUTE, 0.3, 2.4, (255, 170, 60), 6, glow=True), pro.PipeFlow(ROUTE, 2.4), Badge(-1.0, 33.2, 1.2, 'LAKE VICTORIA', CYAN, 26),
                 Badge(-4.6, 30.6, 2.2, '≈400 KM THROUGH THE BASIN', GOLD, 24))
def m_region(dur, offs):
    m = Map([(0, 35.5, -2.0, 4.4, 0, 0), (dur, 36.0, -2.5, 4.6, 22, 0)], dur, kicker='East Africa’s oil and gas race', title='Three countries, three bets', dim=0.5)
    return m.add(Dot(*TURKANA, 0.5, 'Kenya · Turkana oil (trucked)', WHITE, 'R', 24, big=True), Route([TURKANA, (0.5, 37.6), (-2.0, 38.6), MOMBASA], 0.8, 2.2, WHITE, 4, dashed=True),
                 Dot(*KABAALE, 1.6, 'Uganda · Lake Albert oil', GOLD, 'L', 24, big=True), Route(ROUTE, 1.8, 3.4, (255, 170, 60), 5),
                 Dot(*LINDI, 2.6, 'Tanzania · LNG plan', CYAN, 'R', 24, big=True))
def m_niger(dur, offs):
    m = Map([(0, 8.0, 12.0, 4.6, 0, 0), (dur, 7.5, 11.0, 4.9, 24, 0)], dur, kicker='Niger–Benin pipeline · completed 2024', title='Stopped by a border row', dim=0.5)
    return m.add(pro.Lift('Niger', 0.3, GOLD, 8), Route([AGADEM, (13.5, 8.5), (11.0, 4.0), (9.0, 2.7), SEME], 0.6, 2.4, (255, 170, 60), 6), Dot(*SEME, 2.2, 'Sèmè, Benin', WHITE, 'R', 24, big=True),
                 Badge(20.0, 8.5, 3.0, 'EXPORTS HALTED · 2024', RED, 26))

# ---------------- plan ----------------
def ch(n, title, sfx=('whoosh', 'impact_soft')): return [(0, C(lambda d, o: chapter(n, title, d), sfx))]
PLAN = {
'S00': [(0, C(HL('CAPITAL FM · VIA ALLAFRICA', '2 December 2026', 'President Ruto switches on Kenya’s first commercial crude oil production in Turkana', 'first commercial crude oil'), ('whoosh',))),
        (1, PH('TUR', lower=('Turkana, Kenya', 'Oil found 2012 · flowing 2026'))),
        (2, WD(['Uganda found oil', 'in 2006.'], hl=('2006.',))),
        (3, M(lambda d, o: m_route(d, o, title='$5.6 billion · 1,443 km'))),
        (4, OD('EACOP pipeline complete', '94%', 'joint statement of Uganda and Tanzania · 18 Nov 2026')),
        (5, C(punch('ZERO BARRELS.', RED, WHITE), ('impact',))),
        (6, C(P('TWO DATES', [('Minister: December 2026', GOLD), ('Regulators: June 2027', RED)]))),
        (7, WD(['Where is', 'Uganda’s oil?'], hl=('oil?',)))],
'TITLE': [(0, C(title_sting, ('riser', 'impact')))],
'CH1': ch(1, 'The oil'),
'S01': [(0, M(m_albertine)),
        (1, OD('Oil in place · Albertine Graben', '6.65 BILLION', 'barrels · about 1.65 billion thought recoverable')),
        (2, C(P('TWO PROJECTS', [('Tilenga · TotalEnergies', GOLD), ('Kingfisher · CNOOC', CYAN)]))),
        (3, PH('MUR', lower=('Murchison Falls National Park', 'Tilenga lies largely inside it'))),
        (4, PH('ALB', lower=('Lake Albert', 'Kingfisher sits on its shore'))),
        (5, C(L('230,000', 'barrels a day · combined peak', GOLD, 'Tilenga + Kingfisher', circle=False))),
        (6, M(m_landlocked)),
        (7, WD(['So the oil', 'needs a way out.'], hl=('out.',)))],
'CH2': ch(2, 'The pipeline', ('whoosh', 'impact')),
'S02': [(0, C(K('EACOP', 'East African Crude Oil Pipeline', '', GOLD, 96))),
        (1, M(m_route)),
        (2, M(m_split)),
        (3, WD(['It is', 'unusual.'], hl=('unusual.',))),
        (4, C(L('≈40°C', 'Uganda’s waxy crude turns solid below this', RED, 'EACOP · pour point', circle=False))),
        (5, PR(lambda d: pro.pipe_section(d), ('whoosh',))),
        (6, C(K('WHEN IT RUNS', 'The world’s longest heated crude pipeline', '', GOLD, 84))),
        (7, C(L('216,000', 'barrels a day · rising to 246,000', GOLD, 'Six pumping stations', circle=False))),
        (8, C(bars_t('EACOP OWNERS', [('TotalEnergies', '62%', 0.62, GOLD, 0), ('UNOC (Uganda)', '15%', 0.15, WHITE, 0), ('TPDC (Tanzania)', '15%', 0.15, WHITE, 0), ('CNOOC', '8%', 0.08, CYAN, 0)])))],
'CH3': ch(3, 'The promises'),
'S03': [(0, PH('HOI', lower=('Hoima, western Uganda', 'Waiting for first oil'), alt=C(K('UGANDA', 'Waiting for first oil', '', GOLD, 110)))),
        (1, SL('FIRST OIL · EARLY TARGETS', ['≈2018', '≈2020'])),
        (2, C(stampc('FEBRUARY 2022', 'GO-AHEAD', 'Final investment decision · first oil promised for 2025', GOLD), ('stamp',))),
        (3, C(K('OCTOBER 2023 · ENERGY MINISTER TO PARLIAMENT', '“On track”', 'for first oil by the end of 2025', WHITE, 110))),
        (4, SL('THEN IT SLIPPED', ['End of 2025', 'June 2026', 'July 2026'])),
        (5, SL('PIPELINE OPENING', ['1 October 2026'], final='MISSED')),
        (6, C(L('JUNE 2027', 'commercial production · officials told Parliament', RED, 'September 2026', circle=False))),
        (7, C(K('THE REGULATOR BLAMED', 'The war in Iran', 'Metering, electrical and telecoms parts held up in Middle East supply chains', RED, 96))),
        (8, PH('KLA', lower=('Kampala · 25 November 2026', 'Energy Minister Monica Musenero'), alt=C(K('25 NOVEMBER 2026', 'The minister speaks', '', GOLD, 100)))),
        (9, C(Q('MONICA MUSENERO · ENERGY MINISTER', 'We’ve been chasing first oil. We can’t be chasing it forever.', '25 November 2026')))],
'CH4': ch(4, 'Where it stands', ('whoosh', 'impact')),
'S04': [(0, C(K('DECEMBER 2026', 'Where things stand', '', GOLD, 110))),
        (1, OD('EACOP complete', '94%', 'Museveni & Samia Suluhu Hassan · 18 Nov 2026')),
        (2, C(Q('PIPELINE OFFICIAL · VIA THE OBSERVER', 'The pipeline is generally ready; it is under nitrogen preservation.', 'December 2026'))),
        (3, C(CK('STILL OUTSTANDING (AUTUMN 2026)', ['Pump stations 3 and 4', 'Electrical & security systems', 'Operating permits']))),
        (4, C(bars_t('HOW FINISHED · OCTOBER 2026', [('EACOP pipeline', '92%+', 0.94, GOLD, 0), ('Kingfisher · CNOOC', '90%', 0.90, CYAN, 0), ('Tilenga · TotalEnergies', '78%', 0.78, RED, 0)], note='Figures given to Parliament'))),
        (5, C(L('25,000', 'barrels a day · Kingfisher’s expected start', CYAN, 'Not enough for commercial production', circle=False))),
        (6, PH('TNK', lower=('Crude tanker · file photo', 'A Suezmax holds ≈1 million barrels'), alt=C(L('40 days', 'to fill one tanker at 25,000 b/d', WHITE, 'A Suezmax holds ≈1 million barrels', circle=False)))),
        (7, C(K('ACCORDING TO UGANDAN MEDIA', '“No December activity”', 'at the regulator to support the minister’s date', RED, 96))),
        (8, C(L('$300m', 'extra spending sought · linked to Uganda’s 15% stake', RED, 'Unconfirmed reports · who pays is unresolved', circle=False)))],
'CH5': ch(5, 'The money'),
'S05': [(0, WD(['Follow', 'the money.'], hl=('money.',))),
        (1, C(bars_t('EACOP COST', [('At approval · 2022', '$3.6bn', 3.6/5.6, WHITE, 0), ('Now', '$5.6bn', 1.0, RED, 1)], note='+55% · IEEFA'))),
        (2, C(K('MORE THAN 20 BANKS', 'Walked away', 'including Barclays and Deutsche Bank', RED, 120))),
        (3, C(P('MARCH 2025 · FIRST LOANS CLOSE', [('Afreximbank', GOLD), ('Standard Bank', GOLD), ('Stanbic Uganda', GOLD), ('KCB', GOLD)]))),
        (4, OD('Oil money in this year’s budget', '$380 MILLION', 'Ush 1.44 trillion · budget 2026/27')),
        (5, C(stampc('MID-2027', 'DELAYED', 'first commercial production', RED), ('stamp',))),
        (6, C(L('>25%', 'of government revenue goes on interest', RED, 'S&P · heading towards 30%', circle=False))),
        (7, PH('BOU', lower=('Bank of Uganda, Kampala', 'Emergency rate rise to 12% · October 2026'), alt=C(L('12%', 'central bank rate · emergency hike, Oct 2026', RED, '+2.25 points', circle=False)))),
        (8, C(L('$1.5–2.5bn', 'a year for the government · once oil flows', GOLD, 'Petroleum Authority of Uganda', circle=False)))],
'CH6': ch(6, 'The cost', ('whoosh', 'impact')),
'S06': [(0, PH('FARM', lower=('Western Uganda', 'Farmland on the oil route'), alt=C(K('THE HIDDEN COST', 'Not in the budget', '', RED, 110)))),
        (1, C(L('100,000+', 'people affected in Uganda and Tanzania', RED, 'Rights groups · land and livelihoods', circle=False))),
        (2, C(K('SOME FAMILIES SAY', 'Too little, and pressure to accept', 'Compensation disputes documented by AFIEGO', WHITE, 84))),
        (3, C(Q('DIANA NABIRUMA · AFIEGO', 'The EACOP is not just displacing people from their land — it is displacing them from their dignity and future.', 'Yale Environment 360 · 2026', 36))),
        (4, PH('MUR', lower=('Murchison Falls', '≈40 km of new roads for Tilenga · satellite analysis'), zoom=(1.12, 1.0))),
        (5, M(m_victoria)),
        (6, OD('Estimated CO₂ from burning the oil', '379 MILLION', 'tonnes over 25 years · Climate Accountability Institute', RED)),
        (7, PH('ELE', lower=('Murchison Falls', 'TotalEnergies: footprint “as compact as possible”'), alt=C(K('TOTALENERGIES SAYS', 'Footprint “as compact as possible”', 'and it funds forest and wildlife programmes', CYAN, 84)))),
        (8, C(K('UN EXPERTS · 2023', '“A pattern of intimidation”', 'and harassment of the project’s critics', RED, 96)))],
'CH7': ch(7, 'The bigger picture'),
'S07': [(0, WD(['A bigger', 'race.'], hl=('race.',))),
        (1, M(m_region)),
        (2, PH('MBS', lower=('Mombasa, Kenya', 'Kenya’s first crude goes by road'), alt=C(K('KENYA', 'Oil by truck', 'Turkana to Mombasa', WHITE, 110)))),
        (3, C(L('$42bn', 'Tanzania LNG plan · no final decision yet', CYAN, 'Shell · Equinor · ExxonMobil · TPDC', circle=False))),
        (4, M(m_niger)),
        (5, WD(['Only as strong as', 'the politics along it.'], hl=('politics',), size=100)),
        (6, C(bars_t('VALUE OF UGANDA’S OIL TO THE STATE', [('Base case', '100%', 1.0, GOLD, 0), ('Faster transition', '−37%', 0.63, WHITE, 0), ('Net zero path', '−53%', 0.47, RED, 0)], note='IEEFA, 2026'))),
        (7, PH('REF', lower=('Oil refinery · file photo', 'Hoima refinery: 60,000 b/d · still no final decision'), alt=C(L('60,000', 'barrels a day · planned Hoima refinery', WHITE, 'Still no final investment decision', circle=False))))],
'CH8': ch(8, 'The verdict', ('whoosh', 'impact')),
'S08': [(0, C(K('THE VERDICT', 'Will the oil flow?', '', GOLD, 110))),
        (1, WD(['Almost certainly,', 'yes.'], hl=('yes.',))),
        (2, C(P('THE REAL QUESTIONS', [('When?', GOLD), ('For whom?', GOLD)]))),
        (3, C(L('21 years', 'from discovery to first oil · if mid-2027', GOLD, '2006 → 2027', circle=False))),
        (4, C(L('+$2bn', 'rise in the pipeline’s cost since 2022', RED, '$3.6bn → $5.6bn', circle=False))),
        (5, PH('TAN', lower=('Tanga, Tanzania', 'Where Uganda’s oil is meant to reach the sea'), alt=M(lambda d, o: m_route(d, o, 'A shrinking window', 'Sell oil while the world still wants it')))),
        (6, PH('KLA', lower=('Kampala', 'Goal: upper-middle income by 2040'), zoom=(1.12, 1.0), alt=C(K('THE GOAL', 'Upper-middle income by 2040', '', GOLD, 96)))),
        (7, WD(['It depends on the money,', 'not the pipe.'], hl=('money,',), size=100)),
        (8, C(question))],
'END': [(0, C(endscreen, ('whoosh',)))],
}
SEQ = ['S00', 'TITLE', 'CH1', 'S01', 'CH2', 'S02', 'CH3', 'S03', 'CH4', 'S04', 'CH5', 'S05', 'CH6', 'S06', 'CH7', 'S07', 'CH8', 'S08', 'END']
SILENT = {'TITLE': 3.2, 'CH1': 2.4, 'CH2': 2.4, 'CH3': 2.4, 'CH4': 2.4, 'CH5': 2.4, 'CH6': 2.4, 'CH7': 2.4, 'CH8': 2.4, 'END': 7.0}
