# Africa Power Watch graphics engine v4: satellite map animation (EOX tiles + Natural Earth) and animated cards.
# All text is kept inside a title-safe area (SAFE_X / SAFE_Y from the frame edges).
import os, math, json, subprocess, functools, threading, io
from concurrent.futures import ThreadPoolExecutor
import numpy as np, skia
from PIL import Image

W, H, FPS = int(os.environ.get('APW_W', 1920)), int(os.environ.get('APW_H', 1080)), 30
SAFE_X, SAFE_Y = (100, 70) if W >= H else (80, 230)   # vertical (Shorts): keep clear of top/bottom UI
GOLD = (255, 196, 40); WHITE = (245, 247, 250); RED = (232, 52, 52); GREEN = (0, 200, 110); CYAN = (60, 190, 255)
ORANGE = (255, 140, 40); MUTED = (150, 160, 172); NAVY = (8, 12, 20)
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, 'data'); TILES = os.path.join(DATA, 'tiles')
FONT_DIR = '/usr/share/fonts/opentype/inter'

# ---------------- helpers ----------------
def clamp(x, a=0.0, b=1.0): return a if x < a else (b if x > b else x)
def prog(t, t0, d): return clamp((t - t0)/d) if d > 0 else (1.0 if t >= t0 else 0.0)
def eout(u): return 1 - (1 - u)**3
def ein(u): return u**3
def ease(u): return 3*u*u - 2*u*u*u if 0 < u < 1 else (0.0 if u <= 0 else 1.0)
def eback(u, s=1.6):
    u = clamp(u); u -= 1; return u*u*((s + 1)*u + s) + 1
@functools.lru_cache(None)
def _tf(w): return skia.Typeface.MakeFromFile(f'{FONT_DIR}/Inter-{w}.otf')
@functools.lru_cache(None)
def font(size, w='Bold'):
    f = skia.Font(_tf(w), size); f.setSubpixel(True); f.setEdging(skia.Font.Edging.kAntiAlias); return f
def paint(c, a=1.0, stroke=None, blur=None, cap=True):
    p = skia.Paint(AntiAlias=True); p.setColor(skia.Color4f(c[0]/255, c[1]/255, c[2]/255, clamp(a)))
    if stroke: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(stroke); p.setStrokeJoin(skia.Paint.kRound_Join)
    if stroke and cap: p.setStrokeCap(skia.Paint.kRound_Cap)
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    return p
def tw(s, size, w='Bold', track=0.0):
    f = font(size, w); return f.measureText(s) + (track*size*(len(s) - 1) if track else 0)
def fit(s, size, w, maxw, track=0.0):
    t = tw(s, size, w, track)
    return size if t <= maxw else max(10, int(size*maxw/t))
def text(c, s, x, y, size, color, a=1.0, w='Bold', track=0.0, align='l', shadow=True, safe=True, maxw=None):
    """draw text; shrinks to maxw (default title-safe width) and clamps inside the safe area"""
    if a <= 0 or not s: return 0
    mw = maxw or (W - 2*SAFE_X)
    size = fit(s, size, w, mw, track); total = tw(s, size, w, track); f = font(size, w)
    x0 = x - total/2 if align == 'c' else (x - total if align == 'r' else x)
    if safe: x0 = min(max(x0, SAFE_X), W - SAFE_X - total)
    if shadow:
        sp = paint((0, 0, 0), 0.55*a, blur=6)
        _draw(c, s, x0 + 2, y + 3, f, sp, track, size)
    _draw(c, s, x0, y, f, paint(color, a), track, size)
    return total
def _draw(c, s, x, y, f, p, track, size):
    if not track: c.drawString(s, x, y, f, p); return
    for ch in s: c.drawString(ch, x, y, f, p); x += f.measureText(ch) + track*size
def wrap(s, size, w, maxw):
    out, cur = [], ''
    for wd in s.split():
        if tw((cur + ' ' + wd).strip(), size, w) > maxw and cur: out.append(cur); cur = wd
        else: cur = (cur + ' ' + wd).strip()
    if cur: out.append(cur)
    return out

class Encoder:
    def __init__(self, out, fps=FPS):
        os.makedirs(os.path.dirname(out) or '.', exist_ok=True)
        self.p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-',
                                   '-c:v', 'libx264', '-preset', 'fast', '-crf', '16', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    def write(self, surf): self.p.stdin.write(surf.makeImageSnapshot().tobytes())
    def close(self): self.p.stdin.close(); self.p.wait()

def render(draw_fn, dur, out, preview=None):
    surf = skia.Surface(W, H); enc = Encoder(out); n = int(round(dur*FPS)); pv = set(int(p*FPS) for p in (preview or []))
    for k in range(n):
        c = surf.getCanvas(); c.clear(skia.Color4f(0, 0, 0, 1)); draw_fn(c, k/FPS)
        enc.write(surf)
        if k in pv: surf.makeImageSnapshot().save(out.replace('.mp4', f'_{sorted(pv).index(k)}.png'))
    enc.close()

# ---------------- geography ----------------
def merc(lon, lat):
    lat = max(-85.0, min(85.0, lat)); s = math.sin(math.radians(lat))
    return (lon + 180)/360, 0.5 - math.log((1 + s)/(1 - s))/(4*math.pi)
@functools.lru_cache(None)
def _geo(name): return json.load(open(f'{DATA}/{name}.geojson'))
def _rings(geom):
    if geom['type'] == 'Polygon': return [geom['coordinates']]
    if geom['type'] == 'MultiPolygon': return geom['coordinates']
    return []
@functools.lru_cache(None)
def country_path(name):
    """skia path in normalized mercator units (0..1)"""
    for f in _geo('ne_50m_admin_0_countries')['features']:
        p = f['properties']
        if name in (p.get('ADMIN'), p.get('NAME'), p.get('NAME_LONG'), p.get('SOVEREIGNT')):
            path = skia.Path()
            for poly in _rings(f['geometry']):
                for ring in poly:
                    for i, (lo, la) in enumerate(ring):
                        x, y = merc(lo, la)
                        (path.moveTo if i == 0 else path.lineTo)(x, y)
                    path.close()
            return path
    for f in _geo('eth_adm1')['features']:   # Ethiopian regions (Natural Earth admin-1)
        if f['properties']['name'] == name:
            path = skia.Path()
            for poly in _rings(f['geometry']):
                for ring in poly:
                    for i, (lo, la) in enumerate(ring):
                        x, y = merc(lo, la); (path.moveTo if i == 0 else path.lineTo)(x, y)
                    path.close()
            return path
    raise KeyError(name)
