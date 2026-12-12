# APW fx: new map styles and editing devices learned from reference channels.
#  - Globe: orthographic vector globe that spins in to a country (cold opens / context shots)
#  - PaperMap: flat "paper" vector map (beige land, muted sea, grain) with countries that lift off the page
#  - clouds: parallax cloud layer on fast satellite zooms
#  - Ship: tanker that sails along a route with a wake
#  - scribble(): hand-drawn circle / underline annotation that draws on
#  - headline(): a printed headline on paper with a highlighter sweep
#  - lookat(): "look at this number" punch card
import math, functools, random
import numpy as np, skia
from apw import *
from apw import _geo, _rings

SERIF = '/usr/share/fonts/truetype/google-fonts/ofl/crimsontext/CrimsonText-SemiBold.ttf'
SERIF_R = '/usr/share/fonts/truetype/google-fonts/ofl/crimsontext/CrimsonText-Regular.ttf'
@functools.lru_cache(None)
def sfont(size, path=SERIF):
    f = skia.Font(skia.Typeface.MakeFromFile(path), size); f.setSubpixel(True); f.setEdging(skia.Font.Edging.kAntiAlias); return f
def stext(c, s, x, y, size, color, a=1.0, align='l', path=SERIF, track=0.0):
    f = sfont(size, path); wdt = f.measureText(s) + track*size*(len(s) - 1)
    x0 = x - wdt/2 if align == 'c' else (x - wdt if align == 'r' else x)
    p = paint(color, a)
    if track:
        for ch in s: c.drawString(ch, x0, y, f, p); x0 += f.measureText(ch) + track*size
    else: c.drawString(s, x0, y, f, p)
    return wdt

LAND = (236, 228, 208); SEA = (150, 178, 190); SEA2 = (120, 150, 166); INKL = (90, 84, 74)

