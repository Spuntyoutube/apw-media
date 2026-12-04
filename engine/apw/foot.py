# Footage layer: decodes a cropped source segment through ffmpeg and draws it with push-in + overlays (all title-safe).
import subprocess, numpy as np, skia
from apw import *

class Foot:
    """src: file; ss: start s; dur; crop=(x0, y0, w) as fractions of source width/height (16:9 window);
    zoom=(z0, z1) push-in; credit text; lower=(kicker, title) lower third; tag e.g. 'RENDER' / 'ILLUSTRATIVE';
    speed <1 slows footage; pan=(dx, dy) pixels drift over the shot; status=(label, color) top-left badge"""
    def __init__(self, src, ss, dur, crop=(0, 0, 1), zoom=(1.0, 1.07), credit='', lower=None, tag='', speed=1.0, pan=(0, 0),
                 status=None, grade=True, coming=False, fade_in=0.0, fade_out=0.0, sw=None, sh=None, frame=None, flash=False):
        self.src, self.ss, self.dur, self.crop, self.zoom, self.credit, self.lower, self.tag = src, ss, dur, crop, zoom, credit, lower, tag
        self.speed, self.pan, self.status, self.grade, self.coming, self.fi, self.fo = speed, pan, status, grade, coming, fade_in, fade_out
        if sw is None:
            o = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout.split(',')
            sw, sh = int(o[0]), int(o[1])
        self.sw, self.sh = sw, sh
        self.p = None; self.k = -1; self.img = None; self.frame = frame; self.flash = flash

    def _open(self):
        x0, y0, w = self.crop; cw = int(self.sw*w)//2*2; ch = int(cw*H/W)//2*2
        if ch > self.sh: ch = self.sh//2*2; cw = int(ch*W/H)//2*2
        ch = min(ch, self.sh); cx = int(self.sw*x0); cy = int(self.sh*y0)
        cy = min(cy, self.sh - ch); cx = min(cx, self.sw - cw)
        vf = f'crop={cw}:{ch}:{cx}:{cy},scale={W}:{H}:flags=lanczos'
        if self.speed != 1.0: vf = f'setpts=PTS/{self.speed},' + vf
        vf += f',fps={FPS}'
        if self.grade: vf += ',eq=contrast=1.06:saturation=1.08:brightness=-0.01'
        self.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(self.ss), '-i', self.src, '-an', '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgba', '-'],
                                  stdout=subprocess.PIPE, bufsize=W*H*4*2)

    def _frame(self, k):
        if self.p is None: self._open()
        while self.k < k:
            buf = self.p.stdout.read(W*H*4)
            if len(buf) < W*H*4: break   # hold last frame if source runs out
            self.img = skia.Image.fromarray(np.frombuffer(buf, np.uint8).reshape(H, W, 4), colorType=skia.kRGBA_8888_ColorType)
            self.k += 1
        self.k = max(self.k, k)
        return self.img

    def draw(self, c, t):
        img = self._frame(int(round(t*FPS)))
        u = ease(clamp(t/self.dur)); z = self.zoom[0] + (self.zoom[1] - self.zoom[0])*u
        if self.frame and img is not None:
            # "screen in screen": blurred backdrop + framed, slightly tilted panel + label (news footage look)
            bg = skia.Paint(); bg.setImageFilter(skia.ImageFilters.Blur(30, 30)); bg.setColorFilter(skia.ColorFilters.Matrix([0.45,0,0,0,0, 0,0.45,0,0,0, 0,0,0.5,0,0, 0,0,0,1,0]))
            c.save(); c.translate(W/2, H/2); c.scale(1.15, 1.15); c.translate(-W/2, -H/2); c.drawImage(img, 0, 0, skia.SamplingOptions(), bg); c.restore()
            k = 0.74 + 0.03*u; a = eout(prog(t, 0, 0.35)); pw, ph = W*k, H*k
            c.save(); c.translate(W/2, H/2 + 20 + 30*(1 - a)); c.rotate(-1.2 + 1.0*u)
            r = skia.Rect.MakeXYWH(-pw/2, -ph/2, pw, ph); rr = skia.RRect.MakeRectXY(r, 14, 14)
            c.drawRRect(rr, paint((0, 0, 0), 0.6, blur=30)); c.save(); c.clipRRect(rr, doAntiAlias=True)
            c.drawImageRect(img, r, skia.SamplingOptions(skia.FilterMode.kLinear)); c.restore()
            c.drawRRect(rr, paint(WHITE, 0.9, stroke=4)); c.restore()
            lab = self.frame if isinstance(self.frame, str) else 'NEWS FOOTAGE'
            w_ = tw(lab, 22, 'ExtraBold', 0.2) + 56; x_ = W/2 - pw/2 + 30; y_ = H/2 - ph/2 - 10
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x_, y_, w_, 44), 6, 6), paint(RED, 0.95*a))
            c.drawCircle(x_ + 22, y_ + 22, 7, paint(WHITE, a if (t*2) % 2 < 1.4 else 0.3))
            text(c, lab, x_ + 40, y_ + 31, 22, WHITE, a, 'ExtraBold', 0.2, shadow=False, safe=False)
        else:
            c.save(); c.translate(W/2 + self.pan[0]*u, H/2 + self.pan[1]*u); c.scale(z, z); c.translate(-W/2, -H/2)
            if img is not None: c.drawImage(img, 0, 0, skia.SamplingOptions(skia.FilterMode.kLinear))
            c.restore()
        c.drawImage(_vig(), 0, 0)
        if self.flash and t < 0.2: c.drawRect(skia.Rect.MakeWH(W, H), paint(WHITE, (1 - t/0.2)**2*0.85))
        overlays(c, t, self.dur, credit=self.credit, lower=self.lower, tag=self.tag, status=self.status, coming=self.coming)
        if self.fi and t < self.fi: c.drawRect(skia.Rect.MakeWH(W, H), paint((0, 0, 0), 1 - t/self.fi))
        if self.fo and t > self.dur - self.fo: c.drawRect(skia.Rect.MakeWH(W, H), paint((0, 0, 0), (t - self.dur + self.fo)/self.fo))

    def close(self):
        if self.p: self.p.kill(); self.p = None
    def render(self, out, preview=None):
        render(self.draw, self.dur, out, preview); self.close()