@functools.lru_cache(None)
def borders_path():
    path = skia.Path()
    for f in _geo('ne_50m_admin_0_countries')['features']:
        for poly in _rings(f['geometry']):
            for ring in poly:
                for i, (lo, la) in enumerate(ring):
                    x, y = merc(lo, la); (path.moveTo if i == 0 else path.lineTo)(x, y)
                path.close()
    return path
@functools.lru_cache(None)
def rivers_path(rank=5):
    path = skia.Path()
    for f in _geo('ne_50m_rivers_lake_centerlines')['features']:
        if (f['properties'].get('scalerank') or 9) > rank: continue
        g = f['geometry']; lines = g['coordinates'] if g['type'] == 'MultiLineString' else [g['coordinates']]
        for ln in lines:
            for i, (lo, la) in enumerate(ln):
                x, y = merc(lo, la); (path.moveTo if i == 0 else path.lineTo)(x, y)
    return path

# ---------------- tiles ----------------
LAYERS = {'bm': ('bluemarble_3857', 8), 's2': ('s2cloudless-2023_3857', 15)}
_mem = {}; _lock = threading.Lock()
def tile_file(layer, z, x, y):
    n = 2**z; x %= n
    if not 0 <= y < n: return None
    name, _ = LAYERS[layer]; f = f'{TILES}/{layer}/{z}/{x}_{y}.jpg'
    if not os.path.exists(f):
        os.makedirs(os.path.dirname(f), exist_ok=True)
        url = f'https://tiles.maps.eox.at/wmts/1.0.0/{name}/default/g/{z}/{y}/{x}.jpg'
        r = subprocess.run(['curl', '-sSf', '-m', '30', '-o', f + '.part', url], capture_output=True)
        if r.returncode != 0: return None
        os.rename(f + '.part', f)
    return f
def tile_img(layer, z, x, y):
    k = (layer, z, x % (2**z), y)
    with _lock:
        if k in _mem: return _mem[k]
    f = tile_file(layer, z, x, y)
    im = skia.Image.open(f) if f else None
    with _lock:
        if len(_mem) > 3000: _mem.clear()
        _mem[k] = im
    return im
def prefetch(layer, z, x0, x1, y0, y1):
    jobs = [(layer, z, x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)]
    with ThreadPoolExecutor(16) as ex: list(ex.map(lambda a: tile_file(*a), jobs))

# ---------------- map scene ----------------
class Cam:
    """keys: (t, lon, lat, zoom, tilt_deg, rot_deg) ; zoom is web-mercator zoom (256px tiles), output drawn at 1:1"""
    def __init__(self, keys): self.k = keys
    def at(self, t):
        k = self.k
        if t <= k[0][0]: return k[0][1:]
        for a, b in zip(k, k[1:]):
            if t <= b[0]:
                u = ease((t - a[0])/(b[0] - a[0]))
                ax, ay = merc(a[1], a[2]); bx, by = merc(b[1], b[2])
                z = a[3] + (b[3] - a[3])*u
                # move in mercator space weighted by zoom so big zooms feel natural
                x = ax + (bx - ax)*u; y = ay + (by - ay)*u
                lon = x*360 - 180; lat = math.degrees(math.atan(math.sinh(math.pi*(1 - 2*y))))
                return lon, lat, z, a[4] + (b[4] - a[4])*u, a[5] + (b[5] - a[5])*u
        return k[-1][1:]

