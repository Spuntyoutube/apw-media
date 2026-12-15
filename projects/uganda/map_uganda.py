# Crisp vector map thumbnail: Sudan gold -> Dubai. 1280x720, rendered 2x then downsampled.
import os, sys, math, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'apw'))
from apw import merc, _geo, _rings
D = os.path.dirname(os.path.abspath(__file__))
S = 2; W, H = 1280*S, 720*S
ANTON = skia.Typeface.MakeFromFile('/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf')
ARCH = skia.Typeface.MakeFromFile('/usr/share/fonts/truetype/google-fonts/ofl/archivoblack/ArchivoBlack-Regular.ttf')
def C(h, a=1.0): h = h.lstrip('#'); return skia.Color4f(int(h[0:2],16)/255, int(h[2:4],16)/255, int(h[4:6],16)/255, a)
def P(h, a=1.0, stroke=0, blur=0):
    p = skia.Paint(AntiAlias=True, Color4f=C(h, a))
    if stroke: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(stroke); p.setStrokeJoin(skia.Paint.kRound_Join); p.setStrokeCap(skia.Paint.kRound_Cap)
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    return p

LON0, LON1, LATC, YC = 25.0, 55.0, 10.0, 0.60
x0, _ = merc(LON0, 0); x1, _ = merc(LON1, 0); K = W/(x1 - x0); _, yc = merc(0, LATC)
def pt(lon, lat):
    x, y = merc(lon, lat); return ((x - x0)*K, (y - yc)*K + H*YC)
M = skia.Matrix(); M.setScale(K, K); M.postTranslate(-x0*K, -yc*K + H*YC)
def cpath(feat):
    path = skia.Path()
    for poly in _rings(feat['geometry']):
        for ring in poly:
            for i, (lo, la) in enumerate(ring):
                x, y = merc(lo, la); (path.moveTo if i == 0 else path.lineTo)(x, y)
            path.close()
    path.transform(M); return path

def label(c, s, lon, lat, size, col='#5b5446'):
    x, y = pt(lon, lat); f = skia.Font(ARCH, size*S); w = f.measureText(s)
    c.drawString(s, x - w/2, y + size*S*0.35, f, P('#ffffff', 0.85, stroke=6*S))
    c.drawString(s, x - w/2, y + size*S*0.35, f, P(col))

def _gold_bar(c, cx, cy, w, h):
    t = h*0.45
    top = skia.Path(); top.moveTo(cx - w/2 + t, cy - h/2); top.lineTo(cx + w/2 - t, cy - h/2); top.lineTo(cx + w/2, cy + h/2); top.lineTo(cx - w/2, cy + h/2); top.close()
    c.drawPath(top, P('#000000', 0.45, blur=6*S).__class__(P('#000000', 0.35, blur=8*S)) if False else P('#3a2500', 0.35, blur=8*S))
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeLinear([(cx, cy - h/2), (cx, cy + h/2)], [C('#fff6b0'), C('#ffd23a'), C('#e09a00'), C('#b06e00')], [0, 0.35, 0.75, 1]))
    c.drawPath(top, p)
    inner = skia.Path(); i = t*0.55
    inner.moveTo(cx - w/2 + t + i*0.6, cy - h/2 + i*0.7); inner.lineTo(cx + w/2 - t - i*0.6, cy - h/2 + i*0.7); inner.lineTo(cx + w/2 - i*1.2, cy + h/2 - i*0.6); inner.lineTo(cx - w/2 + i*1.2, cy + h/2 - i*0.6); inner.close()
    q = skia.Paint(AntiAlias=True); q.setShader(skia.GradientShader.MakeLinear([(cx - w/2, cy), (cx + w/2, cy)], [C('#ffe36a'), C('#fffbe0'), C('#ffd23a')], [0, 0.4, 1])); c.drawPath(inner, q)
    c.drawPath(top, P('#7a4a00', 1, stroke=2.5*S))

def sparkle(c, x, y, r):
    p = skia.Path(); p.moveTo(x, y - r); p.quadTo(x, y, x + r, y); p.quadTo(x, y, x, y + r); p.quadTo(x, y, x - r, y); p.quadTo(x, y, x, y - r); p.close()
    c.drawPath(p, P('#ffffff', 0.6, blur=6*S)); c.drawPath(p, P('#ffffff'))