@functools.lru_cache(None)
def _vig():
    s = skia.Surface(W, H); c = s.getCanvas(); c.clear(skia.Color4f(0, 0, 0, 0))
    p = skia.Paint(); p.setShader(skia.GradientShader.MakeRadial((W/2, H/2), W*0.62, [skia.Color4f(0, 0, 0, 0), skia.Color4f(0, 0, 0, 0.42)], [0.55, 1.0]))
    c.drawRect(skia.Rect.MakeWH(W, H), p)
    # bottom gradient so credits / lower thirds always read
    p2 = skia.Paint(); p2.setShader(skia.GradientShader.MakeLinear([(0, H - 300), (0, H)], [skia.Color4f(0, 0, 0, 0), skia.Color4f(0, 0, 0, 0.55)]))
    c.drawRect(skia.Rect.MakeXYWH(0, H - 300, W, 300), p2)
    return s.makeImageSnapshot()

def overlays(c, t, dur, credit='', lower=None, tag='', status=None, coming=False):
    if credit:
        text(c, credit, W - SAFE_X, H - SAFE_Y + 4, 19, (225, 230, 236), 0.85, 'SemiBold', align='r')
    if tag:
        w = tw(tag, 18, 'ExtraBold', 0.2) + 28; x = W - SAFE_X - w; y = SAFE_Y
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, 36), 6, 6), paint((0, 0, 0), 0.55))
        text(c, tag, x + 14, y + 25, 18, (230, 234, 240), 0.95, 'ExtraBold', 0.2, shadow=False)
    if coming:
        a = eout(prog(t, 0.05, 0.3)); x, y = SAFE_X, SAFE_Y
        c.drawRect(skia.Rect.MakeXYWH(x, y, 250*a, 48), paint(RED, 0.95*a))
        if (t*2) % 2 < 1.4: c.drawCircle(x + 26, y + 24, 8, paint(WHITE, a))
        text(c, 'COMING UP', x + 46, y + 34, 26, WHITE, a, 'Black', 0.08, shadow=False)
    if status:
        lab, col = status; a = eout(prog(t, 0.3, 0.35)); x, y = SAFE_X, SAFE_Y + (70 if coming else 0)
        w = tw(lab, 24, 'ExtraBold', 0.12) + 60
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w*a, 46), 8, 8), paint((8, 12, 20), 0.82*a))
        c.drawCircle(x + 24, y + 23, 8, paint(col, a))
        text(c, lab, x + 42, y + 32, 24, col, a, 'ExtraBold', 0.12, shadow=False)
    if lower:
        k, title = lower; u = eout(prog(t, 0.35, 0.45)); a = clamp(u*1.5) * (1 - prog(t, dur - 0.4, 0.3))
        if a > 0:
            y = H - SAFE_Y - 120; size = fit(title, 48, 'ExtraBold', 1100); w = max(tw(title, size, 'ExtraBold'), tw(k, 22, 'ExtraBold', 0.2)) + 70
            c.save(); c.clipRect(skia.Rect.MakeXYWH(SAFE_X, y - 10, w*u + 8, 140))
            c.drawRect(skia.Rect.MakeXYWH(SAFE_X, y, w, 104), paint((8, 12, 20), 0.78*a))
            c.drawRect(skia.Rect.MakeXYWH(SAFE_X, y, 7, 104), paint(GOLD, a))
            text(c, k.upper(), SAFE_X + 32, y + 36, 22, GOLD, a, 'ExtraBold', 0.2, shadow=False)
            text(c, title, SAFE_X + 32, y + 86, size, WHITE, a, 'ExtraBold', shadow=False)
            c.restore()

class Over:
    """wrap any drawable (Map/Card) and add overlays (credit, coming-up badge, etc.)"""
    def __init__(self, inner, **kw): self.inner, self.kw, self.dur = inner, kw, inner.dur
    def draw(self, c, t): self.inner.draw(c, t); overlays(c, t, self.dur, **self.kw)
    def render(self, out, preview=None): render(self.draw, self.dur, out, preview)