PAD = 1.5   # offscreen map surface is larger than the screen so tilt never shows edges
MW, MH = int(W*PAD), int(H*PAD)
class Map:
    def __init__(self, keys, dur, layer='s2', kicker='', title='', header='TL', focus=(), dim=0.45, rivers=5, labels=(),
                 credit=None, hud=True, grade=1.0, borders=True, fade_in=0.35):
        self.cam = Cam(keys); self.dur = dur; self.layer = layer; self.kicker = kicker; self.title = title; self.header = header
        self.focus = list(focus); self.dim = dim; self.rivers = rivers; self.labels = labels; self.items = []; self.hud = hud
        self.grade = grade; self.borders = borders; self.fade_in = fade_in
        self.credit = credit or ('Imagery: EOX Sentinel-2 cloudless 2023 (contains modified Copernicus data)' if layer == 's2'
                                 else 'Imagery: NASA Blue Marble via EOX') + ' · Borders: Natural Earth · Animation: Africa Power Watch'
        self.msurf = skia.Surface(MW, MH); self.vig = _vignette()
    def add(self, *its): self.items += its; return self
    # world (normalized mercator) -> offscreen pixel at camera
    def _m(self, cam):
        lon, lat, z, tilt, rot = cam; cx, cy = merc(lon, lat); s = 256*2**z
        m = skia.Matrix(); m.setTranslate(-cx*s, -cy*s); m.postScale(1, 1)
        m2 = skia.Matrix.Scale(s, s); m2.postTranslate(-cx*s, -cy*s); m2.postRotate(rot); m2.postTranslate(MW/2, MH/2)
        return m2, s
    def _persp(self, tilt):
        """homography mapping the offscreen surface to the screen with a tilt (top edge recedes)"""
        k = math.tan(math.radians(tilt))*0.42
        src = [skia.Point(0, 0), skia.Point(MW, 0), skia.Point(MW, MH), skia.Point(0, MH)]
        ox, oy = (MW - W)/2, (MH - H)/2
        inset = min(MW*k*0.5, ox*0.92); lift = min(MH*k*0.35, oy*0.9)
        dst = [skia.Point(-ox + inset, -oy + lift), skia.Point(W + ox - inset, -oy + lift), skia.Point(W + ox, H + oy), skia.Point(-ox, H + oy)]
        M = skia.Matrix(); M.setPolyToPoly(src, dst); return M
    def P(self, lon, lat, cam=None):
        """lon/lat -> screen point"""
        cam = cam or self._cam; m, s = self._m(cam); x, y = merc(lon, lat); p = m.mapXY(x, y); return tuple(self._M.mapXY(p.x(), p.y()))
    def draw(self, c, t):
        cam = self.cam.at(t); self._cam = cam; lon, lat, z, tilt, rot = cam
        m, s = self._m(cam); self._M = self._persp(tilt)
        mc = self.msurf.getCanvas(); mc.clear(skia.Color4f(0.02, 0.04, 0.08, 1))
        if self._base(mc, m, s, t, cam):
            for it in self.items:
                if getattr(it, 'layer', 'top') == 'ground': it.draw(self, mc, t, m, s)
            return self._finish(c, t, cam)
        # tiles
        name, zmax = LAYERS[self.layer]; tz = int(min(zmax, max(1, math.floor(z + 0.35)))); n = 2**tz; ts = s/n
        cx, cy = merc(lon, lat); x0, x1, y0, y1 = _trange(cx, cy, s, n, rot)
        mc.save(); mc.concat(m)
        smp = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
        for ty in range(max(0, y0), min(n - 1, y1) + 1):
            for tx in range(x0, x1 + 1):
                im = tile_img(self.layer, tz, tx, ty)
                if im is None: continue
                r = skia.Rect.MakeXYWH(tx/n, ty/n, 1/n + 0.3/s, 1/n + 0.3/s)
                mc.drawImageRect(im, r, smp)
        mc.restore()
        # grade: darken and cool the imagery so graphics pop
        mc.drawRect(skia.Rect.MakeWH(MW, MH), paint((6, 14, 28), 0.30*self.grade))
        mc.save(); mc.concat(m)
        if self.focus:
            fp = skia.Path()
            for fo in self.focus: fp.addPath(country_path(fo[0]))
            if self.dim:
                if not hasattr(self, '_out'):
                    o = skia.Path(); o.addRect(skia.Rect.MakeXYWH(-1, -1, 3, 3)); self._out = skia.Op(o, fp, skia.PathOp.kDifference_PathOp)
                if self._out: mc.drawPath(self._out, paint((2, 6, 14), self.dim*clamp(t/0.8)))
        if self.borders: mc.drawPath(borders_path(), paint((235, 240, 248), 0.35, stroke=1.3/s))
        if self.rivers: mc.drawPath(rivers_path(self.rivers), paint((90, 190, 255), 0.55, stroke=1.6/s))
        for fo in self.focus:
            name_, col = fo[0], fo[1]; cp = country_path(name_)
            mc.drawPath(cp, paint(col, 0.10))
            mc.drawPath(cp, paint(col, 0.55, stroke=9/s, blur=6/s)); mc.drawPath(cp, paint(col, 1.0, stroke=2.6/s))
        mc.restore()
        for it in self.items:
            if getattr(it, 'layer', 'top') == 'ground': it.draw(self, mc, t, m, s)
        return self._finish(c, t, cam)
    def _base(self, mc, m, s, t, cam): return False   # subclasses draw their own base map and return True
    def _overlay(self, c, t, cam): pass                 # e.g. parallax clouds
    def _finish(self, c, t, cam):
        img = self.msurf.makeImageSnapshot()
        c.save(); c.concat(self._M); c.drawImage(img, 0, 0, skia.SamplingOptions(skia.FilterMode.kLinear)); c.restore()
        self._overlay(c, t, cam)
        c.drawImage(self.vig, 0, 0)
        for lab in self.labels: self._label(c, t, *lab)
        for it in sorted([i for i in self.items if getattr(i, 'layer', 'top') == 'top'], key=lambda i: getattr(i, 'z', 5)): it.draw(self, c, t)
        if self.hud: self._hud(c, t, cam)
        self._header(c, t)
        text(c, self.credit, W - SAFE_X, H - SAFE_Y + 22, 15, (210, 216, 226), 0.65, 'Medium', align='r', shadow=False)
        if t < self.fade_in: c.drawRect(skia.Rect.MakeWH(W, H), paint((0, 0, 0), 1 - t/self.fade_in))
    def _label(self, c, t, s, lon, lat, size=22, a=0.55, t0=0.3):
        x, y = self.P(lon, lat)
        if not (SAFE_Y + 30 < y < H - SAFE_Y - 30): return
        aa = a*eout(prog(t, t0, 0.8))
        text(c, s.upper(), x, y, size, (230, 236, 244), aa, 'SemiBold', track=0.3, align='c')
    def _header(self, c, t):
        if not (self.kicker or self.title): return
        a = eout(prog(t, 0.15, 0.45)); kf, tf = 22, 46
        tsize = fit(self.title, tf, 'Black', 900); bw = max(tw(self.kicker.upper(), kf, 'ExtraBold', 0.18), tw(self.title, tsize, 'Black')) + 64; bh = 112
        x = SAFE_X if self.header == 'TL' else W - SAFE_X - bw; y = SAFE_Y + 10
        dx = (1 - a)*(-40 if self.header == 'TL' else 40)
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x + dx, y, bw, bh), 6, 6), paint(NAVY, 0.78*a))
        c.drawRect(skia.Rect.MakeXYWH(x + dx, y, 6, bh), paint(GOLD, a))
        text(c, self.kicker.upper(), x + dx + 30, y + 40, kf, GOLD, a, 'ExtraBold', 0.18, safe=False, shadow=False)
        n = int(len(self.title)*clamp(prog(t, 0.35, 0.6)))
        text(c, self.title[:n], x + dx + 30, y + 88, tsize, WHITE, a, 'Black', safe=False, shadow=False)
    def _hud(self, c, t, cam):
        a = 0.75*eout(prog(t, 0.2, 0.6)); L = 34; mx, my = SAFE_X - 40, SAFE_Y - 30
        p = paint(WHITE, a*0.8, stroke=2, cap=False)
        for (x, y, sx, sy) in [(mx, my, 1, 1), (W - mx, my, -1, 1), (mx, H - my, 1, -1), (W - mx, H - my, -1, -1)]:
            c.drawLine(x, y, x + sx*L, y, p); c.drawLine(x, y, x, y + sy*L, p)
        lon, lat = cam[0], cam[1]
        s = f"{abs(lat):.2f}°{'N' if lat >= 0 else 'S'}  {abs(lon):.2f}°{'E' if lon >= 0 else 'W'}"
        text(c, s, W - SAFE_X, SAFE_Y + 4, 16, WHITE, a*0.8, 'SemiBold', track=0.1, align='r', shadow=False) if self.header == 'TL' else \
            text(c, s, SAFE_X, SAFE_Y + 4, 16, WHITE, a*0.8, 'SemiBold', track=0.1, shadow=False)
        # scale bar
        z = cam[2]; mpp = 156543.03*math.cos(math.radians(lat))/2**z; km = 180*mpp/1000
        nice = [1, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000]; v = max([x for x in nice if x <= km] or [1]); px = v*1000/mpp
        y = H - SAFE_Y - 6; c.drawLine(SAFE_X, y, SAFE_X + px, y, paint(WHITE, a, stroke=2));
        text(c, f'{v:,} km', SAFE_X + px + 12, y + 6, 15, WHITE, a, 'SemiBold', shadow=False)
    def render(self, out, preview=None): render(self.draw, self.dur, out, preview)
    def prefetch(self):
        name, zmax = LAYERS[self.layer]; need = set()
        for k in range(int(self.dur*10) + 1):
            lon, lat, z, tilt, rot = self.cam.at(k/10); tz = int(min(zmax, max(1, math.floor(z + 0.35)))); n = 2**tz
            cx, cy = merc(lon, lat); x0, x1, y0, y1 = _trange(cx, cy, 256*2**z, n, rot)
            for x in range(x0, x1 + 1):
                for y in range(max(0, y0), min(n - 1, y1) + 1): need.add((self.layer, tz, x, y))
        with ThreadPoolExecutor(24) as ex: list(ex.map(lambda a: tile_file(*a), sorted(need)))
        return len(need)