# ---------------- textures ----------------
@functools.lru_cache(None)
def grain(w=W, h=H, amt=18, seed=3):
    rng = np.random.default_rng(seed); n = rng.normal(0, amt, (h//2, w//2)).astype(np.float32)
    n = np.kron(n, np.ones((2, 2), np.float32))[:h, :w]
    a = np.clip(np.abs(n)*2, 0, 255).astype(np.uint8); v = np.where(n > 0, 255, 0).astype(np.uint8)
    rgba = np.dstack([v, v, v, a]); return skia.Image.fromarray(np.ascontiguousarray(rgba), colorType=skia.kRGBA_8888_ColorType)

def _fbm(n, octaves=5, seed=1):
    rng = np.random.default_rng(seed); out = np.zeros((n, n), np.float32); amp = 1.0
    for o in range(octaves):
        k = 4*2**o; g = rng.random((k + 1, k + 1)).astype(np.float32)
        xs = np.linspace(0, k, n, endpoint=False); i = xs.astype(int); f = xs - i; f = f*f*(3 - 2*f)
        a = g[i][:, i]*(1 - f)[None, :] + g[i][:, i + 1]*f[None, :]
        b = g[i + 1][:, i]*(1 - f)[None, :] + g[i + 1][:, i + 1]*f[None, :]
        out += amp*(a*(1 - f)[:, None] + b*f[:, None]); amp *= 0.5
    return out/out.max()
@functools.lru_cache(None)
def cloud_tex(n=1024, seed=5):
    v = _fbm(n, 6, seed); a = np.clip((v - 0.52)*3.2, 0, 1)**1.4
    rgba = np.dstack([np.full_like(a, 245), np.full_like(a, 247), np.full_like(a, 250), a*235]).astype(np.uint8)
    return skia.Image.fromarray(np.ascontiguousarray(rgba), colorType=skia.kRGBA_8888_ColorType)

def _clouds_overlay(self, c, t, cam):
    if not getattr(self, 'clouds', False): return
    z = cam[2]; z2 = self.cam.at(min(self.dur, t + 0.2))[2]; speed = abs(z2 - z)/0.2   # zoom levels / s
    a = clamp(speed*0.55)*0.85
    if a < 0.02: return
    im = cloud_tex(); base = 2**(z - self.cam.k[0][3])*1.6          # clouds scale faster than the ground -> parallax
    for i, (ox, oy, k) in enumerate([(0.2, 0.3, 1.0), (0.7, 0.6, 1.6)]):
        sc = base*k; size = 1024*sc
        c.save(); c.translate(W/2, H/2); c.rotate(cam[4]*0.5)
        p = skia.Paint(AntiAlias=True); p.setAlphaf(a*(0.9 if i else 0.7))
        c.drawImageRect(im, skia.Rect.MakeXYWH(-size*ox, -size*oy, size, size), skia.SamplingOptions(skia.FilterMode.kLinear), p)
        c.restore()
Map._overlay = _clouds_overlay

# ---------------- paper map ----------------
@functools.lru_cache(None)
def land_path():
    path = skia.Path()
    for f in _geo('ne_50m_admin_0_countries')['features']:
        for poly in _rings(f['geometry']):
            for ring in poly:
                for i, (lo, la) in enumerate(ring):
                    x, y = merc(lo, la); (path.moveTo if i == 0 else path.lineTo)(x, y)
                path.close()
    return path
def _centroid(path):
    b = path.computeTightBounds(); return (b.centerX(), b.centerY())

class PaperMap(Map):
    """flat vector map; focus countries lift off the page at `lift` seconds (scale + shadow + bold fill)"""
    def __init__(self, keys, dur, focus=(), lift=0.8, labels_serif=(), **kw):
        kw.setdefault('credit', 'Map: Natural Earth · Animation: Africa Power Watch'); kw.setdefault('hud', False)
        super().__init__(keys, dur, focus=focus, **kw); self.lift = lift; self.labels_serif = labels_serif
    def prefetch(self): return 0
    def _base(self, mc, m, s, t, cam):
        mc.clear(skia.Color4f(SEA[0]/255, SEA[1]/255, SEA[2]/255, 1))
        mc.save(); mc.concat(m)
        lp = land_path()
        mc.drawPath(lp, paint((0, 0, 0), 0.18, blur=10/s))                     # soft coastal shadow
        mc.drawPath(lp, paint(LAND, 1.0))
        mc.drawPath(lp, paint(SEA2, 0.55, stroke=7/s, blur=5/s))                # coastline halo in the water
        mc.drawPath(borders_path(), paint(INKL, 0.45, stroke=1.2/s))
        if self.rivers: mc.drawPath(rivers_path(self.rivers), paint((110, 150, 170), 0.8, stroke=1.4/s))
        mc.restore()
        mc.drawImage(grain(MW, MH, 16), 0, 0, skia.SamplingOptions(), _alpha(0.35))
        # focus countries: dim others, then lift
        for fo in self.focus:
            name_, col = fo[0], fo[1]; lt = fo[2] if len(fo) > 2 else self.lift
            cp = country_path(name_); cx, cy = _centroid(cp); u = eback(prog(t, lt, 0.5), 1.2); a = clamp(prog(t, lt - 0.1, 0.3))
            sc = 1 + 0.035*u; dy = -10*u/s
            mc.save(); mc.concat(m)
            mc.save(); mc.translate(cx + 14*u/s, cy + 22*u/s); mc.scale(sc, sc); mc.translate(-cx, -cy)
            mc.drawPath(cp, paint((0, 0, 0), 0.35*a, blur=12/s)); mc.restore()          # drop shadow
            mc.save(); mc.translate(cx, cy + dy); mc.scale(sc, sc); mc.translate(-cx, -cy)
            mc.drawPath(cp, paint(col, a)); mc.drawPath(cp, paint((255, 255, 255), 0.9*a, stroke=3/s))
            mc.restore(); mc.restore()
        return True
    def _finish(self, c, t, cam):
        super()._finish(c, t, cam)
        for s_, lon, lat, size, t0 in self.labels_serif:
            x, y = self.P(lon, lat); a = eout(prog(t, t0, 0.6))
            if a > 0: stext(c, s_.upper(), x, y, size, (60, 54, 46), a*0.85, 'c', track=0.18)
def _alpha(a):
    p = skia.Paint(); p.setAlphaf(a); return p

# ---------------- globe ----------------
@functools.lru_cache(None)
def _country_arrays():
    out = []
    for f in _geo('ne_50m_admin_0_countries')['features']:
        nm = f['properties'].get('ADMIN'); rings = []
        for poly in _rings(f['geometry']):
            for ring in poly: rings.append(np.radians(np.array(ring, np.float64)))
        out.append((nm, rings))
    return out
class Globe:
    """keys: (t, lon, lat, radius_px). focus: [(country, color, t_lift)]; arcs: [(a(lat,lon), b, t0, dur, color)]"""
    def __init__(self, keys, dur, focus=(), arcs=(), kicker='', title='', bg='space', credit='Map: Natural Earth · Animation: Africa Power Watch'):
        self.keys, self.dur, self.focus, self.arcs, self.kicker, self.title, self.bg, self.credit = keys, dur, focus, arcs, kicker, title, bg, credit
        rng = np.random.default_rng(9); self.stars = rng.random((260, 3))
    def cam(self, t):
        k = self.keys
        if t <= k[0][0]: return k[0][1:]
        for a, b in zip(k, k[1:]):
            if t <= b[0]:
                u = ease((t - a[0])/(b[0] - a[0]))
                dl = ((b[1] - a[1] + 540) % 360) - 180
                return (a[1] + dl*u, a[2] + (b[2] - a[2])*u, a[3]*(b[3]/a[3])**u)
        return k[-1][1:]
    def proj(self, lon, lat, l0, p0, R):
        cl = np.cos(lat); x = cl*np.sin(lon - l0); y = np.cos(p0)*np.sin(lat) - np.sin(p0)*cl*np.cos(lon - l0)
        vis = np.sin(p0)*np.sin(lat) + np.cos(p0)*cl*np.cos(lon - l0)
        n = np.sqrt(x*x + y*y) + 1e-9; back = vis < 0
        x = np.where(back, x/n, x); y = np.where(back, y/n, y)
        return W/2 + R*x, self.cy - R*y, vis
    def path_of(self, rings, l0, p0, R):
        path = skia.Path(); anyvis = False
        for r in rings:
            X, Y, V = self.proj(r[:, 0], r[:, 1], l0, p0, R)
            if (V > 0).any():
                anyvis = True; pts = [skia.Point(float(a), float(b)) for a, b in zip(X, Y)]; path.addPoly(pts, True)
        return path if anyvis else None
    def draw(self, c, t):
        lon, lat, R = self.cam(t); self.cy = H/2 + 30; l0, p0 = math.radians(lon), math.radians(lat)
        c.clear(skia.Color4f(0.02, 0.03, 0.06, 1))
        for x, y, b in self.stars: c.drawCircle(x*W, y*H, 0.6 + b*1.2, paint(WHITE, 0.25 + 0.5*b*(0.6 + 0.4*math.sin(t*2 + x*9))))
        c.drawCircle(W/2, self.cy, R*1.04, paint((90, 160, 255), 0.25, blur=R*0.06))   # atmosphere glow
        sea = skia.Paint(AntiAlias=True)
        sea.setShader(skia.GradientShader.MakeRadial((W/2 - R*0.35, self.cy - R*0.4), R*1.5, [skia.Color4f(0.36, 0.52, 0.62, 1), skia.Color4f(0.10, 0.18, 0.26, 1)], [0, 1]))
        c.drawCircle(W/2, self.cy, R, sea)
        c.save(); clip = skia.Path(); clip.addCircle(W/2, self.cy, R); c.clipPath(clip, doAntiAlias=True)
        # graticule
        g = paint(WHITE, 0.10, stroke=1)
        for gl in range(-180, 180, 20):
            la = np.radians(np.linspace(-80, 80, 60)); X, Y, V = self.proj(np.radians(gl)*np.ones_like(la), la, l0, p0, R)
            pts = [skia.Point(float(a), float(b)) for a, b, v in zip(X, Y, V) if v > 0]
            if len(pts) > 1: c.drawPoints(skia.Canvas.kPolygon_PointMode, pts, g)
        for gp in range(-60, 80, 20):
            lo = np.radians(np.linspace(-180, 180, 120)); X, Y, V = self.proj(lo, np.radians(gp)*np.ones_like(lo), l0, p0, R)
            pts = [skia.Point(float(a), float(b)) for a, b, v in zip(X, Y, V) if v > 0]
            if len(pts) > 1: c.drawPoints(skia.Canvas.kPolygon_PointMode, pts, g)
        fnames = {f[0] for f in self.focus}
        for nm, rings in _country_arrays():
            p = self.path_of(rings, l0, p0, R)
            if p is None: continue
            c.drawPath(p, paint(LAND, 0.96)); c.drawPath(p, paint(INKL, 0.5, stroke=0.9))
        for nm, col, tl in self.focus:
            rings = dict(_country_arrays())[nm]; p = self.path_of(rings, l0, p0, R)
            if p is None: continue
            u = eback(prog(t, tl, 0.5), 1.3); a = clamp(prog(t, tl - 0.05, 0.25))
            b = p.computeTightBounds(); cx, cy = b.centerX(), b.centerY(); sc = 1 + 0.06*u
            c.save(); c.translate(cx + 6*u, cy + 10*u); c.scale(sc, sc); c.translate(-cx, -cy); c.drawPath(p, paint((0, 0, 0), 0.45*a, blur=8)); c.restore()
            c.save(); c.translate(cx, cy - 6*u); c.scale(sc, sc); c.translate(-cx, -cy)
            c.drawPath(p, paint(col, a)); c.drawPath(p, paint(WHITE, a, stroke=2.2)); c.restore()
        for (a_, b_, t0, d, col) in self.arcs:
            u = prog(t, t0, d)
            if u <= 0: continue
            n = 80; la = np.linspace(a_[0], b_[0], n); lo = np.linspace(a_[1], b_[1], n)
            X, Y, V = self.proj(np.radians(lo), np.radians(la), l0, p0, R)
            k = max(2, int(n*eout(u)))
            # lift the arc off the surface
            lift = np.sin(np.linspace(0, math.pi, n))*R*0.08
            pts = [skia.Point(float(X[i] + (X[i] - W/2)/R*lift[i]), float(Y[i] + (Y[i] - self.cy)/R*lift[i])) for i in range(k) if V[i] > -0.05]
            if len(pts) > 1:
                c.drawPoints(skia.Canvas.kPolygon_PointMode, pts, paint(col, 0.5, stroke=7, blur=4))
                c.drawPoints(skia.Canvas.kPolygon_PointMode, pts, paint(col, 1.0, stroke=3))
                c.drawCircle(pts[-1].x(), pts[-1].y(), 6, paint(WHITE, 1))
        c.restore()
        shade = skia.Paint(AntiAlias=True)   # night-side shading for depth
        shade.setShader(skia.GradientShader.MakeRadial((W/2 - R*0.4, self.cy - R*0.45), R*2.0, [skia.Color4f(0, 0, 0, 0), skia.Color4f(0, 0, 0, 0.55)], [0.45, 1.0]))
        c.drawCircle(W/2, self.cy, R, shade)
        if self.kicker or self.title:
            a = eout(prog(t, 0.3, 0.5))
            text(c, self.kicker.upper(), W/2, SAFE_Y + 22, 24, GOLD, a, 'ExtraBold', 0.25, align='c')
            text(c, self.title, W/2, SAFE_Y + 112, 52, WHITE, a, 'Black', align='c')
        text(c, self.credit, W - SAFE_X, H - SAFE_Y + 22, 15, (210, 216, 226), 0.6, 'Medium', align='r', shadow=False)
        if t < 0.3: c.drawRect(skia.Rect.MakeWH(W, H), paint((0, 0, 0), 1 - t/0.3))
    def render(self, out, preview=None): render(self.draw, self.dur, out, preview)
    def prefetch(self): return 0

# ---------------- items ----------------
class Ship:
    """tanker sailing along a route (lat, lon waypoints) between t0 and t1, leaving a wake"""
    z = 7
    def __init__(self, way, t0, t1, color=WHITE, size=1.0, label=''):
        self.way, self.t0, self.t1, self.color, self.size, self.label = way, t0, t1, color, size, label
    def draw(self, m, c, t):
        if t < self.t0: return
        u = ease(prog(t, self.t0, self.t1 - self.t0)); pts = [m.P(lo, la) for la, lo in self.way]
        L = [0];
        for a, b in zip(pts, pts[1:]): L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
        d = u*L[-1]; i = max(0, min(len(pts) - 2, next((k for k in range(len(L) - 1) if L[k + 1] >= d), len(pts) - 2)))
        f = (d - L[i])/max(1e-6, L[i + 1] - L[i]); x = pts[i][0] + (pts[i + 1][0] - pts[i][0])*f; y = pts[i][1] + (pts[i + 1][1] - pts[i][1])*f
        ang = math.degrees(math.atan2(pts[i + 1][1] - pts[i][1], pts[i + 1][0] - pts[i][0]))
        # wake: the travelled part of the route
        trail = skia.Path(); trail.moveTo(*pts[0])
        for k in range(1, i + 1): trail.lineTo(*pts[k])
        trail.lineTo(x, y)
        c.drawPath(trail, paint(self.color, 0.35, stroke=6, blur=3)); c.drawPath(trail, paint(self.color, 0.9, stroke=2.2))
        s = 16*self.size; c.save(); c.translate(x, y); c.rotate(ang)
        hull = skia.Path(); hull.moveTo(-s*1.6, -s*0.45); hull.lineTo(s*1.1, -s*0.45); hull.lineTo(s*1.7, 0); hull.lineTo(s*1.1, s*0.45); hull.lineTo(-s*1.6, s*0.45); hull.close()
        c.drawPath(hull, paint((0, 0, 0), 0.5, blur=5)); c.drawPath(hull, paint((200, 40, 40), 1)); c.drawPath(hull, paint(WHITE, 1, stroke=2))
        c.drawRect(skia.Rect.MakeXYWH(-s*1.45, -s*0.32, s*0.55, s*0.64), paint(WHITE, 1))     # bridge
        c.restore()
        if self.label:
            a = clamp(prog(t, self.t0, 0.4)); text(c, self.label, x, y - 30, 24, WHITE, a, 'ExtraBold', align='c')

def scribble(c, cx, cy, rx, ry, u, color=RED, width=6, seed=1, turns=1.15):
    """hand-drawn ellipse that draws on as u goes 0->1"""
    if u <= 0: return
    rnd = random.Random(seed); n = 90; path = skia.Path(); k = max(2, int(n*turns*eout(u)))
    a0 = rnd.uniform(0, math.pi*2); j1, j2 = rnd.uniform(0.02, 0.06), rnd.uniform(-0.05, 0.05)
    for i in range(k):
        a = a0 + i/n*2*math.pi; r = 1 + j1*math.sin(a*3 + seed) + j2*i/n
        x = cx + rx*r*math.cos(a); y = cy + ry*r*math.sin(a)
        (path.moveTo if i == 0 else path.lineTo)(x, y)
    c.drawPath(path, paint(color, 0.35, stroke=width + 6, blur=3)); c.drawPath(path, paint(color, 1, stroke=width))
class Scribble:
    z = 9
    def __init__(self, lat, lon, t, rx=120, ry=70, color=RED, dur=0.6):
        self.lat, self.lon, self.t, self.rx, self.ry, self.color, self.d = lat, lon, t, rx, ry, color, dur
    def draw(self, m, c, t):
        x, y = m.P(self.lon, self.lat); scribble(c, x, y, self.rx, self.ry, prog(t, self.t, self.d), self.color)

# ---------------- cards ----------------
def headline(source, date, title, hl='', dur=5.0, note=''):
    """a printed headline on a sheet of paper, slight tilt and push-in, highlighter sweep over `hl`"""
    def d(c, t):
        c.clear(skia.Color4f(0.06, 0.07, 0.09, 1))
        z = 1.0 + 0.06*ease(t/dur); a = eout(prog(t, 0.0, 0.4))
        c.save(); c.translate(W/2, H/2); c.scale(z, z); c.rotate(-1.6 + 1.2*ease(t/dur)); c.translate(-W/2, -H/2)
        pw, ph = 1320, 640; x0, y0 = (W - pw)/2, (H - ph)/2 + 20*(1 - a)
        c.drawRect(skia.Rect.MakeXYWH(x0 + 10, y0 + 18, pw, ph), paint((0, 0, 0), 0.5*a, blur=24))
        c.drawRect(skia.Rect.MakeXYWH(x0, y0, pw, ph), paint(PAPER, a))
        c.drawImage(grain(W, H, 22, 7), 0, 0, skia.SamplingOptions(), _alpha(0.25*a))
        stext(c, source.upper(), x0 + 70, y0 + 90, 30, (120, 30, 30), a, track=0.12)
        stext(c, date, x0 + pw - 70, y0 + 90, 26, (90, 86, 80), a, 'r', SERIF_R)
        c.drawRect(skia.Rect.MakeXYWH(x0 + 70, y0 + 112, pw - 140, 2), paint(INK, 0.6*a))
        size = 64; lines = []; cur = ''
        for wd in title.split():
            tt = (cur + ' ' + wd).strip()
            if sfont(size).measureText(tt) > pw - 140 and cur: lines.append(cur); cur = wd
            else: cur = tt
        lines.append(cur)
        hu = ease(prog(t, 1.0, 0.9))
        for i, ln in enumerate(lines):
            y = y0 + 210 + i*78; xs = x0 + 70
            if hl and hl in ' '.join(lines):
                # highlight the words of hl that fall on this line
                start = ln.find(hl.split()[0]) if hl.split()[0] in ln else -1
                for w_ in hl.split():
                    j = ln.find(w_)
                    if j >= 0:
                        px = xs + sfont(size).measureText(ln[:j]); ww = sfont(size).measureText(w_ + ' ')
                        c.drawRect(skia.Rect.MakeXYWH(px - 4, y - 50, ww*hu + 4, 66), paint((255, 214, 60), 0.75*a))
            stext(c, ln, xs, y, size, INK, a)
        if note: stext(c, note, x0 + 70, y0 + ph - 50, 26, (90, 86, 80), a*clamp(prog(t, 1.4, 0.5)), path=SERIF_R)
        c.restore()
    return Card(dur, d)

def lookat(value, caption, dur=4.0, color=GOLD, sub='', circle=True):
    """giant number that punches in, then a hand-drawn circle around it"""
    def d(c, t):
        u = eback(prog(t, 0.05, 0.45), 1.4); a = clamp(prog(t, 0.05, 0.15))
        size = fit(value, 300, 'Black', W - 2*SAFE_X - 100); wv = tw(value, size, 'Black')
        c.save(); c.translate(W/2, H/2 + 40); c.scale(0.6 + 0.4*u + 0.03*t/dur, 0.6 + 0.4*u + 0.03*t/dur); c.translate(-W/2, -(H/2 + 40))
        text(c, value, W/2, H/2 + 110, size, WHITE, a, 'Black', align='c')
        c.restore()
        if circle: scribble(c, W/2, H/2 + 10, min(wv/2 + 80, (W/2 - 30)/1.12), size*0.62, prog(t, 0.6, 0.6), color, 8, seed=len(value))
        text(c, caption, W/2, H/2 + 300, 46, color, clamp(prog(t, 0.9, 0.4)), 'ExtraBold', align='c')
        if sub: text(c, sub, W/2, H/2 + 360, 32, MUTED, clamp(prog(t, 1.2, 0.4)), 'SemiBold', align='c')
    return Card(dur, d)
