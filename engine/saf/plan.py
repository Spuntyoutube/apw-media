# South Africa's leaked "Doral Accords" letter — shot plan (16:9). Reuses the Russia episode's card helpers.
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

# ---------------- Wikimedia Commons photos (Ken Burns stills) ----------------
WM = {
 'UNI': 'Photo: Ruby D-Brown · CC BY 4.0 · Wikimedia Commons', 'WH': 'Photo: David Everett Strickler · Unsplash',
 'PLT': 'Photo: Ryanj93 · CC BY-SA 4.0 · Wikimedia Commons', 'LON': 'Photo: JMK · CC BY-SA 3.0 · Wikimedia Commons',
 'CHR': 'Photo: Kevin Walsh · CC BY 2.0 · Wikimedia Commons', 'SME': 'Photo: JMK · CC BY-SA 3.0 · Wikimedia Commons',
 'MNG': 'Photo: James St. John · CC BY 2.0 · Wikimedia Commons', 'PTN': 'Photo: Alchemist-hp · FAL · Wikimedia Commons',
 'LNG': 'File photo: JoachimKohler-HB · CC BY-SA 4.0 · Wikimedia Commons', 'DUR': 'File photo: @film002 · Unsplash',
 'PAR': 'Photo: Dietmar Rabich · CC BY-SA 4.0 · Wikimedia Commons', 'JHB': 'Photo: Mark Hillary · CC BY 2.0 · Wikimedia Commons',
 'FRU': 'File photo: Devon Janse van Rensburg · Unsplash', 'DOR': 'Photo: Andreas Sandberg · CC BY-SA 3.0 · Wikimedia Commons',
 'RBC': 'Photo: Ossewa · CC BY-SA 4.0 · Wikimedia Commons', 'BIC': 'Image: NASA/METI/AIST/Japan Space Systems · public domain',
}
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
        pop(c, 'SOUTH AFRICA', W/2, 560, 110, WHITE, t, 0.45, align='c')
        pop(c, 'THE LEAKED LETTER', W/2, 680, 76, GOLD, t, 0.75, align='c')
    return Card(dur, d)
def question(dur, offs):
    def d(c, t):
        pop(c, 'Should South Africa trade', W/2, 450, 76, WHITE, t, 0.15, align='c')
        pop(c, 'its minerals for a deal?', W/2, 560, 76, GOLD, t, 0.45, align='c')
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
        text(c, 'Ethiopia’s Gold Gamble', SAFE_X + 80 + bw/2, 370 + bh/2 + 18, 48, WHITE, a, 'Black', align='c', safe=False)
        text(c, 'AFRICA POWER WATCH', W - SAFE_X - 80, 620, 54, WHITE, a, 'Black', 0.1, align='r')
        text(c, 'Subscribe for the next investigation', W - SAFE_X - 80, 680, 32, MUTED, a, 'SemiBold', align='r')
    return Card(dur, d)

# ---------------- places (lat, lon) ----------------
PRETORIA = (-25.75, 28.19); JOBURG = (-26.20, 28.05); CAPETOWN = (-33.92, 18.42); DURBAN = (-29.86, 31.03); RBAY = (-28.78, 32.04)
RUSTENBURG = (-25.67, 27.24); STEELPOORT = (-24.73, 30.20); HOTAZEL = (-27.20, 22.96); SECUNDA = (-26.55, 29.17)
TEMANE = (-21.75, 35.05); MAPUTO = (-25.97, 32.57); WASHINGTON = (38.90, -77.04); MIAMI = (25.81, -80.36); BEIJING = (39.90, 116.40)
SABINE = (29.73, -93.87)
INKC = (40, 36, 30)
SAF = (214, 196, 160); MOZF = (196, 206, 222); GOLDF = (232, 190, 80); REDF = (225, 120, 110)