def _trange(cx, cy, s, n, rot):
    r = math.radians(rot); hw = (abs(MW*math.cos(r)) + abs(MH*math.sin(r)))/2/s*1.05; hh = (abs(MW*math.sin(r)) + abs(MH*math.cos(r)))/2/s*1.05
    return int(math.floor((cx - hw)*n)), int(math.floor((cx + hw)*n)), int(math.floor((cy - hh)*n)), int(math.floor((cy + hh)*n))

@functools.lru_cache(None)
def _vignette():
    s = skia.Surface(W, H); c = s.getCanvas(); c.clear(skia.Color4f(0, 0, 0, 0)); p = skia.Paint()
    p.setShader(skia.GradientShader.MakeRadial((W/2, H/2), W*0.72, [skia.Color4f(0, 0, 0, 0), skia.Color4f(0, 0, 0, 0.55)], [0.5, 1.0]))
    c.drawRect(skia.Rect.MakeWH(W, H), p); return s.makeImageSnapshot()

def safe_pt(x, y, w=0, h=0):
    return min(max(x, SAFE_X + w/2), W - SAFE_X - w/2), min(max(y, SAFE_Y + h/2), H - SAFE_Y - h/2)

# ---------------- map items (screen-space, drawn after the tilt) ----------------
class PinDrop:
    z = 7
    def __init__(self, lat, lon, t, label='', color=RED, sub=''):
        self.ll, self.t, self.s, self.c, self.sub = (lat, lon), t, label, color, sub
    def draw(self, m, c, t):
        if t < self.t: return
        x, y = m.P(self.ll[1], self.ll[0]); u = prog(t, self.t, 0.55); d = eback(u)
        py = y - 70*(1 - eout(u))
        for k in range(2):
            ph = ((t - self.t)/1.6 + k/2) % 1
            c.drawCircle(x, y, 10 + ph*60, paint(self.c, 0.55*(1 - ph)*clamp(u*2), stroke=3))
        c.drawCircle(x, y, 7, paint(self.c, clamp(u*3)))
        R = 17*d
        c.drawLine(x, py - 4, x, y, paint(self.c, clamp(u*2), stroke=3))
        c.drawCircle(x, py - R - 6, R*1.6, paint(self.c, 0.35, blur=10)); c.drawCircle(x, py - R - 6, R, paint(self.c, 1)); c.drawCircle(x, py - R - 6, R*0.4, paint(WHITE, 1))
        if self.s:
            a = eout(prog(t, self.t + 0.35, 0.4)); size = 34; bw = tw(self.s, size, 'Black') + 44; bh = 56
            lx, ly = safe_pt(x, py - 2*R - 52, bw, bh)
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(lx - bw/2, ly - bh/2, bw, bh), 8, 8), paint(NAVY, 0.82*a))
            c.drawRect(skia.Rect.MakeXYWH(lx - bw/2, ly + bh/2 - 4, bw, 4), paint(self.c, a))
            text(c, self.s, lx, ly + 12, size, WHITE, a, 'Black', align='c', shadow=False)
            if self.sub: text(c, self.sub, lx, ly - bh/2 - 12, 20, (230, 236, 244), a, 'SemiBold', align='c')

class Dot:
    z = 6
    def __init__(self, lat, lon, t, label='', color=WHITE, side='R', size=24, big=False):
        self.ll, self.t, self.s, self.c, self.side, self.size, self.big = (lat, lon), t, label, color, side, size, big
    def draw(self, m, c, t):
        if t < self.t: return
        x, y = m.P(self.ll[1], self.ll[0]); u = eback(prog(t, self.t, 0.4)); a = clamp(prog(t, self.t, 0.25))
        r = (9 if self.big else 6)*u
        c.drawCircle(x, y, r*2.4, paint(self.c, 0.3*a, blur=6)); c.drawCircle(x, y, r, paint(self.c, a)); c.drawCircle(x, y, r + 3, paint(NAVY, a*0.8, stroke=2))
        if self.s:
            f = self.size; w = tw(self.s.upper(), f, 'ExtraBold', 0.08); side = self.side
            if side == 'R' and x + 18 + w > W - SAFE_X: side = 'L'
            if side == 'L' and x - 18 - w < SAFE_X: side = 'R'
            lx = x + 18 if side == 'R' else x - 18 - w
            text(c, self.s.upper(), lx, y + f*0.36, f, self.c if self.c != WHITE else WHITE, a, 'ExtraBold', 0.08)

class Badge:
    z = 8
    def __init__(self, lat, lon, t, s, color=GOLD, size=34, dy=0):
        self.ll, self.t, self.s, self.c, self.size, self.dy = (lat, lon), t, s, color, size, dy
    def draw(self, m, c, t):
        if t < self.t: return
        x, y = m.P(self.ll[1], self.ll[0]); y += self.dy; u = eback(prog(t, self.t, 0.45)); a = clamp(prog(t, self.t, 0.2))
        size = fit(self.s, self.size, 'Black', W - 2*SAFE_X - 60); bw = tw(self.s, size, 'Black') + 52; bh = size + 30
        x, y = safe_pt(x, y, bw, bh)
        c.save(); c.translate(x, y); c.scale(u, u)
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-bw/2, -bh/2, bw, bh), bh/2, bh/2), paint(NAVY, 0.88*a))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-bw/2, -bh/2, bw, bh), bh/2, bh/2), paint(self.c, a, stroke=3))
        text(c, self.s, 0, size*0.36, size, self.c, a, 'Black', align='c', safe=False, shadow=False)
        c.restore()

def _smooth(pts, it=2):
    for _ in range(it):
        if len(pts) < 3: return pts
        q = [pts[0]]
        for a, b in zip(pts, pts[1:]): q += [(0.75*a[0] + 0.25*b[0], 0.75*a[1] + 0.25*b[1]), (0.25*a[0] + 0.75*b[0], 0.25*a[1] + 0.75*b[1])]
        q.append(pts[-1]); pts = q
    return pts
def _seg_path(pts, u):
    path = skia.Path(); path.moveTo(*pts[0])
    for p in pts[1:]: path.lineTo(*p)
    if u >= 1: return path, pts[-1], None
    meas = skia.PathMeasure(path, False); L = meas.getLength(); seg = skia.Path(); meas.getSegment(0, L*u, seg, True)
    pos, tan = meas.getPosTan(L*u); return seg, (pos.x(), pos.y()), (tan.x(), tan.y())

