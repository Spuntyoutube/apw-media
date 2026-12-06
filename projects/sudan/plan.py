# Sudan's gold war shot plan (16:9). Reuses the Russia episode's card/map helpers.
import sys, os, importlib.util
BASE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(BASE, '..', 'apw'))
from fx import *
from fx import _alpha
from foot import Foot, Over, overlays
_spec = importlib.util.spec_from_file_location('rusplan', os.path.join(BASE, '..', 'rus', 'plan.py')); R = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(R)
XMark, Pulse, punch, L, K, bars_t, at, ANTON, FootX, subscribe_extra = R.XMark, R.Pulse, R.punch, R.L, R.K, R.bars_t, R.at, R.ANTON, R.FootX, R.subscribe_extra
S = os.path.join(BASE, 'src') + '/'

SRC = {  # (x0, y0, w) crops remove channel logos, lower thirds, picture-in-picture boxes and burned text
    'AJG':  ((0.10, 0.0, 0.88), 'Footage: Al Jazeera English'),
    'AJW':  ((0.03, 0.09, 0.54), 'Footage: Al Jazeera English'),
    'KF':   ((0.10, 0.0, 0.88), 'Footage: Al Jazeera English'),
    'KV':   ((0.27, 0.15, 0.45), 'Footage: Al Jazeera English'),
    'F24F': ((0.10, 0.08, 0.62), 'Footage: RSF video via France 24'),
    'F24W': ((0.36, 0.14, 0.52), 'Footage: France 24'),
    'BUR':  ((0.25, 0.12, 0.42), 'Footage: Sudan TV via France 24'),
}
FILE = {'AJG': 'SD_AJ_GOLD', 'AJW': 'SD_AJ_GOLD', 'KF': 'SD_AJ_KORD', 'KV': 'SD_AJ_KORD', 'F24F': 'SD_F24_FASHER', 'F24W': 'SD_F24_FASHER', 'BUR': 'SD_F24_FASHER'}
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
        pop(c, 'SUDAN’S GOLD WAR', W/2, 560, 110, WHITE, t, 0.45, align='c')
        pop(c, 'WHO IS PAYING FOR IT?', W/2, 680, 76, GOLD, t, 0.75, align='c')
    return Card(dur, d)
def dossier(dur, offs):
    """profile file, no photo: name, alias, role lines appear in turn"""
    rows = [('NAME', 'Mohamed Hamdan Dagalo'), ('KNOWN AS', '“Hemedti”'), ('ROLE', 'Leader, Rapid Support Forces (RSF)'), ('ORIGIN', 'Darfur · former camel trader')]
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
            u = eout(prog(t, 0.35 + 0.35*i, 0.4)); y = 380 + i*130
            text(c, k, 380, y, 28, (90, 90, 96), u, 'ExtraBold', 0.12, safe=False, shadow=False)
            text(c, v, 380, y + 62, 56 if i < 2 else 44, INK if i != 1 else (180, 20, 20), u, 'Black', safe=False, shadow=False, maxw=W - 760)
        c.restore()
    return Card(dur, d)
def question(dur, offs):
    def d(c, t):
        pop(c, 'Should buyers of Sudan’s gold', W/2, 450, 80, WHITE, t, 0.15, align='c')
        pop(c, 'count as part of the war?', W/2, 560, 80, GOLD, t, 0.45, align='c')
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
        text(c, 'Is Russia Losing Africa?', SAFE_X + 80 + bw/2, 370 + bh/2 + 18, 46, WHITE, a, 'Black', align='c', safe=False)
        text(c, 'NEXT: AMERICA’S CONGO DEAL', W - SAFE_X - 80, 540, 40, GOLD, a, 'Black', 0.08, align='r')
        text(c, 'AFRICA POWER WATCH', W - SAFE_X - 80, 620, 54, WHITE, a, 'Black', 0.1, align='r')
        text(c, 'Subscribe for the next investigation', W - SAFE_X - 80, 680, 32, MUTED, a, 'SemiBold', align='r')
    return Card(dur, d)

