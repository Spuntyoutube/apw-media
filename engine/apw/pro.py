# APW "pro" layer: techniques modelled on top explainer channels.
#  - Letter: document reconstruction with typed lines, highlighter swipes, redaction bars and a stamp
#  - Words: kinetic typography (masked slide-up per word, highlighter on key words, slow 3D push)
#  - Odometer: rolling-digit counter
#  - Lift / Flow: map items -> raised spotlight country with light sweep; particle trade flows sized by value
#  - Parallax: 3D camera move across a still photo with light sweep + lower third v2
#  - Whip / leak / glitch / grain: transitions and finishing passes
import math, functools, numpy as np, skia
from apw import (W, H, SAFE_X, SAFE_Y, GOLD, WHITE, RED, MUTED, NAVY, CYAN, clamp, prog, eout, ein, ease, eback,
                 font, paint, tw, fit, text, wrap, card_bg, render, country_path)
from fx import sfont, stext, SERIF

PAPER = (241, 236, 224); INK = (28, 30, 34); HILITE = (255, 214, 0)

@functools.lru_cache(None)
def grain_frames(n=6, amt=16):
    out = []
    for s in range(n):
        g = (np.random.default_rng(s).random((H//2, W//2))*amt).astype(np.uint8)
        a = np.zeros((H//2, W//2, 4), np.uint8); a[..., :3] = g[..., None]; a[..., 3] = 26
        out.append(skia.Image.fromarray(a, colorType=skia.kRGBA_8888_ColorType))
    return out
def grain(c, t):
    im = grain_frames()[int(t*24) % 6]; c.drawImageRect(im, skia.Rect.MakeWH(W, H), skia.SamplingOptions())

def leak(c, t, t0, dur=1.2, color=(255, 150, 60), x=0.8):
    """light leak: soft warm bloom that sweeps across"""
    u = prog(t, t0, dur)
    if u <= 0 or u >= 1: return
    a = math.sin(math.pi*u)*0.55; cx = W*(x - 0.5 + u*0.6); p = skia.Paint(); p.setBlendMode(skia.BlendMode.kScreen)
    p.setShader(skia.GradientShader.MakeRadial((cx, H*0.35), W*0.55, [skia.Color4f(color[0]/255, color[1]/255, color[2]/255, a), skia.Color4f(0, 0, 0, 0)], [0, 1]))
    c.drawRect(skia.Rect.MakeWH(W, H), p)

class Offscreen:
    def __init__(self): self.s = skia.Surface(W, H)
    def grab(self, fn, t):
        c = self.s.getCanvas(); c.clear(skia.Color4f(0, 0, 0, 1)); fn(c, t); return self.s.makeImageSnapshot()

def whip(scene_draw, dur, tin=0.28, tout=0.28, dirn=1):
    """wrap a scene: whip-pan in/out with horizontal motion blur (pair with a whoosh at the cut)"""
    off = Offscreen()
    def d(c, t):
        img = off.grab(scene_draw, t)
        u_in = 1 - eout(prog(t, 0, tin)) if tin else 0; u_out = ein(prog(t, dur - tout, tout)) if tout else 0
        k = max(u_in, u_out)
        if k <= 0.001: c.drawImage(img, 0, 0); return
        dx = (W*0.35*u_in)*dirn - (W*0.35*u_out)*dirn
        p = skia.Paint(); p.setImageFilter(skia.ImageFilters.Blur(90*k, 2*k)); p.setAlphaf(1 - 0.35*k)
        c.drawImage(img, dx, 0, skia.SamplingOptions(), p)
    return d

def glitch(c, img, t, t0, dur=0.35, seed=0):
    """RGB split + slice offsets (use for 'leak'/'breaking' beats)"""
    u = prog(t, t0, dur)
    if u <= 0 or u >= 1: return False
    k = math.sin(math.pi*u); rng = np.random.default_rng(int(t*30) + seed)
    for col, dx in ((skia.ColorSetARGB(255, 255, 0, 0), -14*k), (skia.ColorSetARGB(255, 0, 255, 255), 14*k)):
        p = skia.Paint(); p.setBlendMode(skia.BlendMode.kScreen); p.setAlphaf(0.5)
        p.setColorFilter(skia.ColorFilters.Blend(col, skia.BlendMode.kMultiply)); c.drawImage(img, dx, 0, skia.SamplingOptions(), p)
    for _ in range(6):
        y = int(rng.uniform(0, H)); h = int(rng.uniform(8, 60)); dx = rng.uniform(-60, 60)*k
        c.save(); c.clipRect(skia.Rect.MakeXYWH(0, y, W, h)); c.drawImage(img, dx, 0); c.restore()
    return True

# ---------------- lower third v2 ----------------
def lower3(c, t, kick, line, t0=0.3, t1=None, color=GOLD):
    a_in = eout(prog(t, t0, 0.5)); a = a_in*(1 - (prog(t, t1, 0.35) if t1 else 0))
    if a <= 0: return
    ks, ls = 22, 42; lsz = fit(line, ls, 'Black', 1000); w = max(tw(kick.upper(), ks, 'ExtraBold', 0.2), tw(line, lsz, 'Black')) + 60
    x, y = SAFE_X, H - SAFE_Y - 150
    c.save(); c.clipRect(skia.Rect.MakeXYWH(x, y - 10, (w + 20)*a_in, 140))
    c.drawRect(skia.Rect.MakeXYWH(x, y + 46, w, 66), paint(NAVY, 0.86*a)); c.drawRect(skia.Rect.MakeXYWH(x, y + 46, 6, 66), paint(color, a))
    c.drawRect(skia.Rect.MakeXYWH(x, y + 4, tw(kick.upper(), ks, 'ExtraBold', 0.2) + 36, 38), paint(color, a))
    text(c, kick.upper(), x + 18, y + 31, ks, NAVY, a, 'ExtraBold', 0.2, safe=False, shadow=False)
    text(c, line, x + 26, y + 93, lsz, WHITE, eout(prog(t, t0 + 0.15, 0.4))*a, 'Black', safe=False, shadow=False)
    c.restore()

# ---------------- kinetic words ----------------
def words(lines, dur=4.0, hl=(), size=118, t0=0.15, step=0.11, sub='', color=WHITE, accent=GOLD):
    """lines: list of strings; each word slides up from a mask; words in hl get a highlighter swipe"""
    def d(c, t):
        c.drawImage(card_bg(), 0, 0)
        z = 1 + 0.035*t/dur; c.save(); c.translate(W/2, H/2); c.scale(z, z); c.translate(-W/2, -H/2)
        n = 0; LH = size*1.12; y0 = H/2 - LH*(len(lines) - 1)/2 + size*0.33 - (30 if sub else 0)
        for li, ln in enumerate(lines):
            sz = fit(ln, size, 'Black', W - 2*SAFE_X - 40); ws = ln.split(); sp = tw(' ', sz, 'Black')
            total = tw(ln, sz, 'Black'); x = W/2 - total/2; y = y0 + li*LH
            for wd in ws:
                ww = tw(wd, sz, 'Black'); u = eout(prog(t, t0 + n*step, 0.42)); key = wd.strip('.,').lower() in hl
                if key:
                    hu = eout(prog(t, t0 + n*step + 0.35, 0.35))
                    c.drawRect(skia.Rect.MakeXYWH(x - 10, y - sz*0.78, (ww + 20)*hu, sz*0.95), paint(accent, 0.95))
                c.save(); c.clipRect(skia.Rect.MakeXYWH(x - 20, y - sz*1.05, ww + 40, sz*1.35))
                text(c, wd, x, y + sz*0.9*(1 - u), sz, NAVY if key else color, u**1.5, 'Black', safe=False, shadow=not key)
                c.restore(); x += ww + sp; n += 1
        if sub:
            a = eout(prog(t, t0 + n*step + 0.3, 0.5)); text(c, sub, W/2, y0 + len(lines)*LH + 20, 36, MUTED, a, 'SemiBold', align='c')
        c.restore(); grain(c, t)
        if t < 0.2: c.drawRect(skia.Rect.MakeWH(W, H), paint((0, 0, 0), 1 - t/0.2))
    return d

# ---------------- odometer ----------------
def odometer(kick, value, sub, dur=5.0, color=GOLD, size=230, t0=0.35, roll=1.6):
    """value like '$31 BILLION': digits roll like a mechanical counter, then the unit slams in"""
    import re
    m = re.match(r'^(\D*)([\d.,]+)(.*)$', value); pre, num, post = m.groups()
    def d(c, t):
        c.drawImage(card_bg(), 0, 0)
        a = eout(prog(t, 0.1, 0.4)); text(c, kick.upper(), W/2, 330, 28, GOLD, a, 'ExtraBold', 0.25, align='c', shadow=False)
        f = font(size, 'Black'); dw = tw('0', size, 'Black'); parts = [pre] + list(num)
        post_s = post.strip(); suf = ''
        if post_s.startswith('%'): suf, post_s = '%', post_s[1:].strip()
        total = tw(pre, size, 'Black') + sum(dw if ch.isdigit() else tw(ch, size, 'Black') for ch in num) + (tw(suf, size, 'Black') if suf else 0)
        pu = prog(t, t0 + roll, 0.35); psz = fit(post_s, int(size*0.42), 'Black', 900) if post_s else 10
        x = W/2 - total/2; y = 620
        text(c, pre, x, y, size, color, clamp(prog(t, t0, 0.2)), 'Black', safe=False); x += tw(pre, size, 'Black')
        for i, ch in enumerate(num):
            if not ch.isdigit(): text(c, ch, x, y, size, color, 1, 'Black', safe=False); x += tw(ch, size, 'Black'); continue
            target = int(ch); u = eout(prog(t, t0 + 0.12*i, roll)); spins = 3 + i; pos = (spins*10 + target)*u
            c.save(); c.clipRect(skia.Rect.MakeXYWH(x - 6, y - size*0.86, dw + 12, size*1.02))
            for k in (math.floor(pos), math.floor(pos) + 1):
                off = (k - pos)*size*0.95; dig = str(k % 10); bl = min(1, abs(pos - k))
                text(c, dig, x, y + off, size, color, 1 - 0.4*bl*(1 - u), 'Black', safe=False, shadow=False)
            c.restore(); x += dw
        if suf: text(c, suf, x, y, size, color, clamp(pu*2), 'Black', safe=False)
        if post_s:
            sc = 1 + 0.6*(1 - eout(pu)); c.save(); c.translate(W/2, y + 120); c.scale(sc, sc)
            text(c, post_s, 0, 0, psz, WHITE, clamp(pu*2), 'Black', align='c', safe=False); c.restore()
        text(c, sub, W/2, y + (210 if post_s else 110), 36, MUTED, eout(prog(t, t0 + roll + 0.4, 0.5)), 'SemiBold', align='c')
        grain(c, t)
        if t < 0.2: c.drawRect(skia.Rect.MakeWH(W, H), paint((0, 0, 0), 1 - t/0.2))
    return d

# ---------------- document reconstruction ----------------
def letter(head, lines, dur=8.0, hl_lines=(), redact=(), stamp='LEAKED', stamp_t=None, note='Illustration of reported terms · not the original document', glitch_t=None):
    """typed lines appear one by one on a paper sheet; selected lines get highlighter swipes; stamp slams in"""
    off = Offscreen(); stamp_t = stamp_t if stamp_t is not None else dur - 2.2
    def scene(c, t):
        c.drawImage(card_bg(), 0, 0)
        pw, ph = 1240, 700; cx, cy = W/2 + 40*math.sin(t*0.25), H/2 + 30
        ang = -3 + 2*t/dur; z = 0.92 + 0.08*t/dur
        c.save(); c.translate(cx, cy); c.rotate(ang); c.scale(z, z)
        c.drawRect(skia.Rect.MakeXYWH(-pw/2 + 18, -ph/2 + 26, pw, ph), paint((0, 0, 0), 0.55, blur=22))
        c.drawRect(skia.Rect.MakeXYWH(-pw/2, -ph/2, pw, ph), paint(PAPER))
        for k in range(0, ph, 4): c.drawRect(skia.Rect.MakeXYWH(-pw/2, -ph/2 + k, pw, 1), paint((0, 0, 0), 0.012))
        x0, y = -pw/2 + 80, -ph/2 + 110
        stext(c, head, x0, y, 40, INK, 1, path=SERIF); c.drawRect(skia.Rect.MakeXYWH(x0, y + 22, pw - 160, 2), paint(INK, 0.6)); y += 90
        per = (stamp_t - 0.8)/max(1, len(lines))
        for i, ln in enumerate(lines):
            ts = 0.6 + i*per; n = int(len(ln)*clamp(prog(t, ts, per*0.75)))
            if n <= 0: break
            if i in hl_lines:
                hu = eout(prog(t, ts + per*0.75, 0.35)); lw = tw(ln, 33, 'Medium')
                c.drawRect(skia.Rect.MakeXYWH(x0 - 8, y - 30, (min(lw, pw - 150) + 16)*hu, 42), paint(HILITE, 0.75))
            if i in redact and prog(t, ts + per*0.8, 0.25) > 0:
                ru = eout(prog(t, ts + per*0.8, 0.25)); lw = min(tw(ln, 33, 'Medium'), pw - 160)
                text(c, ln[:n], x0, y, 33, INK, 1, 'Medium', safe=False, shadow=False, maxw=pw - 160)
                c.drawRect(skia.Rect.MakeXYWH(x0 - 4, y - 30, lw*ru, 40), paint((10, 10, 12)))
            else: text(c, ln[:n], x0, y, 33, INK, 1, 'Medium', safe=False, shadow=False, maxw=pw - 160)
            if n < len(ln) and int(t*6) % 2 == 0: c.drawRect(skia.Rect.MakeXYWH(x0 + tw(ln[:n], 33, 'Medium') + 3, y - 26, 3, 32), paint(INK))
            y += 62
        if stamp and t >= stamp_t:
            u = prog(t, stamp_t, 0.22); sc = (1.9 - 0.9*eout(u))*0.8; a = clamp(u*3)*0.9
            c.save(); c.translate(pw/2 - 250, ph/2 - 70); c.rotate(-10); c.scale(sc, sc)
            sw = tw(stamp, 92, 'Black', 0.08) + 60
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-sw/2, -70, sw, 120), 10, 10), paint(RED, a, stroke=9))
            text(c, stamp, 0, 22, 92, RED, a, 'Black', 0.08, align='c', safe=False, shadow=False); c.restore()
        c.restore()
        text(c, note, W/2, H - SAFE_Y - 40, 18, MUTED, 0.9, 'SemiBold', align='c', shadow=False)
        sh = 6*max(0, 1 - (t - stamp_t)/0.25) if t >= stamp_t else 0
        if t < 0.25: c.drawRect(skia.Rect.MakeWH(W, H), paint((0, 0, 0), 1 - t/0.25))
        return sh
    def d(c, t):
        img = off.grab(scene, t); sh = 6*max(0, 1 - (t - stamp_t)/0.25) if t >= stamp_t else 0
        dx = sh*math.sin(t*90); c.drawImage(img, dx, 0)
        if glitch_t is not None: glitch(c, img, t, glitch_t)
        grain(c, t)
    return d

# ---------------- photo parallax ----------------
def parallax(img_path, dur, kick='', line='', credit='', push=(1.08, 1.0), pan=(-30, 30), tilt=4.0, leak_t=None):
    im = skia.Image.open(img_path); iw, ih = im.width(), im.height(); s0 = max(W/iw, H/ih)*1.18
    def d(c, t):
        u = ease(t/dur); z = push[0] + (push[1] - push[0])*u; dx = pan[0] + (pan[1] - pan[0])*u
        w, h = iw*s0*z, ih*s0*z; x, y = W/2 - w/2 + dx, H/2 - h/2
        k = math.radians(tilt*(0.5 - u)); sk = math.tan(k)*0.25
        src = [skia.Point(0, 0), skia.Point(iw, 0), skia.Point(iw, ih), skia.Point(0, ih)]
        dst = [skia.Point(x + w*sk, y - h*sk*0.5), skia.Point(x + w - w*sk, y + h*sk*0.5), skia.Point(x + w + w*sk*0.3, y + h), skia.Point(x - w*sk*0.3, y + h)]
        M = skia.Matrix(); M.setPolyToPoly(src, dst); c.save(); c.concat(M); c.drawImage(im, 0, 0, skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)); c.restore()
        p = skia.Paint(); p.setShader(skia.GradientShader.MakeLinear([(0, H*0.45), (0, H)], [skia.Color4f(0, 0, 0, 0), skia.Color4f(0, 0, 0, 0.7)]))
        c.drawRect(skia.Rect.MakeWH(W, H), p)
        sw = prog(t, 0.4, 1.4)
        if 0 < sw < 1:
            p = skia.Paint(); p.setBlendMode(skia.BlendMode.kScreen); cx = -W*0.3 + W*1.6*sw
            p.setShader(skia.GradientShader.MakeLinear([(cx - 220, 0), (cx + 220, H*0.3)], [skia.Color4f(1, 1, 1, 0), skia.Color4f(1, 0.95, 0.85, 0.16), skia.Color4f(1, 1, 1, 0)], [0, 0.5, 1]))
            c.drawRect(skia.Rect.MakeWH(W, H), p)
        if leak_t is not None: leak(c, t, leak_t)
        if kick or line: lower3(c, t, kick, line, 0.4, dur - 0.4)
        if credit: text(c, credit, W - SAFE_X, H - SAFE_Y + 22, 15, (220, 224, 230), 0.75, 'Medium', align='r', shadow=False)
        grain(c, t)
        if t < 0.2: c.drawRect(skia.Rect.MakeWH(W, H), paint((0, 0, 0), 1 - t/0.2))
    return d

# ---------------- map items ----------------
class Lift:
    """spotlight country: raised slab with soft shadow, bright rim and a light sweep"""
    z = 3
    def __init__(self, name, t0=0.4, color=GOLD, h=14): self.name, self.t0, self.c, self.h = name, t0, color, h
    def draw(self, m, c, t):
        u = eout(prog(t, self.t0, 0.9))
        if u <= 0: return
        mm, s = m._m(m._cam); cp = skia.Path(); country_path(self.name).transform(mm, cp); cp.transform(m._M)
        hh = self.h*u
        top = skia.Path(); cp.offset(0, 0, top)
        c.save(); c.clipPath(top, skia.ClipOp.kDifference, True)
        sp = skia.Path(); cp.offset(18*u, 26*u, sp); c.drawPath(sp, paint((0, 0, 0), 0.55*u, blur=18))
        for k in range(int(hh), 0, -2):
            q = skia.Path(); cp.offset(0, k, q); c.drawPath(q, paint((120, 86, 10), 0.9*u))
        c.restore()
        c.drawPath(top, paint(self.c, 0.22*u)); c.drawPath(top, paint(self.c, 0.6*u, stroke=10, blur=8)); c.drawPath(top, paint((255, 236, 170), u, stroke=3))
        sw = prog(t, self.t0 + 0.6, 1.3)
        if 0 < sw < 1:
            b = top.getBounds(); cx = b.left() + (b.width() + 400)*sw - 200
            p = skia.Paint(AntiAlias=True); p.setBlendMode(skia.BlendMode.kScreen)
            p.setShader(skia.GradientShader.MakeLinear([(cx - 120, b.top()), (cx + 120, b.bottom())], [skia.Color4f(1, 1, 1, 0), skia.Color4f(1, 1, 1, 0.35), skia.Color4f(1, 1, 1, 0)], [0, 0.5, 1]))
            c.save(); c.clipPath(top, doAntiAlias=True); c.drawRect(b, p); c.restore()

class Flow:
    """particle stream along an arc from a to b; width and particle density scale with value (0..1)"""
    z = 5
    def __init__(self, a, b, t0, value, color=GOLD, label='', lift=0.28, dur=1.0, seed=1):
        self.a, self.b, self.t0, self.v, self.c, self.label, self.lift, self.dur = a, b, t0, value, color, label, lift, dur
        self.ph = np.random.default_rng(seed).random(int(10 + 70*value)); self.jit = np.random.default_rng(seed + 9).normal(0, 1, len(self.ph))
    def draw(self, m, c, t):
        if t < self.t0: return
        p0 = m.P(self.a[1], self.a[0]); p1 = m.P(self.b[1], self.b[0]); mx, my = (p0[0] + p1[0])/2, (p0[1] + p1[1])/2
        d = math.hypot(p1[0] - p0[0], p1[1] - p0[1]); nx, ny = (p1[1] - p0[1])/(d or 1), -(p1[0] - p0[0])/(d or 1)
        cx, cy = mx + nx*d*self.lift, my + ny*d*self.lift
        def Q(s): return ((1 - s)**2*p0[0] + 2*(1 - s)*s*cx + s*s*p1[0], (1 - s)**2*p0[1] + 2*(1 - s)*s*cy + s*s*p1[1])
        u = ease(prog(t, self.t0, self.dur)); wdt = 4 + 26*self.v
        path = skia.Path(); path.moveTo(*Q(0))
        for s in np.linspace(0, u, 40)[1:]: path.lineTo(*Q(s))
        c.drawPath(path, paint(self.c, 0.18, stroke=wdt*2.2, blur=10)); c.drawPath(path, paint(self.c, 0.35, stroke=wdt))
        speed = 0.35
        for ph, j in zip(self.ph, self.jit):
            s = (ph + (t - self.t0)*speed) % 1
            if s > u: continue
            x, y = Q(s); off = j*wdt*0.35; x += nx*off; y += ny*off
            c.drawCircle(x, y, 2.2 + 1.5*self.v, paint((255, 250, 235), 0.9*math.sin(math.pi*s)))
        if self.label and u > 0.6:
            a = eout(prog(t, self.t0 + self.dur*0.6, 0.4)); lx, ly = Q(0.5)
            pw = tw(self.label, 30, 'Black') + 36
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(lx - pw/2, ly - 54, pw, 48), 6, 6), paint(NAVY, 0.88*a))
            text(c, self.label, lx, ly - 19, 30, self.c, a, 'Black', align='c', shadow=False)