class Route:
    """animated line along waypoints (lat, lon); optional arrow head and dashes"""
    z = 4
    def __init__(self, way, t0, t1, color=GOLD, width=5, dashed=False, arrow=False, glow=True):
        self.way, self.t0, self.t1, self.c, self.w, self.d, self.ar, self.g = way, t0, t1, color, width, dashed, arrow, glow
    def draw(self, m, c, t):
        if t < self.t0: return
        u = ease(prog(t, self.t0, self.t1 - self.t0)); pts = _smooth([m.P(lo, la) for la, lo in self.way])
        seg, head, tan = _seg_path(pts, u)
        if self.g: c.drawPath(seg, paint(self.c, 0.35, stroke=self.w*3.2, blur=8))
        p = paint(self.c, 1, stroke=self.w)
        if self.d: p.setPathEffect(skia.DashPathEffect.Make([18, 12], -t*40))
        c.drawPath(seg, p)
        if self.ar and u > 0.02:
            if tan is None:
                a, b = pts[-2], pts[-1]; tan = (b[0] - a[0], b[1] - a[1]); n = math.hypot(*tan) or 1; tan = (tan[0]/n, tan[1]/n)
            hx, hy = head; L = self.w*4.5; nx, ny = -tan[1], tan[0]
            tri = skia.Path(); tri.moveTo(hx + tan[0]*L*0.6, hy + tan[1]*L*0.6); tri.lineTo(hx - tan[0]*L + nx*L*0.7, hy - tan[1]*L + ny*L*0.7)
            tri.lineTo(hx - tan[0]*L - nx*L*0.7, hy - tan[1]*L - ny*L*0.7); tri.close(); c.drawPath(tri, paint(self.c, 1))
        else:
            if u < 1: c.drawCircle(head[0], head[1], self.w*1.4, paint(WHITE, 0.95))

class Arc:
    """flight arc between two points, drawn as a lifted curve with a travelling plane dot"""
    z = 5
    def __init__(self, a, b, t0, dur=1.2, color=GOLD, width=3, lift=0.22, loop=True):
        self.a, self.b, self.t0, self.dur, self.c, self.w, self.lift, self.loop = a, b, t0, dur, color, width, lift, loop
    def draw(self, m, c, t):
        if t < self.t0: return
        p0 = m.P(self.a[1], self.a[0]); p1 = m.P(self.b[1], self.b[0]); mx, my = (p0[0] + p1[0])/2, (p0[1] + p1[1])/2
        d = math.hypot(p1[0] - p0[0], p1[1] - p0[1]); cx, cy = mx, my - d*self.lift
        pts = [((1 - s)**2*p0[0] + 2*(1 - s)*s*cx + s*s*p1[0], (1 - s)**2*p0[1] + 2*(1 - s)*s*cy + s*s*p1[1]) for s in np.linspace(0, 1, 40)]
        u = ease(prog(t, self.t0, self.dur)); seg, head, _ = _seg_path(pts, u)
        c.drawPath(seg, paint(self.c, 0.3, stroke=self.w*3, blur=6)); c.drawPath(seg, paint(self.c, 0.9, stroke=self.w))
        if u >= 1:
            c.drawCircle(p1[0], p1[1], 5, paint(self.c, 1))
            if self.loop:
                f = ((t - self.t0 - self.dur)/2.6) % 1; k = int(f*39); q = pts[k]
                c.drawCircle(q[0], q[1], 7, paint(WHITE, 0.35, blur=5)); c.drawCircle(q[0], q[1], 4, paint(WHITE, 0.95))
        else: c.drawCircle(head[0], head[1], 5, paint(WHITE, 1))

class Zone:
    """filled polygon (lat, lon) with pulsing outline and optional label"""
    z = 3
    def __init__(self, poly, t, color=GOLD, label='', fill=0.22):
        self.poly, self.t, self.c, self.label, self.fill = poly, t, color, label, fill
    def draw(self, m, c, t):
        if t < self.t: return
        a = eout(prog(t, self.t, 0.6)); pts = [m.P(lo, la) for la, lo in self.poly]
        p = skia.Path(); p.moveTo(*pts[0]); [p.lineTo(*q) for q in pts[1:]]; p.close()
        c.drawPath(p, paint(self.c, self.fill*a)); pulse = 0.6 + 0.4*math.sin((t - self.t)*4)
        dp = paint(self.c, a*pulse, stroke=3); dp.setPathEffect(skia.DashPathEffect.Make([14, 8], -t*30)); c.drawPath(p, dp)
        if self.label:
            cx = sum(q[0] for q in pts)/len(pts); cy = sum(q[1] for q in pts)/len(pts)
            text(c, self.label.upper(), cx, cy + 8, 22, self.c, a, 'ExtraBold', 0.12, align='c')

class Legend:
    z = 9
    def __init__(self, items, t=0.8): self.items, self.t = items, t
    def draw(self, m, c, t):
        a = eout(prog(t, self.t, 0.5))
        if a <= 0: return
        f = 20; w = max(tw(s, f, 'SemiBold') for s, _, _ in self.items) + 90; h = 22 + 34*len(self.items)
        x, y = SAFE_X, H - SAFE_Y - 40 - h
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), 6, 6), paint(NAVY, 0.78*a))
        for i, (s, col, kind) in enumerate(self.items):
            yy = y + 28 + 34*i
            if kind == 'line': c.drawLine(x + 18, yy - 6, x + 54, yy - 6, paint(col, a, stroke=4))
            else: c.drawRect(skia.Rect.MakeXYWH(x + 18, yy - 16, 36, 18), paint(col, 0.8*a))
            text(c, s, x + 68, yy, f, WHITE, a, 'SemiBold', shadow=False)

class Callout:
    """screen-space info box anchored to a point with a leader line; stays in the safe area"""
    z = 9
    def __init__(self, lat, lon, t, title, lines=(), color=GOLD, side='R', dy=-120, width=420):
        self.ll, self.t, self.title, self.lines, self.c, self.side, self.dy, self.w = (lat, lon), t, title, lines, color, side, dy, width
    def draw(self, m, c, t):
        if t < self.t: return
        a = eout(prog(t, self.t, 0.45)); x, y = m.P(self.ll[1], self.ll[0])
        h = 64 + 34*len(self.lines); bw = self.w
        bx = x + 80 if self.side == 'R' else x - 80 - bw; by = y + self.dy - h/2
        bx, by = min(max(bx, SAFE_X), W - SAFE_X - bw), min(max(by, SAFE_Y + 130), H - SAFE_Y - 40 - h)
        ex = bx if bx > x else bx + bw; ey = by + h/2
        u = eout(prog(t, self.t, 0.3)); c.drawLine(x, y, x + (ex - x)*u, y + (ey - y)*u, paint(self.c, a, stroke=2))
        c.drawCircle(x, y, 6, paint(self.c, a))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(bx, by, bw, h), 8, 8), paint(NAVY, 0.88*a))
        c.drawRect(skia.Rect.MakeXYWH(bx, by, 6, h), paint(self.c, a))
        text(c, self.title, bx + 26, by + 44, 30, self.c, a, 'Black', maxw=bw - 40, shadow=False)
        for i, s in enumerate(self.lines): text(c, s, bx + 26, by + 82 + 34*i, 22, WHITE, eout(prog(t, self.t + 0.15 + 0.1*i, 0.4)), 'SemiBold', maxw=bw - 40, shadow=False)