# ---------------- places ----------------
KHARTOUM = (15.50, 32.56); PORTSUDAN = (19.62, 37.22); FASHER = (13.63, 25.35); OBEID = (13.18, 30.22)
JEBELAMER = (13.85, 24.05); SONGO = (9.83, 24.33); NUHUD = (12.70, 28.42); BABANUSA = (11.33, 27.81)
CAIRO = (30.04, 31.24); NDJAMENA = (12.13, 15.05); BANGUI = (4.39, 18.56); JUBA = (4.85, 31.58); ABECHE = (13.83, 20.83)
DUBAI = (25.20, 55.27); MOSCOW = (55.75, 37.62); WADMEDANI = (14.40, 33.52)
INKC = (40, 36, 30); SUDRED = (214, 48, 49)
SAT = 'Imagery: EOX Sentinel-2 cloudless 2023 (contains modified Copernicus data) · Animation: Africa Power Watch'

def pm_darfur(dur, offs):
    m = PaperMap([(0, 29.5, 15.5, 4.7, 0, 0), (dur, 26.5, 14.0, 5.2, 10, 0)], dur, focus=[('Sudan', (214, 196, 160))], lift=99, rivers=3, kicker='Western Sudan', title='Darfur',
                 labels_serif=[('Chad', 19.5, 14.5, 30, 0.3), ('Libya', 22.5, 22.5, 30, 0.3), ('South Sudan', 29.5, 7.5, 30, 0.3)])
    return m.add(Badge(13.2, 24.3, dur*0.35, 'DARFUR', RED, 40), Dot(*KHARTOUM, 0.4, 'Khartoum', INKC, 'R', 26, big=True))
def m_jebelamer(dur, offs):
    m = Map([(0, 25.0, 13.6, 5.6, 0, 0), (dur, 24.2, 13.9, 7.0, 25, 0)], dur, kicker='North Darfur · 2017 · location approximate', title='Jebel Amer gold fields', rivers=0, credit=SAT)
    m.clouds = True
    return m.add(Dot(*FASHER, 0.3, 'El Fasher', WHITE, 'R', big=True), PinDrop(*JEBELAMER, dur*0.4, 'Jebel Amer', GOLD))
def pm_control(dur, offs):
    m = PaperMap([(0, 30.0, 15.0, 4.6, 0, 0), (dur, 30.5, 15.3, 4.85, 8, 0)], dur, focus=[('Sudan', (214, 196, 160))], lift=99, rivers=3, kicker='Who holds the gold (simplified)', title='Army north and east · RSF in Darfur',
                 labels_serif=[('Egypt', 30.5, 24.5, 30, 0.3), ('Chad', 19.5, 14.5, 30, 0.3), ('South Sudan', 30.5, 7.5, 30, 0.3), ('Red Sea', 38.5, 20.5, 26, 0.3)])
    m.add(Dot(*PORTSUDAN, 0.3, 'Port Sudan', INKC, 'L', 26, big=True), Dot(*KHARTOUM, 0.4, 'Khartoum', INKC, 'L', 26))
    return m.add(Badge(19.0, 31.5, at(offs, 0, 0.2), 'ARMY', CYAN, 40), Badge(13.0, 24.0, at(offs, 1, 0.2), 'RSF', RED, 40))
def m_rsfgold(dur, offs, title='RSF-held gold areas', kick='Darfur · locations approximate', extra=False):
    m = Map([(0, 24.4, 11.9, 6.2, 0, 0), (dur, 24.2, 11.85, 6.6, 20, 0)], dur, kicker=kick, title=title, rivers=0, credit=SAT)
    m.clouds = True
    m.add(PinDrop(*JEBELAMER, 0.3, 'Jebel Amer', GOLD), PinDrop(*SONGO, 0.3 + dur*0.25, 'Songo', GOLD))
    return m
