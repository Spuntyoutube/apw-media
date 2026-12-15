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


def flag_us(c, cx, cy, r):
    c.save(); clip = skia.Path(); clip.addCircle(cx, cy, r); c.clipPath(clip, doAntiAlias=True)
    sh = 2*r/13
    for i in range(13): c.drawRect(skia.Rect.MakeLTRB(cx - r, cy - r + i*sh, cx + r, cy - r + (i + 1)*sh), P('#b31942' if i % 2 == 0 else '#ffffff'))
    c.drawRect(skia.Rect.MakeLTRB(cx - r, cy - r, cx + r*0.1, cy - r + 7*sh), P('#0a3161'))
    for row in range(5):
        for col in range(6):
            x = cx - r + (col + 0.6)*(r*1.1)/6.3 + (0.08*r if row % 2 else 0); y = cy - r + (row + 0.8)*(7*sh)/5.6
            if x < cx + r*0.06: c.drawCircle(x, y, r*0.035, P('#ffffff'))
    g = skia.Paint(AntiAlias=True); g.setShader(skia.GradientShader.MakeRadial((cx - r*0.35, cy - r*0.45), r*1.4, [C('#ffffff', 0.35), C('#ffffff', 0)])); c.drawCircle(cx, cy, r, g)
    c.restore()
    c.drawCircle(cx, cy, r, P('#000000', 1, stroke=9*S)); c.drawCircle(cx, cy, r + 4.5*S, P('#ffffff', 1, stroke=3*S))

def envelope(c, cx, cy, w, rot=-8):
    h = w*0.64
    c.save(); c.translate(cx, cy); c.rotate(rot)
    r = skia.Rect.MakeXYWH(-w/2, -h/2, w, h)
    c.drawRect(r.makeOffset(10*S, 14*S), P('#000000', 0.5, blur=14*S))
    g = skia.Paint(AntiAlias=True); g.setShader(skia.GradientShader.MakeLinear([(0, -h/2), (0, h/2)], [C('#ffffff'), C('#efe6d2')])); c.drawRect(r, g)
    fl = skia.Path(); fl.moveTo(-w/2, -h/2); fl.lineTo(0, h*0.08); fl.lineTo(w/2, -h/2); c.drawPath(fl, P('#b8ab8c', 1, stroke=5*S))
    lo = skia.Path(); lo.moveTo(-w/2, h/2); lo.lineTo(-w*0.12, -h*0.02); lo.moveTo(w/2, h/2); lo.lineTo(w*0.12, -h*0.02); c.drawPath(lo, P('#cfc3a6', 1, stroke=3*S))
    c.drawRect(r, P('#000000', 1, stroke=7*S))
    # red stamp
    f = skia.Font(ANTON, w*0.2); s = 'LEAKED'; tw = f.measureText(s)
    c.save(); c.rotate(-14); sr = skia.Rect.MakeXYWH(-tw/2 - 16*S, -w*0.17, tw + 32*S, w*0.24)
    c.drawRect(sr, P('#e8142b', 0.12)); c.drawRect(sr, P('#e8142b', 1, stroke=7*S)); c.drawString(s, -tw/2, w*0.045, f, P('#e8142b')); c.restore()
    c.restore()

def pt_bar(c, cx, cy, w, h):
    t = h*0.45
    top = skia.Path(); top.moveTo(cx - w/2 + t, cy - h/2); top.lineTo(cx + w/2 - t, cy - h/2); top.lineTo(cx + w/2, cy + h/2); top.lineTo(cx - w/2, cy + h/2); top.close()
    c.drawPath(top, P('#000000', 0.35, blur=8*S))
    p = skia.Paint(AntiAlias=True); p.setShader(skia.GradientShader.MakeLinear([(cx, cy - h/2), (cx, cy + h/2)], [C('#ffffff'), C('#d9e2ea'), C('#9aa8b6'), C('#6c7886')], [0, 0.35, 0.75, 1])); c.drawPath(top, p)
    c.drawPath(top, P('#2b3440', 1, stroke=2.5*S))

LON0, LON1, LATC, YC = 2.0, 42.0, -27.5, 0.60
x0, _ = merc(LON0, 0); x1, _ = merc(LON1, 0); K = W/(x1 - x0); _, yc = merc(0, LATC)
M = skia.Matrix(); M.setScale(K, K); M.postTranslate(-x0*K, -yc*K + H*YC)
def pt(lon, lat):
    x, y = merc(lon, lat); return ((x - x0)*K, (y - yc)*K + H*YC)