class Ring:
    """distance ring (km) around a point"""
    z = 3
    def __init__(self, lat, lon, km, t, color=WHITE, label=''):
        self.ll, self.km, self.t, self.c, self.label = (lat, lon), km, t, color, label
    def draw(self, m, c, t):
        if t < self.t: return
        u = eout(prog(t, self.t, 0.9)); la, lo = self.ll; pts = []
        for k in range(73):
            b = 2*math.pi*k/72; dla = self.km/111*math.cos(b)*u; dlo = self.km/(111*math.cos(math.radians(la)))*math.sin(b)*u
            pts.append(m.P(lo + dlo, la + dla))
        p = skia.Path(); p.moveTo(*pts[0]); [p.lineTo(*q) for q in pts[1:]]
        dp = paint(self.c, 0.85*u, stroke=2.5); dp.setPathEffect(skia.DashPathEffect.Make([10, 8], 0)); c.drawPath(p, dp)
        if self.label: text(c, self.label, pts[18][0] + 12, pts[18][1], 20, self.c, u, 'ExtraBold', 0.06)

# ---------------- cards ----------------
@functools.lru_cache(None)
def card_bg():
    """deep navy background with a faint satellite Africa and grain (static, cached)"""
    s = skia.Surface(W, H); c = s.getCanvas(); c.clear(skia.Color4f(0.03, 0.05, 0.09, 1))
    try:
        m = Map([(0, 18, 3, 3.3, 0, 0)], 1, hud=False, borders=True, rivers=0); m.credit = ''
        sub = skia.Surface(W, H); m.draw(sub.getCanvas(), 5.0); img = sub.makeImageSnapshot()
        p = skia.Paint(); p.setAlphaf(0.16); c.drawImage(img, 0, 0, skia.SamplingOptions(), p)
    except Exception: pass
    p = skia.Paint(); p.setShader(skia.GradientShader.MakeRadial((W*0.5, H*0.45), W*0.7, [skia.Color4f(0.05, 0.08, 0.14, 0.0), skia.Color4f(0.0, 0.0, 0.02, 0.85)], [0.3, 1.0]))
    c.drawRect(skia.Rect.MakeWH(W, H), p)
    rng = np.random.default_rng(3); g = (rng.random((H, W)) * 18).astype(np.uint8)
    arr = np.zeros((H, W, 4), np.uint8); arr[..., :3] = g[..., None]; arr[..., 3] = 22
    c.drawImage(skia.Image.fromarray(arr, colorType=skia.kRGBA_8888_ColorType), 0, 0)
    c.drawRect(skia.Rect.MakeXYWH(SAFE_X, SAFE_Y + 20, W - 2*SAFE_X, 1.5), paint(GOLD, 0.25))
    c.drawRect(skia.Rect.MakeXYWH(SAFE_X, H - SAFE_Y - 20, W - 2*SAFE_X, 1.5), paint(GOLD, 0.25))
    text(c, 'AFRICA POWER WATCH', W - SAFE_X, H - SAFE_Y - 34, 15, (190, 198, 210), 0.6, 'ExtraBold', 0.3, align='r', shadow=False)
    return s.makeImageSnapshot()

class Card:
    def __init__(self, dur, fn, accent=GOLD): self.dur, self.fn, self.accent = dur, fn, accent
    def draw(self, c, t):
        c.drawImage(card_bg(), 0, 0)
        nf = getattr(self, 'nofade', False); z = 1.0 if nf else 1.0 + 0.02*t/self.dur; c.save(); c.translate(W/2, H/2); c.scale(z, z); c.translate(-W/2, -H/2)
        self.fn(c, t); c.restore()
        if nf: return
        a = 1 - prog(t, self.dur - 0.25, 0.25)
        if t < 0.25: c.drawRect(skia.Rect.MakeWH(W, H), paint((0, 0, 0), 1 - t/0.25))
        if a < 1: c.drawRect(skia.Rect.MakeWH(W, H), paint((0, 0, 0), 1 - a))
    def render(self, out, preview=None): render(self.draw, self.dur, out, preview)

def kicker(c, s, x, y, t, t0=0.1, color=GOLD, align='l'):
    a = eout(prog(t, t0, 0.4)); w = tw(s, 26, 'ExtraBold', 0.2)
    x0 = x if align == 'l' else x - w/2
    c.drawRect(skia.Rect.MakeXYWH(x0, y - 44, 60*a, 5), paint(color, a))
    text(c, s, x, y, 26, color, a, 'ExtraBold', 0.2, align=align, shadow=False)
def rise(c, s, x, y, size, color, t, t0, w='Bold', align='l'):
    a = eout(prog(t, t0, 0.45)); text(c, s, x, y + 24*(1 - a), size, color, a, w, align=align)
def pop(c, s, x, y, size, color, t, t0, w='Black', align='l'):
    u = prog(t, t0, 0.45); a = clamp(u*2); sc = 0.85 + 0.15*eback(u)
    size = fit(s, size, w, W - 2*SAFE_X); total = tw(s, size, w); x0 = x - total/2 if align == 'c' else (x - total if align == 'r' else x)
    x0 = min(max(x0, SAFE_X), W - SAFE_X - total)
    c.save(); c.translate(x0 + total/2, y); c.scale(sc, sc); text(c, s, -total/2, 0, size, color, a, w, safe=False); c.restore()
def pill(c, s, x, y, t, t0, color=GOLD, size=40, align='l', textcol=None):
    u = prog(t, t0, 0.4); a = clamp(u*2); size = fit(s, size, 'ExtraBold', W - 2*SAFE_X - 80, 0.06)
    w = tw(s, size, 'ExtraBold', 0.06) + 56; h = size + 30
    x0 = x if align == 'l' else (x - w/2 if align == 'c' else x - w); x0 = min(max(x0, SAFE_X), W - SAFE_X - w)
    sc = 0.85 + 0.15*eback(u); c.save(); c.translate(x0 + w/2, y); c.scale(sc, sc)
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-w/2, -h/2, w, h), h/2, h/2), paint(color, 0.16*a))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-w/2, -h/2, w, h), h/2, h/2), paint(color, a, stroke=3))
    text(c, s, -w/2 + 28, size*0.36, size, textcol or color, a, 'ExtraBold', 0.06, safe=False, shadow=False); c.restore()

