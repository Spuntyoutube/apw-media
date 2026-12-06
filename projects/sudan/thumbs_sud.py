# YouTube thumbnails (1280x720) from real video frames: one subject, 2-3 huge words, one accent device, bottom-right kept clear.
import os, sys, math, skia, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'apw'))
from apw import country_path
W, H = 1280, 720
D = os.path.dirname(os.path.abspath(__file__))
ANTON = skia.Typeface.MakeFromFile('/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf')
ARCH = skia.Typeface.MakeFromFile('/usr/share/fonts/truetype/google-fonts/ofl/archivoblack/ArchivoBlack-Regular.ttf')
YEL, RED, WHITE, GREEN, BLACK = (255, 214, 0), (230, 30, 40), (255, 255, 255), (0, 200, 90), (0, 0, 0)
def col(c, a=1.0): return skia.Color4f(c[0]/255, c[1]/255, c[2]/255, a)
def P(c, a=1.0, stroke=0, blur=0):
    p = skia.Paint(AntiAlias=True, Color4f=col(c, a))
    if stroke: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(stroke); p.setStrokeJoin(skia.Paint.kRound_Join)
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    return p

def bg(c, frame, crop, grade=(1.15, 1.25)):
    """crop=(x0,y0,x1,y1) fractions of the frame, scaled to cover 16:9"""
    img = skia.Image.open(os.path.join(D, 'fr', frame)); iw, ih = img.width(), img.height()
    x0, y0, x1, y1 = crop; src = skia.Rect.MakeLTRB(x0*iw, y0*ih, x1*iw, y1*ih)
    sw, sh = src.width(), src.height(); tgt = W/H
    if sw/sh > tgt: d = (sw - sh*tgt)/2; src = skia.Rect.MakeLTRB(src.left() + d, src.top(), src.right() - d, src.bottom())
    else: d = (sh - sw/tgt)/2; src = skia.Rect.MakeLTRB(src.left(), src.top() + d, src.right(), src.bottom() - d)
    con, sat = grade; t = (1 - con)*0.5
    r, g, b = 0.2126, 0.7152, 0.0722
    m = [[(1 - sat)*r + sat, (1 - sat)*g, (1 - sat)*b], [(1 - sat)*r, (1 - sat)*g + sat, (1 - sat)*b], [(1 - sat)*r, (1 - sat)*g, (1 - sat)*b + sat]]
    mat = []
    for row in m: mat += [row[0]*con, row[1]*con, row[2]*con, 0, t]
    mat += [0, 0, 0, 1, 0]
    p = skia.Paint(); p.setColorFilter(skia.ColorFilters.Matrix(mat))
    c.drawImageRect(img, src, skia.Rect.MakeWH(W, H), skia.SamplingOptions(skia.FilterMode.kLinear), p)

def shade(c, side='L', strength=0.75):
    p = skia.Paint()
    pts = [(0, 0), (W*0.7, 0)] if side == 'L' else [(0, 0), (0, H*0.75)]
    p.setShader(skia.GradientShader.MakeLinear(pts, [col(BLACK, strength), col(BLACK, 0)]))
    c.drawRect(skia.Rect.MakeWH(W, H), p)
    v = skia.Paint(); v.setShader(skia.GradientShader.MakeRadial((W/2, H/2), W*0.75, [col(BLACK, 0), col(BLACK, 0.45)], [0.6, 1.0])); c.drawRect(skia.Rect.MakeWH(W, H), v)

def word(c, s, x, y, size, color=WHITE, tf=ANTON, outline=10, shadow=True, maxw=None):
    f = skia.Font(tf, size)
    if maxw and f.measureText(s) > maxw: f = skia.Font(tf, size*maxw/f.measureText(s))
    if shadow: c.drawString(s, x + 6, y + 8, f, P(BLACK, 0.7, blur=10))
    if outline: c.drawString(s, x, y, f, P(BLACK, 1, stroke=outline))
    c.drawString(s, x, y, f, P(color)); return f.measureText(s)

def boxword(c, s, x, y, size, box=YEL, ink=BLACK, tf=ANTON, rot=-3):
    f = skia.Font(tf, size); w = f.measureText(s); pad = size*0.18
    c.save(); c.translate(x, y); c.rotate(rot)
    r = skia.Rect.MakeXYWH(-pad, -size*0.92, w + 2*pad, size*1.12)
    c.drawRect(r.makeOffset(8, 10), P(BLACK, 0.6, blur=8)); c.drawRect(r, P(box)); c.drawString(s, 0, 0, f, P(ink)); c.restore()

def arrow(c, x0, y0, x1, y1, color=RED, w=16):
    path = skia.Path(); mx, my = (x0 + x1)/2 + (y1 - y0)*0.25, (y0 + y1)/2 - (x1 - x0)*0.25
    path.moveTo(x0, y0); path.quadTo(mx, my, x1, y1)
    c.drawPath(path, P(BLACK, 0.9, stroke=w + 10)); c.drawPath(path, P(color, 1, stroke=w))
    ang = math.atan2(y1 - my, x1 - mx); L = 50
    head = skia.Path(); head.moveTo(x1 + 18*math.cos(ang), y1 + 18*math.sin(ang))
    for s in (1, -1): head.lineTo(x1 - L*math.cos(ang - s*0.5), y1 - L*math.sin(ang - s*0.5))
    head.close(); c.drawPath(head, P(BLACK, 0.9, stroke=10)); c.drawPath(head, P(color))