def build():
    surf = skia.Surface(W, H); c = surf.getCanvas()
    sea = skia.Paint(); sea.setShader(skia.GradientShader.MakeLinear([(0, 0), (W, H)], [C('#5fd0ff'), C('#1a9be0'), C('#0b6fc0')], [0, 0.55, 1])); c.drawRect(skia.Rect.MakeWH(W, H), sea)
    feats = _geo('ne_50m_admin_0_countries')['features']; za = None; land = skia.Path(); les = None; esw = None
    for f in feats:
        p = cpath(f)
        if not p.getBounds().intersects(skia.Rect.MakeWH(W, H)): continue
        land.addPath(p); n = f['properties']['ADMIN']
        if n == 'South Africa': za = p
        if n == 'Lesotho': les = p
        if n in ('eSwatini', 'Swaziland'): esw = p
    c.drawPath(land, P('#003a66', 0.45, blur=18*S))
    for f in feats:
        p = cpath(f)
        if not p.getBounds().intersects(skia.Rect.MakeWH(W, H)): continue
        c.drawPath(p, P('#f6eed8')); c.drawPath(p, P('#c9bb98', 1, stroke=2.2*S))
    for s_, lo, la, z in [('NAMIBIA', 17.5, -21.5, 24), ('BOTSWANA', 22.6, -21.4, 24), ('ZIMBABWE', 29.8, -19.0, 22), ('MOZAMBIQUE', 34.4, -20.6, 22)]:
        label(c, s_, lo, la, z)
    b = za.getBounds(); k = 1.07
    m = skia.Matrix(); m.setScale(k, k, b.centerX(), b.centerY()); m.postTranslate(-6*S, -8*S)
    pop = skia.Path(za); pop.transform(m)
    c.drawPath(pop, P('#000000', 0.45, blur=16*S))
    g = skia.Paint(AntiAlias=True); pb = pop.getBounds()
    g.setShader(skia.GradientShader.MakeRadial((pb.centerX(), pb.centerY()), pb.width()*0.7, [C('#fff27a'), C('#ffd400'), C('#f2a900')], [0, 0.55, 1]))
    c.drawPath(pop, g)
    for hole in (les, esw):
        if hole is None: continue
        h2 = skia.Path(hole); h2.transform(m); c.drawPath(h2, P('#f6eed8')); c.drawPath(h2, P('#000000', 1, stroke=4*S))
    c.drawPath(pop, P('#000000', 1, stroke=9*S))
    # platinum bars on the Bushveld
    bx, by = pt(28.4, -25.0); bw, bh = 104*S, 42*S
    bx = m.mapXY(bx, by).x(); by = m.mapXY(*pt(28.4, -25.0)).y()
    for row, n in enumerate([3, 2, 1]):
        for i in range(n): pt_bar(c, bx + (i - (n - 1)/2)*bw*0.92, by - row*bh*0.9, bw, bh)
    sparkle(c, bx - 150*S, by - 110*S, 18*S); sparkle(c, bx + 150*S, by - 60*S, 14*S)
    f = skia.Font(ANTON, 66*S); s_ = 'SOUTH AFRICA'; ex, ey = m.mapXY(*pt(23.6, -30.6)); w = f.measureText(s_)
    c.drawString(s_, ex - w/2, ey, f, P('#ffffff', 1, stroke=12*S)); c.drawString(s_, ex - w/2, ey, f, P('#111111'))
    # the letter flying out to the US
    px, py = m.mapXY(*pt(28.2, -25.8))
    ex_, ey_ = 330*S, 380*S; fx_, fy_ = 150*S, 250*S
    path = skia.Path(); path.moveTo(px, py); path.cubicTo(px - 260*S, py + 60*S, ex_ + 220*S, ey_ + 160*S, ex_ + 60*S, ey_ + 40*S)
    dash = P('#e8142b', 1, stroke=9*S); dash.setPathEffect(skia.DashPathEffect.Make([30*S, 22*S], 0))
    c.drawPath(path, P('#ffffff', 0.9, stroke=15*S)); c.drawPath(path, dash)
    p2 = skia.Path(); p2.moveTo(ex_ - 70*S, ey_ - 80*S); p2.quadTo(ex_ - 110*S, fy_ + 40*S, fx_ + 70*S, fy_ + 40*S)
    c.drawPath(p2, P('#ffffff', 0.9, stroke=15*S)); c.drawPath(p2, dash)
    envelope(c, ex_, ey_, 250*S, -10)
    flag_us(c, fx_, fy_, 78*S)
    tagbox(c, 'PLATINUM · CHROME · $31BN GAS', 470*S, 668*S, 52, '#ffd400', '#111111', rot=-2)
    f = skia.Font(ANTON, 118*S); s_ = 'THE LEAKED OFFER'; x, y = 300*S, 150*S
    c.drawString(s_, x + 8*S, y + 10*S, f, P('#000000', 0.7, blur=10*S))
    c.drawString(s_, x, y, f, P('#000000', 1, stroke=22*S)); c.drawString(s_, x, y, f, P('#ffffff'))
    img = surf.makeImageSnapshot().resize(1280, 720, skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear))
    out = os.path.join(D, 'SouthAfrica_thumb_map.png'); img.save(out, skia.kPNG); print(out)
build()