def numstr(target, u):
    """count up a formatted number string like '$12.5BN' or '60 million' or '2,500'"""
    import re
    m = re.search(r'[\d][\d,]*\.?\d*', target)
    if not m: return target
    s = m.group(0); val = float(s.replace(',', '')); dec = len(s.split('.')[1]) if '.' in s else 0
    cur = val*eout(u); fmt = f'{{:,.{dec}f}}' if ',' in s else f'{{:.{dec}f}}'
    return target[:m.start()] + fmt.format(cur) + target[m.end():]

def chapter(num, title, dur=2.4):
    def d(c, t):
        a = eout(prog(t, 0.1, 0.4))
        text(c, f'CHAPTER {num}', W/2, 430, 30, GOLD, a, 'ExtraBold', 0.4, align='c')
        u = eout(prog(t, 0.25, 0.5)); c.drawRect(skia.Rect.MakeXYWH(W/2 - 260*u, 470, 520*u, 4), paint(GOLD, u))
        pop(c, title, W/2, 600, 110, WHITE, t, 0.35, align='c')
    return Card(dur, d)
def big(k, value, sub, color=GOLD, dur=5.0, sub2=''):
    def d(c, t):
        kicker(c, k, SAFE_X + 60, 380, t)
        u = prog(t, 0.3, 1.1); s = numstr(value, u); size = fit(value, 200, 'Black', W - 2*SAFE_X - 120)
        text(c, s, SAFE_X + 54, 600, size, color, clamp(u*4), 'Black')
        rise(c, sub, SAFE_X + 60, 690, 46, WHITE, t, 0.8)
        if sub2: rise(c, sub2, SAFE_X + 60, 760, 32, MUTED, t, 1.1, 'SemiBold')
    return Card(dur, d)
def bars(k, rows, dur=6.0, note=''):
    """rows: (label, value_str, frac, color, t0)"""
    def d(c, t):
        kicker(c, k, SAFE_X + 60, 300, t)
        n = len(rows); gap = 150 if n <= 3 else 115; y0 = 430
        for i, (lab, val, fr, col, t0) in enumerate(rows):
            y = y0 + i*gap; a = eout(prog(t, t0, 0.4)); u = eout(prog(t, t0 + 0.15, 1.0))
            text(c, lab, SAFE_X + 60, y, 34, WHITE, a, 'SemiBold')
            bw = (W - 2*SAFE_X - 420); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(SAFE_X + 60, y + 22, bw, 34), 6, 6), paint((255, 255, 255), 0.07*a))
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(SAFE_X + 60, y + 22, max(6, bw*fr*u), 34), 6, 6), paint(col, a))
            text(c, numstr(val, u), SAFE_X + 80 + bw*max(fr*u, 0.004) + 14, y + 52, 40, col, a, 'Black', safe=True)
        if note: rise(c, note, SAFE_X + 60, H - SAFE_Y - 90, 30, MUTED, t, 1.6, 'SemiBold')
    return Card(dur, d)
def timeline(k, events, dur=6.0):
    def d(c, t):
        kicker(c, k, SAFE_X + 60, 330, t)
        n = len(events); x0, x1, y = SAFE_X + 160, W - SAFE_X - 160, 600
        u = eout(prog(t, 0.3, 0.9)); c.drawLine(x0, y, x0 + (x1 - x0)*u, y, paint(GOLD, 0.6, stroke=3))
        for i, (date, lab, col) in enumerate(events):
            x = x0 + (x1 - x0)*(i/(n - 1) if n > 1 else 0.5); tt = 0.5 + 0.45*i; a = eout(prog(t, tt, 0.4)); r = 12*eback(prog(t, tt, 0.4))
            c.drawCircle(x, y, r*2, paint(col, 0.3*a, blur=6)); c.drawCircle(x, y, r, paint(col, a))
            maxw = (x1 - x0)/max(1, n - 1) - 30 if n > 1 else 800
            text(c, date, x, y - 44, 38, col, a, 'Black', align='c', maxw=maxw)
            for j, ln in enumerate(wrap(lab, 28, 'SemiBold', maxw)[:3]): text(c, ln, x, y + 66 + j*38, 28, WHITE, a, 'SemiBold', align='c', maxw=maxw)
    return Card(dur, d)
def pills(k, items, dur=6.0, head=''):
    def d(c, t):
        kicker(c, k, SAFE_X + 60, 300, t)
        if head: rise(c, head, SAFE_X + 60, 400, 64, WHITE, t, 0.2, 'Black')
        y0 = 520 if head else 430
        for i, (s, col) in enumerate(items): pill(c, s, SAFE_X + 60, y0 + i*110, t, 0.5 + 0.4*i, col, 40)
    return Card(dur, d)
def kinetic(k, s, sub='', color=GOLD, dur=4.0, size=130):
    def d(c, t):
        if k: kicker(c, k, W/2, 400, t, 0.05, color, 'c')
        lines = wrap(s, size, 'Black', W - 2*SAFE_X - 40)
        for i, ln in enumerate(lines): pop(c, ln, W/2, 560 + i*(size + 10) - (len(lines) - 1)*size/2, size, color if i == len(lines) - 1 else WHITE, t, 0.15 + 0.12*i, align='c')
        if sub: rise(c, sub, W/2, 560 + len(lines)*size/2 + 80, 40, WHITE, t, 0.6, 'SemiBold', align='c')
    return Card(dur, d)