# ---------------- v5.1 additions ----------------
class PipeFlow:
    """oil moving along a polyline route (after a Route has drawn it): warm particles + a slow heat shimmer"""
    z = 6
    def __init__(self, way, t0, color=(255, 170, 60), n=60, speed=0.06, seed=4):
        self.way, self.t0, self.c, self.speed = way, t0, color, speed; self.ph = np.random.default_rng(seed).random(n)
    def draw(self, m, c, t):
        if t < self.t0: return
        pts = [m.P(lon, lat) for lat, lon in self.way]; seg = [math.hypot(pts[i+1][0]-pts[i][0], pts[i+1][1]-pts[i][1]) for i in range(len(pts)-1)]
        L = sum(seg) or 1; a = eout(prog(t, self.t0, 0.6))
        path = skia.Path(); path.moveTo(*pts[0])
        for p in pts[1:]: path.lineTo(*p)
        g = 0.5 + 0.5*math.sin(t*2.2)
        c.drawPath(path, paint(self.c, (0.10 + 0.08*g)*a, stroke=26, blur=14))
        for ph in self.ph:
            s = ((ph + (t - self.t0)*self.speed) % 1)*L; i = 0
            while i < len(seg) - 1 and s > seg[i]: s -= seg[i]; i += 1
            f = s/(seg[i] or 1); x = pts[i][0] + (pts[i+1][0]-pts[i][0])*f; y = pts[i][1] + (pts[i+1][1]-pts[i][1])*f
            c.drawCircle(x, y, 3.2, paint((255, 236, 200), 0.9*a))