def pm_routes(dur, offs):
    m = PaperMap([(0, 29.0, 16.0, 3.9, 0, 0), (dur, 27.5, 15.0, 4.1, 8, 0)], dur, focus=[('Sudan', SUDRED)], lift=0.3, rivers=3, kicker='Smuggling routes', title='Where Sudan’s gold goes',
                 labels_serif=[('Egypt', 29.5, 26.5, 30, 0.3), ('Chad', 18.5, 16.5, 30, 0.3), ('C.A.R.', 20.5, 6.8, 28, 0.3), ('South Sudan', 30.0, 7.6, 28, 0.3)])
    t1, t2 = at(offs, 0, 0.2), at(offs, 1, 0.2)
    m.add(Dot(*CAIRO, t1, 'Cairo', INKC, 'R', 24), Route([KHARTOUM, (19.5, 31.5), (24.0, 32.6), CAIRO], t1, t1 + 1.4, INKC, 6, dashed=True, arrow=True))
    m.add(Route([FASHER, ABECHE, NDJAMENA], t2, t2 + 1.2, INKC, 6, dashed=True, arrow=True), Route([SONGO, (7.0, 21.5), BANGUI], t2 + 0.5, t2 + 1.7, INKC, 6, dashed=True, arrow=True),
          Route([SONGO, (7.5, 27.5), JUBA], t2 + 1.0, t2 + 2.2, INKC, 6, dashed=True, arrow=True))
    return m.add(Dot(*NDJAMENA, t2 + 1.0, "N’Djamena", INKC, 'L', 24), Dot(*BANGUI, t2 + 1.5, 'Bangui', INKC, 'L', 24), Dot(*JUBA, t2 + 2.0, 'Juba', INKC, 'R', 24))
def g_uae(dur, offs):
    return Globe([(0, 38, 20, 430), (dur, 45, 22, 520)], dur, focus=[('Sudan', RED, 0.2), ('United Arab Emirates', GOLD, 0.4)],
                 arcs=[(KHARTOUM, DUBAI, 0.5, 1.0, GOLD), (CAIRO, DUBAI, 0.8, 1.0, GOLD), (NDJAMENA, DUBAI, 1.0, 1.1, GOLD), (JUBA, DUBAI, 1.2, 1.0, GOLD)], kicker='Most routes end here', title='The United Arab Emirates')
def g_dubai(dur, offs):
    return Globe([(0, 35, 18, 430), (dur, 44, 21, 500)], dur, focus=[('Sudan', RED, 0.2), ('United Arab Emirates', GOLD, 0.5)], arcs=[(KHARTOUM, DUBAI, 0.6, 1.2, GOLD)],
                 kicker='Investigators say', title='Much of it ends up in Dubai')
def g_russia(dur, offs):
    return Globe([(0, 40, 35, 420), (dur, 38, 30, 480)], dur, focus=[('Russia', CYAN, 0.2), ('Sudan', RED, 0.3)], arcs=[(MOSCOW, PORTSUDAN, 0.6, 1.2, CYAN)], kicker='Russia', title='Moscow wanted a piece too')
def m_portsudan(dur, offs):
    m = Map([(0, 37.6, 19.4, 6.5, 0, 0), (dur, 37.25, 19.6, 8.0, 25, 0)], dur, kicker='Red Sea coast', title='Port Sudan', rivers=0, credit=SAT)
    return m.add(PinDrop(*PORTSUDAN, 0.4, 'Port Sudan', CYAN), Badge(19.2, 37.6, dur*0.45, 'Russian naval base deal: never ratified', GOLD, 30))
def m_fasher(dur, offs):
    m = Map([(0, 26.0, 13.5, 6.0, 0, 0), (dur, 25.4, 13.65, 7.2, 25, 0)], dur, kicker='October 2025', title='El Fasher falls to the RSF', rivers=0, credit=SAT)
    m.clouds = True
    return m.add(XMark(*FASHER, dur*0.4, 'El Fasher', 'x', 'AFTER AN 18-MONTH SIEGE'))
