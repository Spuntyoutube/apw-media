import json, sys, skia, traceback
import plan
from apw import W, H
tl = json.load(open('timeline.json')); ids = [int(x) for x in sys.argv[1:]] or range(len(tl['shots']))
surf = skia.Surface(W, H)
for k in ids:
    s = tl['shots'][k]; fac = plan.PLAN[s['unit']][s['j']][1]
    try:
        d, _ = fac(s['dur'], s['offs']); t = min(s['dur'] - 0.4, max(0.5, s['dur']*0.8))
        if fac.kind == 'foot':
            for tt in [x/30 for x in range(0, int(t*30) + 1, 1)]: pass
        c = surf.getCanvas(); c.clear(skia.Color4f(0, 0, 0, 1)); d.draw(c, t)
        if hasattr(d, 'close'): d.close()
        surf.makeImageSnapshot().resize(640, 360).save(f'qa/{k:03d}.png'); print(k, 'ok', flush=True)
    except Exception as e:
        print(k, 'ERR', s['unit'], s['p'], repr(e)); traceback.print_exc()