def flag_uae(c, cx, cy, r):
    c.save(); clip = skia.Path(); clip.addCircle(cx, cy, r); c.clipPath(clip, doAntiAlias=True)
    c.drawRect(skia.Rect.MakeLTRB(cx - r, cy - r, cx + r, cy - r/3), P('#00843d'))
    c.drawRect(skia.Rect.MakeLTRB(cx - r, cy - r/3, cx + r, cy + r/3), P('#ffffff'))
    c.drawRect(skia.Rect.MakeLTRB(cx - r, cy + r/3, cx + r, cy + r), P('#000000'))
    c.drawRect(skia.Rect.MakeLTRB(cx - r, cy - r, cx - r*0.45, cy + r), P('#ef3340'))
    g = skia.Paint(AntiAlias=True); g.setShader(skia.GradientShader.MakeRadial((cx - r*0.35, cy - r*0.45), r*1.4, [C('#ffffff', 0.35), C('#ffffff', 0)])); c.drawCircle(cx, cy, r, g)
    c.restore()
    c.drawCircle(cx, cy, r, P('#000000', 1, stroke=9*S)); c.drawCircle(cx, cy, r + 4.5*S, P('#ffffff', 1, stroke=3*S))

def tagbox(c, s, x, y, size, box, ink, rot=-3, pad=0.22):
    f = skia.Font(ANTON, size*S); w = f.measureText(s); pd = size*S*pad
    c.save(); c.translate(x, y); c.rotate(rot)
    r = skia.Rect.MakeXYWH(-pd, -size*S*0.95, w + 2*pd, size*S*1.18)
    c.drawRRect(skia.RRect.MakeRectXY(r.makeOffset(6*S, 8*S), 8*S, 8*S), P('#000000', 0.55, blur=6*S))
    c.drawRRect(skia.RRect.MakeRectXY(r, 8*S, 8*S), P(box)); c.drawRRect(skia.RRect.MakeRectXY(r, 8*S, 8*S), P('#000000', 1, stroke=5*S))
    c.drawString(s, 0, 0, f, P(ink)); c.restore()



def flag_ug(c, cx, cy, r):
    c.save(); clip = skia.Path(); clip.addCircle(cx, cy, r); c.clipPath(clip, doAntiAlias=True)
    sh = 2*r/6
    for i, col in enumerate(['#000000', '#fcdc04', '#d90000', '#000000', '#fcdc04', '#d90000']):
        c.drawRect(skia.Rect.MakeLTRB(cx - r, cy - r + i*sh, cx + r, cy - r + (i + 1)*sh), P(col))
    c.drawCircle(cx, cy, r*0.36, P('#ffffff'))
    c.drawCircle(cx, cy, r*0.36, P('#000000', 1, stroke=2*S))
    g = skia.Paint(AntiAlias=True); g.setShader(skia.GradientShader.MakeRadial((cx - r*0.35, cy - r*0.45), r*1.4, [C('#ffffff', 0.35), C('#ffffff', 0)])); c.drawCircle(cx, cy, r, g)
    c.restore()
    c.drawCircle(cx, cy, r, P('#000000', 1, stroke=9*S)); c.drawCircle(cx, cy, r + 4.5*S, P('#ffffff', 1, stroke=3*S))

def drop(c, cx, cy, h):
    p = skia.Path(); p.moveTo(cx, cy - h/2); p.cubicTo(cx + h*0.55, cy - h*0.05, cx + h*0.42, cy + h/2, cx, cy + h/2); p.cubicTo(cx - h*0.42, cy + h/2, cx - h*0.55, cy - h*0.05, cx, cy - h/2); p.close()
    c.drawPath(p, P('#000000', 0.5, blur=10*S))
    g = skia.Paint(AntiAlias=True); g.setShader(skia.GradientShader.MakeRadial((cx - h*0.15, cy), h*0.6, [C('#4a4a4a'), C('#111111'), C('#000000')], [0, 0.6, 1])); c.drawPath(p, g)
    c.drawPath(p, P('#ffffff', 1, stroke=6*S))
    hl = skia.Path(); hl.addOval(skia.Rect.MakeXYWH(cx - h*0.22, cy - h*0.05, h*0.12, h*0.22)); c.drawPath(hl, P('#ffffff', 0.7))
    f = skia.Font(ANTON, h*0.45); w = f.measureText('?'); c.drawString('?', cx - w/2 + h*0.05, cy + h*0.32, f, P('#ff2b2b'))

LON0, LON1, LATC, YC = 22.0, 50.0, -2.2, 0.60
x0, _ = merc(LON0, 0); x1, _ = merc(LON1, 0); K = W/(x1 - x0); _, yc = merc(0, LATC)
M = skia.Matrix(); M.setScale(K, K); M.postTranslate(-x0*K, -yc*K + H*YC)
def pt(lon, lat):
    x, y = merc(lon, lat); return ((x - x0)*K, (y - yc)*K + H*YC)
ROUTE = [(1.43, 31.35), (0.9, 31.4), (0.1, 31.5), (-0.6, 31.45), (-1.0, 31.42), (-1.5, 31.6), (-2.4, 31.9), (-3.1, 32.5), (-3.66, 33.42), (-4.3, 34.1),
         (-4.82, 34.74), (-5.05, 35.7), (-5.35, 36.8), (-5.4, 37.9), (-5.2, 38.6), (-5.07, 39.10)]