def m_obeid(dur, offs):
    m = Map([(0, 30.8, 13.4, 6.0, 0, 0), (dur, 30.3, 13.2, 6.9, 25, 0)], dur, kicker='North Kordofan · November 2026', title='The siege of El Obeid is broken', rivers=0, credit=SAT)
    m.clouds = True
    return m.add(XMark(*OBEID, dur*0.4, 'El Obeid', 'flag', 'SIEGE BROKEN'))

# ---------------- plan ----------------
CO = dict(coming=True)
def ch(n, title, sfx=('whoosh', 'impact_soft')): return [(0, C(lambda d, o: chapter(n, title, d), sfx))]
PLAN = {
'S00': [(0, F('AJG', 0.5, status=('SUDAN · GOLD', GOLD), coming=True)),
        (1, C(bars_t('SUDAN’S GOLD IN 2025', [('Produced (state company)', '≈70 t', 1.0, GOLD, 0), ('Official exports (central bank)', '14.7 t', 14.7/70, CYAN, 0)], note='Sudanese Mineral Resources Company · Central Bank of Sudan'))),
        (2, C(punch('WHERE DID THE REST GO?', NAVY, GOLD), ('impact_soft',))),
        (3, F('KV', 1.0, tag='KORDOFAN · 2026', coming=True)),
        (4, F('KV', 14.0, coming=True)),
        (5, C(g_dubai)),
        (6, F('AJW', 360.5, coming=True)),
        (7, C(K('', 'And right now, it’s turning.', '', GOLD, 110)))],
'TITLE': [(0, C(title_sting, ('riser', 'impact')))],
'CH1': ch(1, 'The man from Darfur'),
'S01': [(0, M(pm_darfur)),
        (1, C(dossier, ('whoosh', 'click'))),
        (2, C(K('DARFUR · 2000s', 'The Janjaweed', 'Militia accused of atrocities in Darfur', RED, 120))),
        (3, C(K('2013 · UNDER OMAR AL-BASHIR', 'The Rapid Support Forces', 'The RSF', GOLD, 110))),
        (4, M(m_jebelamer)),
        (5, C(L('≈1 t', 'of gold bars sent to Dubai in four weeks, late 2018', GOLD, 'Reuters · worth about $30 million', circle=False))),
        (6, C(K('HEMEDTI’S OFFICE', 'Denied any link to the company', '', MUTED, 100))),
        (7, F('F24F', 72.0, tag='RSF VIDEO'))],
'CH2': ch(2, 'A war paid in gold', ('whoosh', 'impact')),
'S02': [(0, C(stampc('APRIL 2023', 'WAR', 'Sudan’s army against the Rapid Support Forces', RED), ('stamp',))),
        (1, F('BUR', 101.0, tag='GEN. ABDEL FATTAH AL-BURHAN')),
        (2, C(K('THE OTHER SIDE', 'Hemedti', 'Rapid Support Forces', RED, 140))),
        (3, F('KF', 44.5, tag='ARCHIVE')),
        (4, F('AJG', 44.0)),
        (5, M(pm_control)),
        (6, M(m_rsfgold)),
        (7, F('AJW', 268.0, status=('UP TO 90% DUG BY HAND', GOLD))),
        (8, C(K('', 'That’s why the official numbers make no sense.', '', GOLD, 96))),
        (9, C(L('≈70 t', 'of gold produced in 2025', GOLD, 'Sudanese Mineral Resources Company'))),
        (10, C(L('14.7 t', 'official gold exports in 2025 · about $1.5 billion', CYAN, 'Central Bank of Sudan', circle=False))),
        (11, C(L('48–60%', 'of Sudan’s gold smuggled', RED, 'Technical estimates cited by Sudan Tribune', circle=False))),
        (12, F('AJW', 321.0)),
        (13, C(K('UK SANCTIONS · JULY 2026', '3 state-owned mining companies', 'Accused of generating gold revenue for the army', CYAN, 96))),
        (14, FX('AJG', 97.0, lambda c, t, o: subscribe_extra(c, t, 0.4)))],
'CH3': ch(3, 'Follow the gold'),
'S03': [(0, F('AJW', 256.5)),
        (1, M(pm_routes)),
        (4, C(g_uae)),
        (5, C(L('591 t', 'of illicit gold imported by the UAE in 2024', GOLD, 'Swissaid report · November 2026', circle=False))),
        (6, C(K('SWISSAID', '174 tonnes from Russia, Yemen and Sudan', 'It calls all of it conflict gold', RED, 96))),
        (7, C(stampc('JANUARY 2025', 'GENOCIDE', 'US determination: the RSF committed genocide in Darfur', RED), ('stamp',))),
        (8, F('AJW', 185.0, status=('US SANCTIONS: DUBAI GOLD FIRM', RED))),
        (9, C(K('UN EXPERTS', 'Call the UAE a powerful backer of the RSF', '', GOLD, 96))),
        (10, C(K('ABU DHABI', 'Denies it', 'Says its role in Sudan is purely humanitarian', MUTED, 120))),
        (11, C(g_russia)),
        (12, C(K('MEROE GOLD', 'Wagner-linked miner in Sudan', 'Later sanctioned by the United States', ORANGE, 110))),
        (13, M(m_portsudan))],
'CH4': ch(4, 'The turn'),
'S04': [(0, F('F24F', 80.0, tag='RSF VIDEO')),
        (1, M(m_fasher)),
        (2, C(K('YALE RESEARCHERS', 'Satellite images showed evidence of mass killings', 'El Fasher · October 2025', RED, 90))),
        (3, C(punch('THEN THE TIDE TURNED.', NAVY, WHITE), ('impact_soft',))),
        (4, M(m_obeid)),
        (5, C(L('30+', 'villages and towns retaken in Kordofan in November', GREEN, 'ACLED, via AP', circle=False))),
        (6, F('KV', 127.0, status=('RSF COMMANDERS DEFECTING', GREEN))),
        (7, C(stampc('2 DECEMBER 2026', 'QUIT', 'The UAE leaves the Quad ceasefire group', GOLD), ('stamp',))),
        (8, C(K('UAE SPOKESPERSON AFRA AL HAMELI', '“A difference in the approach, not in the objective”', '', MUTED, 84))),
        (9, M(lambda d, o: m_rsfgold(d, o, 'Still in RSF hands', 'December 2026 · locations approximate')))],
'CH5': ch(5, 'The verdict', ('whoosh', 'impact')),
'S05': [(0, C(K('THE VERDICT', 'Who is winning Sudan’s gold war?', '', GOLD, 110))),
        (1, C(punch('NOT SUDAN.', RED, WHITE), ('impact',))),
        (2, C(L('≈150,000', 'people estimated killed', RED, 'Estimates vary', circle=False))),
        (3, F('KF', 100.0, status=('14 MILLION+ FORCED FROM THEIR HOMES', GOLD))),
        (4, F('AJW', 297.0)),
        (5, F('AJG', 8.5)),
        (6, F('AJW', 345.0)),
        (7, C(K('', 'Should the countries buying Sudan’s gold be treated as part of the war?', '', GOLD, 80))),
        (8, C(question)),
        (9, C(endscreen))],
}
SEQ = ['S00', 'TITLE', 'CH1', 'S01', 'CH2', 'S02', 'CH3', 'S03', 'CH4', 'S04', 'CH5', 'S05']
SILENT = {'TITLE': 3.2, 'CH1': 2.4, 'CH2': 2.4, 'CH3': 2.4, 'CH4': 2.4, 'CH5': 2.4}