def pm_minerals(dur, offs, title='Where the metals are', kick='South Africa · mineral fields (approximate)'):
    m = PaperMap([(0, 25.2, -28.6, 5.9, 0, 0), (dur, 25.8, -27.9, 6.3, 5, 0)], dur, focus=[('South Africa', SAF, 0.2)], lift=99, rivers=0,
                 kicker=kick, title=title, labels_serif=[('SOUTH AFRICA', 23.0, -31.2, 40, 0.3), ('BOTSWANA', 23.6, -22.4, 24, 0.5), ('NAMIBIA', 17.4, -24.5, 24, 0.5)])
    m.add(Dot(*CAPETOWN, 0.4, 'Cape Town', INKC, 'R', 22), Dot(*PRETORIA, 0.5, 'Pretoria', INKC, 'R', 22))
    return m.add(Badge(-24.3, 28.6, 0.9, 'BUSHVELD: PLATINUM · CHROME · VANADIUM', GOLD, 26),
                 Badge(-27.0, 22.9, 1.5, 'KALAHARI: MANGANESE', WHITE, 26))
def g_dc(dur, offs):
    return Globe([(0, 25, -24, 330), (dur, -40, 8, 330)], dur, focus=[('South Africa', GOLD, 0.2), ('United States of America', CYAN, 0.6)],
                 arcs=[(PRETORIA, WASHINGTON, 0.8, 1.6, GOLD)], kicker='Pretoria’s envoy writes to the White House', title='The letter')
def g_china(dur, offs):
    return Globe([(0, 40, -18, 300), (dur, 80, 6, 330)], dur, focus=[('South Africa', GOLD, 0.2), ('China', RED, 0.5)],
                 arcs=[(PRETORIA, BEIJING, 0.6, 1.5, RED)], kicker='South Africa’s largest trading partner', title='China')
def pm_gas(dur, offs):
    m = PaperMap([(0, 31.0, -24.4, 6.1, 0, 0), (dur, 31.4, -24.0, 6.35, 5, 0)], dur, focus=[('South Africa', SAF, 0.15), ('Mozambique', GOLDF, 0.4)], lift=99, rivers=0,
                 kicker='Piped gas from Mozambique', title='South Africa’s gas lifeline',
                 labels_serif=[('MOZAMBIQUE', 36.6, -17.6, 28, 0.4), ('SOUTH AFRICA', 25.6, -29.2, 30, 0.3)])
    m.add(Dot(*TEMANE, 0.5, 'Pande–Temane gas fields', INKC, 'R', 22, big=True), Dot(*SECUNDA, 0.7, 'Secunda', INKC, 'L', 22, big=True))
    return m.add(Route([TEMANE, (-23.6, 33.4), (-25.2, 31.6), SECUNDA], 0.9, 2.4, GOLD, 6, arrow=True), Badge(-27.6, 36.0, 2.6, 'SUPPLY DECLINING · ‘GAS CLIFF’ ≈2028', RED, 26))
def g_lng(dur, offs):
    return Globe([(0, -70, 20, 320), (dur, 0, -15, 300)], dur, focus=[('United States of America', CYAN, 0.2), ('South Africa', GOLD, 0.5)],
                 arcs=[(SABINE, RBAY, 0.7, 1.8, CYAN)], kicker='Proposed in the letter · up to 3 Mt a year for 20 years', title='US gas to South Africa')