def pipe_section(dur=7.0, t0=0.3):
    """cross-section of a heated, insulated, buried pipe; layers reveal one by one with callouts"""
    def d(c, t):
        c.drawImage(card_bg(), 0, 0)
        text(c, 'INSIDE THE PIPE', SAFE_X + 40, 300, 28, GOLD, eout(prog(t, 0.05, 0.4)), 'ExtraBold', 0.25)
        text(c, 'Buried · insulated · electrically heated', SAFE_X + 40, 370, 52, WHITE, eout(prog(t, 0.15, 0.5)), 'Black')
        cx, cy = 1330, 610
        layers = [(250, (120, 92, 60), 'Soil cover'), (190, (238, 238, 232), 'Thermal insulation'), (150, (200, 80, 40), 'Electric heat tracing'),
                  (138, (150, 158, 168), '24-inch steel pipe'), (118, (30, 24, 18), 'Waxy crude · kept at ≈50°C')]
        for i, (r, col, lab) in enumerate(layers):
            u = eout(prog(t, t0 + 0.55*i, 0.5))
            if u <= 0: continue
            c.drawCircle(cx, cy, r*(0.85 + 0.15*u), paint(col, u))
            if i == 2:
                for k in range(12):
                    ang = k*math.pi/6 + t*0.4; c.drawCircle(cx + math.cos(ang)*150, cy + math.sin(ang)*150, 9, paint((255, 120, 40), u))
            if i == 4:
                gl = 0.5 + 0.5*math.sin(t*3); c.drawCircle(cx, cy, 112, paint((255, 140, 40), 0.25*gl*u, blur=20))
            ly = 470 + i*78; lx = SAFE_X + 60
            c.drawRect(skia.Rect.MakeXYWH(lx, ly - 22, 14, 14), paint(col if i != 4 else (255, 160, 60), u))
            text(c, lab, lx + 30, ly, 34, WHITE, u, 'Bold', shadow=False)
        grain(c, t)
        if t < 0.2: c.drawRect(skia.Rect.MakeWH(W, H), paint((0, 0, 0), 1 - t/0.2))
    return d