def build():
    surf = skia.Surface(W, H); c = surf.getCanvas()
    sea = skia.Paint(); sea.setShader(skia.GradientShader.MakeLinear([(0, 0), (W, H)], [C('#5fd0ff'), C('#1a9be0'), C('#0b6fc0')], [0, 0.55, 1])); c.drawRect(skia.Rect.MakeWH(W, H), sea)
    feats = _geo('ne_50m_admin_0_countries')['features']; ug = None; land = skia.Path()
    for f in feats:
        p = cpath(f)
        if not p.getBounds().intersects(skia.Rect.MakeWH(W, H)): continue
        land.addPath(p)
        if f['properties']['ADMIN'] == 'Uganda': ug = p
    c.drawPath(land, P('#003a66', 0.45, blur=18*S))
    for f in feats:
        p = cpath(f)
        if not p.getBounds().intersects(skia.Rect.MakeWH(W, H)): continue
        c.drawPath(p, P('#f6eed8')); c.drawPath(p, P('#c9bb98', 1, stroke=2.2*S))
    for f in _geo('ne_50m_lakes')['features']:
        p = cpath(f)
        if p.getBounds().intersects(skia.Rect.MakeWH(W, H)): c.drawPath(p, P('#3fb6f0')); c.drawPath(p, P('#1a7fc0', 1, stroke=2*S))
    for s_, lo, la, z in [('KENYA', 37.8, 1.0, 26), ('CONGO (DRC)', 25.6, -2.8, 24), ('RWANDA', 29.8, -2.0, 16)]:
        label(c, s_, lo, la, z)
    b = ug.getBounds(); k = 1.12
    m = skia.Matrix(); m.setScale(k, k, b.centerX(), b.centerY()); m.postTranslate(-6*S, -10*S)
    pop = skia.Path(ug); pop.transform(m)
    c.drawPath(pop, P('#000000', 0.45, blur=16*S))
    g = skia.Paint(AntiAlias=True); pb = pop.getBounds()
    g.setShader(skia.GradientShader.MakeRadial((pb.centerX(), pb.centerY()), pb.width()*0.7, [C('#fff27a'), C('#ffd400'), C('#f2a900')], [0, 0.55, 1]))
    c.drawPath(pop, g); c.drawPath(pop, P('#000000', 1, stroke=9*S))
    # the pipeline: thick glowing orange line with black edge
    path = skia.Path(); x, y = pt(ROUTE[0][1], ROUTE[0][0]); path.moveTo(x, y)
    for la, lo in ROUTE[1:]: path.lineTo(*pt(lo, la))
    c.drawPath(path, P('#ff7a00', 0.55, stroke=46*S, blur=14*S)); c.drawPath(path, P('#000000', 1, stroke=30*S)); c.drawPath(path, P('#ff8c1a', 1, stroke=18*S))
    dash = P('#ffe08a', 1, stroke=5*S); dash.setPathEffect(skia.DashPathEffect.Make([18*S, 16*S], 0)); c.drawPath(path, dash)
    tx, ty = pt(39.10, -5.07); c.drawCircle(tx, ty, 16*S, P('#000000')); c.drawCircle(tx, ty, 10*S, P('#ffffff'))
    hx, hy = pt(31.35, 1.43); c.drawCircle(hx, hy, 16*S, P('#000000')); c.drawCircle(hx, hy, 10*S, P('#ffffff'))
    f = skia.Font(ANTON, 60*S); s_ = 'UGANDA'; ex, ey = pb.centerX() + 70*S, pb.centerY() + 10*S; w = f.measureText(s_)
    c.drawString(s_, ex - w/2, ey, f, P('#ffffff', 1, stroke=12*S)); c.drawString(s_, ex - w/2, ey, f, P('#111111'))
    c.drawCircle(hx, hy, 16*S, P('#000000')); c.drawCircle(hx, hy, 10*S, P('#ffffff'))
    tagbox(c, 'TANGA', tx + 30*S, ty + 20*S, 40, '#ffffff', '#111111', rot=0)
    drop(c, tx + 230*S, ty - 140*S, 240*S)
    flag_ug(c, 1170*S, 110*S, 74*S)
    tagbox(c, '$5.6BN PIPELINE · ZERO BARRELS', 80*S, 668*S, 52, '#ffd400', '#111111', rot=-2)
    f = skia.Font(ANTON, 124*S); s_ = 'WHERE’S THE OIL?'; x, y = 70*S, 150*S
    c.drawString(s_, x + 8*S, y + 10*S, f, P('#000000', 0.7, blur=10*S))
    c.drawString(s_, x, y, f, P('#000000', 1, stroke=22*S)); c.drawString(s_, x, y, f, P('#ffffff'))
    img = surf.makeImageSnapshot().resize(1280, 720, skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear))
    out = os.path.join(D, 'Uganda_thumb_map.png'); img.save(out, skia.kPNG); print(out)
build()
