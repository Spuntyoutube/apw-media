import sys, skia, plan, pro
from apw import W, H
def shot(drawer, t, name):
    s = skia.Surface(W, H); c = s.getCanvas(); c.clear(skia.Color4f(0, 0, 0, 1)); drawer(c, t); s.makeImageSnapshot().save('qa/' + name)
for nm, fn, d in [('route', plan.m_route, 7), ('alb', plan.m_albertine, 6), ('land', plan.m_landlocked, 6), ('split', plan.m_split, 7), ('vic', plan.m_victoria, 6), ('reg', plan.m_region, 7), ('nig', plan.m_niger, 6)]:
    m = fn(d, 0); m.prefetch(); shot(m.draw, d*0.85, f'm_{nm}.png'); print(nm, flush=True)
shot(pro.pipe_section(7), 5.5, 'c_pipe.png'); shot(pro.strike_list('THEN IT SLIPPED', ['End of 2025', 'June 2026', 'July 2026'], 6), 4.5, 'c_strike.png')
shot(pro.strike_list('PIPELINE OPENING', ['1 October 2026'], 4, final='MISSED'), 3.5, 'c_strike2.png')
shot(pro.odometer('Oil in place · Albertine Graben', '6.65 BILLION', 'barrels · about 1.65 billion thought recoverable', 5), 4, 'c_odo.png')