def strike_list(kick, items, dur=6.0, final=None, step=0.75, t0=0.4):
    """deadlines appear and get struck through one after another; optional final line stays (red)"""
    def d(c, t):
        c.drawImage(card_bg(), 0, 0)
        text(c, kick.upper(), W/2, 300, 28, GOLD, eout(prog(t, 0.05, 0.4)), 'ExtraBold', 0.25, align='c')
        n = len(items); rows = n + (1 if final else 0); y0 = H/2 - (rows - 1)*45 + 20
        for i, s in enumerate(items):
            u = eout(prog(t, t0 + i*step, 0.35)); y = y0 + i*90
            if u <= 0: continue
            text(c, s, W/2, y + 20*(1 - u), 64, WHITE, u*(0.55 if prog(t, t0 + i*step + 0.45, 0.25) >= 1 else 1), 'Black', align='c')
            sk = eout(prog(t, t0 + i*step + 0.4, 0.3)); w = tw(s, 64, 'Black') + 40
            if sk > 0: c.drawRect(skia.Rect.MakeXYWH(W/2 - w/2, y - 26, w*sk, 8), paint(RED, 0.95))
        if final:
            u = eout(prog(t, t0 + n*step + 0.2, 0.4)); y = y0 + n*90
            if u > 0:
                sc = 1 + 0.4*(1 - u); c.save(); c.translate(W/2, y); c.scale(sc, sc)
                text(c, final, 0, 0, 72, RED, u, 'Black', align='c', safe=False); c.restore()
        grain(c, t)
        if t < 0.2: c.drawRect(skia.Rect.MakeWH(W, H), paint((0, 0, 0), 1 - t/0.2))
    return d