def silhouette(c, name, cx, cy, size, fill=RED, label=None, mark=None):
    p = country_path(name); b = p.computeTightBounds(); k = size/max(b.width(), b.height())
    c.save(); c.translate(cx, cy); c.scale(k, k); c.translate(-b.centerX(), -b.centerY())
    c.drawPath(p, P(BLACK, 0.7, blur=14/k)); c.drawPath(p, P(fill)); c.drawPath(p, P(WHITE, 1, stroke=5/k)); c.restore()
    if label: f = skia.Font(ARCH, 30); c.drawString(label, cx - f.measureText(label)/2, cy + 12, f, P(WHITE))
    if mark:
        mx, my = mark; c.drawCircle(mx, my, 14, P(YEL)); c.drawCircle(mx, my, 14, P(BLACK, 1, stroke=4))

def save(fn, name):
    s = skia.Surface(W, H); c = s.getCanvas(); fn(c)
    s.makeImageSnapshot().save(os.path.join(D, name), skia.kPNG); print('saved', name)

# ---- Dangote ----
def dan_a(c):   # aerial refinery + "$48 BILLION" + "WORTH IT?"
    bg(c, '02.jpg', (0.0, 0.1, 0.84, 1.0)); shade(c, 'L', 0.8)
    word(c, '$48 BILLION', 60, 230, 170, WHITE, maxw=760)
    boxword(c, 'WORTH IT?', 80, 400, 130)
    for i, cc in enumerate((GREEN, WHITE, GREEN)): c.drawRect(skia.Rect.MakeXYWH(64 + i*46, 470, 46, 14), P(cc))
    f = skia.Font(ARCH, 30); c.drawString("AFRICA'S BIGGEST IPO", 64, 530, f, P(WHITE))
def dan_b(c):   # refinery tower + "OIL FROM TEXAS?" + arrow
    bg(c, '03.jpg', (0.0, 0.1, 0.80, 1.0), (1.2, 1.3)); shade(c, 'L', 0.85)
    word(c, 'OIL FROM', 56, 200, 150, WHITE)
    word(c, 'TEXAS?!', 56, 360, 170, RED)
    arrow(c, 560, 300, 860, 210, YEL)
    f = skia.Font(ARCH, 30); c.drawString("AFRICA'S BIGGEST REFINERY", 60, 430, f, P(WHITE))

# ---- Russia ----
def rus_a(c):   # Africa Corps gunner + "LOSING AFRICA?" + Mali silhouette
    bg(c, '13.jpg', (0.0, 0.0, 0.84, 0.86), (1.15, 1.2)); shade(c, 'L', 0.75)
    f = skia.Font(ARCH, 46); c.drawString('IS RUSSIA', 62, 95, f, P(WHITE))
    word(c, 'LOSING', 56, 280, 170, YEL)
    word(c, 'AFRICA?', 56, 450, 170, WHITE)
    silhouette(c, 'Mali', 1060, 180, 240, RED)
    f = skia.Font(ARCH, 34); c.drawString('MALI', 1060 - f.measureText('MALI')/2, 345, f, P(WHITE))
def rus_b(c):   # Kidal patrol + "LOST. RETAKEN." with X and flag marks
    bg(c, '08.jpg', (0.0, 0.0, 0.66, 0.92), (1.15, 1.25)); shade(c, 'T', 0.75)
    f = skia.Font(ARCH, 34); c.drawString('KIDAL, MALI · 2026', 64, 70, f, P(YEL))
    boxword(c, 'LOST.', 80, 230, 150, RED, WHITE, rot=-4)
    boxword(c, 'RETAKEN.', 470, 240, 150, GREEN, BLACK, rot=2)
    f = skia.Font(ARCH, 34); c.drawString('IS RUSSIA LOSING AFRICA?', 64, 330, f, P(WHITE))

# ---- Sudan ----
def sud_a(c):   # gold bars + "70 TONNES" + "WHERE DID IT GO?" + Sudan silhouette
    bg(c, 'sd1.jpg', (0.12, 0.05, 1.0, 0.86), (1.2, 1.3)); shade(c, 'L', 0.8)
    f = skia.Font(ARCH, 44); c.drawString("SUDAN'S MISSING GOLD", 62, 95, f, P(YEL))
    word(c, '55 TONNES', 56, 270, 165, WHITE, maxw=700)
    boxword(c, 'VANISHED?', 76, 440, 130, RED, WHITE, rot=-3)
    silhouette(c, 'Sudan', 1080, 170, 230, RED)
    arrow(c, 1000, 330, 800, 520, YEL)
def sud_b(c):   # RSF fighters + "GOLD WAR" + "WHO'S PAYING?"
    bg(c, 'sd2.jpg', (0.14, 0.13, 0.80, 0.76), (1.15, 1.2)); shade(c, 'L', 0.8)
    f = skia.Font(ARCH, 38); c.drawString('SUDAN · 2026', 62, 90, f, P(YEL))
    word(c, 'GOLD', 56, 270, 180, YEL)
    word(c, 'WAR', 56, 440, 180, WHITE)
    boxword(c, "WHO'S PAYING?", 70, 580, 90, RED, WHITE, rot=-2)

for fn, n in [(sud_a, 'Sudan_thumb_A.png'), (sud_b, 'Sudan_thumb_B.png')]: save(fn, n)
if False:
    pass