# ---------------- plan ----------------
def ch(n, title, sfx=('whoosh', 'impact_soft')): return [(0, C(lambda d, o: chapter(n, title, d), sfx))]
PLAN = {
'S00': [(0, C(HL('MINING WEEKLY · REUTERS', '11 December 2026', 'South Africa offers US minerals deal, LNG buys to reset ties, FT reports', 'minerals deal'), ('whoosh',))),
        (1, C(P('FIRST CALL FOR AMERICA', [('Platinum', GOLD), ('Chrome', GOLD), ('Manganese', GOLD), ('Vanadium', GOLD)]))),
        (2, C(L('$31bn', 'of American gas, over 20 years', CYAN, 'As reported by the Financial Times', circle=False))),
        (3, C(P('IN RETURN', [('A seat at Trump’s G20', WHITE), ('More time on duty-free trade', WHITE)]))),
        (4, C(punch('ONE PROBLEM.', RED, WHITE), ('impact',))),
        (5, PH('UNI', lower=('Pretoria', 'The government says it never approved it'), coming=True)),
        (6, M(pm_minerals))],
'TITLE': [(0, C(title_sting, ('riser', 'impact')))],
'CH1': ch(1, 'The letter'),
'S01': [(0, PH('WH', lower=('Washington', 'South Africa’s envoy: Roelf Meyer'))),
        (1, C(K('ROELF MEYER · EARLY 1990s', 'Chief negotiator', 'for the apartheid government, in the talks that ended white minority rule', WHITE, 110))),
        (2, M(g_dc)),
        (3, PH('DOR', lower=('Trump National Doral, Miami', 'Venue of the 2026 G20 summit'))),
        (4, C(K('', 'The terms, as reported', '', GOLD, 100))),
        (5, C(CK('A US RIGHT OF FIRST OFFER ON', ['Chrome', 'Manganese', 'Vanadium', 'Platinum-group metals']))),
        (6, PH('LNG', lower=('US LNG · up to 3 Mt a year', 'For 20 years · ≈$31bn'))),
        (7, C(K('ALSO OFFERED', 'Easier access for US chicken and pork', '', WHITE, 84))),
        (8, C(P('IN EXCHANGE', [('An invitation to the G20', GOLD), ('A 6-month delay before losing AGOA', GOLD)]))),
        (9, C(K('ACCORDING TO THE FT', 'Not approved by Ramaphosa or Lamola', 'Three people familiar with the matter', RED, 84)))],
'CH2': ch(2, 'How it got here', ('whoosh', 'impact')),
'S02': [(0, C(TL('HOW IT GOT HERE', [('Mar 2025', 'Ambassador expelled', RED), ('May 2025', 'Oval Office clash', RED), ('Aug 2025', '30% tariff', RED),
                                     ('Nov 2025', 'Trump skips the G20', RED), ('Nov 2026', 'AGOA cut announced', RED)]))),
        (1, C(stampc('14 MARCH 2025', 'EXPELLED', 'Ambassador Ebrahim Rasool declared persona non grata', RED), ('stamp',))),
        (2, PH('WH', lower=('May 2025', 'Ramaphosa visits the White House'), zoom=(1.12, 1.0))),
        (3, C(K('OVAL OFFICE · 21 MAY 2025', 'A video, and a false claim', 'Claims of a white “genocide” have been widely discredited', RED, 84))),
        (4, C(L('7,500', 'US refugee limit for the year · mostly for Afrikaners', RED, 'Set in October 2025', circle=False))),
        (5, C(L('30%', 'US tariff on South African goods', RED, 'From August 2025', circle=False))),
        (6, PH('JHB', lower=('Johannesburg · November 2025', 'Africa’s first G20 summit · Trump boycotts it'))),
        (7, C(stampc('1 JANUARY 2027', 'AGOA ENDS', 'for South Africa, Washington announces', RED), ('stamp',))),
        (8, C(K('WASHINGTON CITED', 'Trade barriers · corruption · foreign policy', 'Pretoria disputes the charges', WHITE, 70)))],
'CH3': ch(3, 'What America wants'),
'S03': [(0, M(lambda d, o: pm_minerals(d, o, 'Why Washington cares', 'South Africa · mineral fields (approximate)'))),
        (1, C(L('≈83%', 'of the world’s known platinum-group metal reserves', GOLD, 'USGS · Mineral Commodity Summaries 2026'))),
        (2, C(bars_t('PLATINUM MINED · 2025', [('South Africa', '≈120 t', 120/170, GOLD, 0), ('Rest of the world', '≈50 t', 50/170, WHITE, 0)], note='USGS estimates · ≈70% of world output'))),
        (3, C(L('89%', 'of the platinum America uses is imported', WHITE, 'USGS · South Africa is the biggest supplier', circle=False))),
        (4, PH('PLT', lower=('Platinum mining', 'South Africa'))),
        (5, PH('CHR', lower=('Chromitite · Bushveld Complex', '≈45% of the world’s chromium'))),
        (6, C(L('96%', 'of US chromite ore imports came from South Africa', GOLD, 'USGS · 2021–2024'))),
        (7, C(punch('NO CHROME. NO STAINLESS.', NAVY, GOLD), ('impact_soft',))),
        (8, PH('MNG', lower=('Manganese ore · Kalahari', '≈37% of world output'))),
        (9, C(L('35%', 'of US military-grade vanadium imports, 2025', GOLD, 'CSIS', circle=False)))],
'CH4': ch(4, 'The catch', ('whoosh', 'impact')),
'S04': [(0, C(K('LOOK CLOSER', 'Stranger than it sounds', '', GOLD, 100))),
        (1, C(K('JULY 2026 · NEW US TARIFFS', 'Minerals exempt', 'Platinum-group metals and critical minerals', CYAN, 110))),
        (2, C(K('A RIGHT OF FIRST OFFER', 'First to bid, not a duty to sell', '', WHITE, 84))),
        (3, C(punch('CHINA.', RED, WHITE), ('impact',))),
        (4, C(bars_t('SOUTH AFRICA’S CHROME ORE EXPORTS · AUGUST 2026', [('China', '71%', 0.71, RED, 0), ('Everyone else', '29%', 0.29, WHITE, 0)], note='SMM, from customs data'))),
        (5, M(g_china)),
        (6, PH('DUR', lower=('Export trade', 'Cutting across the biggest customer')))],
'CH5': ch(5, 'The gas'),
'S05': [(0, PH('LNG', lower=('LNG tanker', 'File photo'), zoom=(1.12, 1.0))),
        (1, C(L('<3%', 'of America’s 2025 LNG exports', CYAN, 'Energy News Beat, from EIA data', circle=False))),
        (2, C(K('WHY?', 'South Africa is running out of gas', '', RED, 96))),
        (3, M(pm_gas)),
        (4, C(stampc('≈2028', 'GAS CLIFF', 'Analysts warn piped supply from Mozambique will fall away', RED), ('stamp',))),
        (5, C(L('≈8%', 'of GDP comes from industries that depend on that gas', WHITE, 'CSIS', circle=False))),
        (6, C(bars_t('SOUTH AFRICA’S US GAS OFFERS', [('May 2025 · 10 years', '$9–12bn', 12/31, WHITE, 0), ('Meyer letter · 20 years', '≈$31bn', 1.0, CYAN, 1)], note='As reported'))),
        (8, M(g_lng))],
'CH6': ch(6, 'The backlash', ('whoosh', 'impact')),
'S06': [(0, PH('UNI', lower=('Pretoria', 'The leak lands'), zoom=(1.12, 1.0))),
        (1, C(K('RONALD LAMOLA · FOREIGN MINISTER', 'Not approved', 'by the government', RED, 120))),
        (2, C(K('LAMOLA ON MEYER', '“Not mandated”', 'He says Meyer committed to getting a mandate in future', WHITE, 100))),
        (3, C(Q('ROELF MEYER · TO DAILY MAVERICK', 'An informal note to float ideas … not a binding offer.', 'December 2026'))),
        (4, PH('PAR', lower=('Parliament, Cape Town', 'Committee: “undiplomatic conduct”'))),
        (5, C(Q('SAFTU · TRADE UNION FEDERATION', 'Deeply disturbing and potentially disastrous.', 'December 2026'))),
        (6, C(Q('BLACK BUSINESS COUNCIL', 'No ambassador has the authority to make commitments affecting the country’s strategic economic interests.', 'December 2026', 44))),
        (7, C(K('THE EFF', 'Remove him', 'if he acted without a mandate', RED, 120))),
        (8, C(K('OFFICIALS AND MINING EXECUTIVES · VIA THE FT', '“Legally impossible and politically toxic”', '', RED, 66))),
        (9, C(Q('RONALD LAMOLA', 'The US is a strategic partner, and we remain open to dialogue.', 'December 2026')))],
'CH7': ch(7, 'The bigger fight'),
'S07': [(0, C(K('UNDERNEATH THE SCANDAL', 'A bigger question', '', GOLD, 110))),
        (1, C(K('', 'Who processes Africa’s minerals?', '', GOLD, 96))),
        (2, C(K('BENEFICIATION AT SOURCE', 'Refine at home', 'Lamola: South Africa is “uncompromising” on it', GOLD, 110))),
        (3, C(stampc('JUNE 2026', 'EXPORT TAX', 'Trade ministry proposes a tax and a quota on chrome', GOLD), ('stamp',))),
        (4, PH('SME', lower=('Ferrochrome smelter, Lydenburg', 'Where chrome ore becomes ferrochrome'))),
        (5, C(L('900%+', 'rise in electricity prices since 2008', RED, 'Minerals Council South Africa', circle=False))),
        (6, C(bars_t('FERROCHROME FURNACES', [('Operating', '11', 11/66, RED, 0), ('Total', '66', 1.0, WHITE, 0)], note='CSIS, before a 2026 power-tariff cut'))),
        (7, C(K('LATE 2025', 'One manganese smelter left', 'Transalloys', RED, 96))),
        (8, PH('LON', lower=('Platinum concentrator, Marikana', 'Ship raw ore, or add value at home?'))),
        (9, C(P('ALSO IN TALKS · TRADE MINISTER PARKS TAU', [('China', WHITE), ('European Union', WHITE), ('United Kingdom', WHITE)])))],
'CH8': ch(8, 'The verdict', ('whoosh', 'impact')),
'S08': [(0, C(K('THE VERDICT', 'So what happens now?', '', GOLD, 96))),
        (1, PH('DOR', lower=('Doral · 14 December 2026', 'The G20 meets without South Africa'), zoom=(1.12, 1.0))),
        (1.55, C(Q('DONALD TRUMP · MIAMI', 'No, not at all.', 'Asked if he regretted excluding South Africa', 60))),
        (2, C(stampc('1 JANUARY 2027', 'AGOA ENDS', 'unless Washington changes course', RED), ('stamp',))),
        (3, PH('FRU', lower=('Farm exports', 'AGOA: ≈$1.7bn of exports in 2025'))),
        (4, C(bars_t('SOUTH AFRICA’S EXPORTS TO THE US · 2025', [('All goods', '≈$16bn', 1.0, WHITE, 0), ('Under AGOA', '≈$1.7bn', 1.7/16, RED, 0)], note='Daily Maverick · Billionaires.Africa'))),
        (5, C(K('THE LETTER', 'Shows the pressure', 'on Pretoria', WHITE, 110))),
        (6, C(punch('THE GROUND.', NAVY, GOLD), ('impact',))),
        (7, PH('PTN', lower=('Platinum', 'The world needs it. South Africa has most of it.'), alt=M(lambda d, o: pm_minerals(d, o, 'South Africa’s strongest card', 'Platinum · chrome · manganese')))),
        (8, C(question))],
'END': [(0, C(endscreen, ('whoosh',)))],
}
SEQ = ['S00', 'TITLE', 'CH1', 'S01', 'CH2', 'S02', 'CH3', 'S03', 'CH4', 'S04', 'CH5', 'S05', 'CH6', 'S06', 'CH7', 'S07', 'CH8', 'S08', 'END']
SILENT = {'TITLE': 3.2, 'CH1': 2.4, 'CH2': 2.4, 'CH3': 2.4, 'CH4': 2.4, 'CH5': 2.4, 'CH6': 2.4, 'CH7': 2.4, 'CH8': 2.4, 'END': 7.0}