PAPER = (238, 233, 220); INK = (24, 26, 30)
def source(kick, quote, who, dur=6.0, hl=None, size=50, q=True):
    def d(c, t):
        a = eout(prog(t, 0.05, 0.5)); body = ('“' + quote + '”') if q else quote; wgt = 'SemiBoldItalic' if q else 'SemiBold'
        lines = wrap(body, size, wgt, W - 2*SAFE_X - 500); ph = 330 + len(lines)*size*1.32
        c.save(); c.translate(W/2, H/2 + 40*(1 - a)); c.rotate(-1.2 + 0.4*t/dur); c.translate(-W/2, -H/2)
        top = (H - ph)/2; r = skia.Rect.MakeXYWH(SAFE_X + 160, top, W - 2*SAFE_X - 320, ph)
        c.drawRect(r.makeOffset(10, 16), paint((0, 0, 0), 0.5*a, blur=24)); c.drawRect(r, paint(PAPER, a)); c.drawRect(skia.Rect.MakeXYWH(r.x(), top, r.width(), 12), paint(GOLD, a))
        x = r.x() + 80; text(c, kick.upper(), x, top + 100, 26, (120, 92, 30), a, 'ExtraBold', 0.18, shadow=False, maxw=r.width() - 160)
        f = font(size, wgt); y = top + 210; total = sum(len(l) for l in lines); shown = int(total*clamp(prog(t, 0.45, max(1.0, dur*0.35))))
        for ln in lines:
            vis = ln[:max(0, shown)]; shown -= len(ln)
            if hl and hl in ln and len(vis) == len(ln):
                i = ln.index(hl); x1 = x + f.measureText(ln[:i]); hw = f.measureText(hl)*eout(prog(t, dur*0.45, 0.5))
                c.drawRect(skia.Rect.MakeXYWH(x1 - 6, y - size*0.85, hw + 12, size*1.12), paint((255, 214, 64), 0.75))
            c.drawString(vis, x, y, f, paint(INK, a)); y += size*1.32
        text(c, '— ' + who, x, y + 30, 30, (70, 74, 82), eout(prog(t, dur*0.4, 0.5)), 'SemiBold', shadow=False, maxw=r.width() - 160)
        c.restore()
    return Card(dur, d)
def stamp(year, word, line, color=RED, dur=4.0, sub=''):
    def d(c, t):
        pop(c, year, SAFE_X + 60, 470, 200, WHITE, t, 0.1)
        ls = wrap(line, 50, 'Bold', 1300)
        for i, ln in enumerate(ls): rise(c, ln, SAFE_X + 66, 590 + i*66, 50, (225, 232, 240), t, 0.35 + 0.08*i)
        if sub: rise(c, sub, SAFE_X + 66, 610 + 66*len(ls), 34, MUTED, t, 0.6, 'SemiBold')
        u = prog(t, 0.75, 0.22)
        if u <= 0: return
        sc = 1.9 - 0.9*eout(u); a = clamp(u*1.6); size = fit(word, 110, 'Black', 760, 0.12)
        w = tw(word, size, 'Black', 0.12) + 80
        yw = tw(year, fit(year, 200, 'Black', W - 2*SAFE_X), 'Black'); cx = min(W - SAFE_X - w/2*1.05, max(1400, SAFE_X + 60 + yw + w/2 + 30)); cy = 290 if cx - w/2*1.05 > SAFE_X + 60 + yw + 20 else 185; c.save(); c.translate(cx, cy); c.rotate(-9); c.scale(sc, sc)
        r = skia.Rect.MakeXYWH(-w/2, -82, w, 148); c.drawRect(r, paint(color, 0.12*a)); c.drawRect(r, paint(color, 0.95*a, stroke=9))
        c.drawRect(skia.Rect.MakeXYWH(-w/2 + 14, -68, w - 28, 120), paint(color, 0.6*a, stroke=2.5))
        text(c, word, -tw(word, size, 'Black', 0.12)/2, 34, size, color, 0.95*a, 'Black', 0.12, safe=False, shadow=False); c.restore()
        if 0 < t - 0.75 < 0.3: c.drawRect(skia.Rect.MakeWH(W, H), paint(WHITE, 0.10*(1 - (t - 0.75)/0.3)))
    return Card(dur, d, color)
def checklist(k, items, active=None, dur=5.0, marks=None):
    """items list; active index highlighted; marks: list of 'x'/'?'/'v' per item shown in sequence"""
    def d(c, t):
        kicker(c, k, SAFE_X + 60, 290, t); n = len(items); y = 400; gap = min(128, 560/n)
        for i, s in enumerate(items):
            on = active is None or active == i; a = eout(prog(t, 0.15 + 0.08*i, 0.4))*(1.0 if on else 0.4)
            col = GOLD if (active == i) else WHITE
            r = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(SAFE_X + 40, y - 62, W - 2*SAFE_X - 80, 104), 14, 14)
            if active == i: c.drawRRect(r, paint(GOLD, 0.12*a)); c.drawRRect(r, paint(GOLD, 0.9*a, stroke=2.5))
            text(c, str(i + 1), SAFE_X + 100, y + 14, 56, col, a, 'Black', align='c')
            text(c, s, SAFE_X + 170, y + 12, 42, col, a, 'Bold', maxw=W - 2*SAFE_X - 420)
            if marks:
                tt = 0.9 + 0.35*i; u = eback(prog(t, tt, 0.35))
                if u > 0:
                    mk = marks[i]; colr = {'x': RED, '?': ORANGE, 'v': GREEN}[mk]
                    c.save(); c.translate(W - SAFE_X - 110, y - 8); c.scale(u, u); c.drawCircle(0, 0, 38, paint(colr, 0.95))
                    if mk == 'x': p = paint(WHITE, 1, stroke=8); c.drawLine(-14, -14, 14, 14, p); c.drawLine(14, -14, -14, 14, p)
                    elif mk == 'v': p = paint(WHITE, 1, stroke=8); c.drawLine(-15, 2, -4, 13, p); c.drawLine(-4, 13, 16, -12, p)
                    else: text(c, '?', 0, 16, 48, WHITE, 1, 'Black', align='c', safe=False, shadow=False)
                    c.restore()
            y += gap
    return Card(dur, d)
def versus(k, left, right, dur=6.0):
    """left/right: (title, value, sub, color)"""
    def d(c, t):
        kicker(c, k, W/2, 290, t, 0.05, GOLD, 'c')
        for i, (ti, val, sub, col) in enumerate([left, right]):
            x = W/2 + (-1 if i == 0 else 1)*420; t0 = 0.3 + 0.5*i; a = eout(prog(t, t0, 0.4))
            text(c, ti, x, 430, 40, col, a, 'ExtraBold', 0.08, align='c', maxw=760)
            u = prog(t, t0 + 0.1, 1.0); size = fit(val, 150, 'Black', 760)
            text(c, numstr(val, u), x, 600, size, WHITE, clamp(u*4), 'Black', align='c', maxw=760)
            for j, ln in enumerate(wrap(sub, 32, 'SemiBold', 700)): rise(c, ln, x, 680 + j*42, 32, MUTED, t, t0 + 0.5, 'SemiBold', align='c')
        a = eout(prog(t, 0.6, 0.4)); c.drawRect(skia.Rect.MakeXYWH(W/2 - 1.5, 380, 3, 420*a), paint(GOLD, 0.5))
        text(c, 'VS', W/2, 620, 44, GOLD, a, 'Black', align='c')
    return Card(dur, d)
