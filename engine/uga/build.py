# Timeline + parallel shot render for the South Africa video.  usage: python3 build.py layout|render [ids]|preview
import sys, os, json, math, time, re
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
from chunks import CH
FPS = 30
GAP, GAP0, LEAD, TAIL = 0.28, 0.42, 0.3, 0.4

def layout():
    import plan
    dur = json.load(open('vo_dur.json'))
    t = 0.3; vo = []; shots = []; units = []
    for u in plan.SEQ:
        u0 = t
        if u in plan.SILENT:
            t += plan.SILENT[u]; starts = [u0]; ends = [t]
        else:
            t += LEAD; starts = []; ends = []
            g = GAP0 if u == 'S00' else GAP
            for i, d in enumerate(dur[u]):
                starts.append(t); vo.append((u, i, round(t, 3), d)); t += d; ends.append(t); t += g
            t += TAIL - g
        units.append((u, u0, t))
        sh = plan.PLAN[u]
        for j, (p, fac) in enumerate(sh):
            def pos(p):
                if p == 0: return u0
                i = int(p); fr = p - i; return starts[i] - 0.12 + fr*(ends[i] - starts[i])   # cut just before the sentence
            a = pos(p); b = pos(sh[j + 1][0]) if j + 1 < len(sh) else t
            i0 = int(p); i1 = int(math.ceil(sh[j + 1][0])) if j + 1 < len(sh) else len(starts)
            shots.append(dict(unit=u, j=j, p=p, a=a, b=b, sents=list(range(i0, max(i1, i0 + 1)))))
    # frame quantize
    for s in shots: s['fa'] = round(s['a']*FPS); s['fb'] = round(s['b']*FPS)
    for k in range(1, len(shots)): shots[k]['fa'] = shots[k - 1]['fb']
    shots[0]['fa'] = 0
    for k, s in enumerate(shots):
        s['id'] = k; s['dur'] = (s['fb'] - s['fa'])/FPS; s['start'] = s['fa']/FPS
        st = [x[2] for x in vo if x[0] == s['unit'] and x[1] in s['sents']]
        s['offs'] = [max(0.0, round(v - s['start'], 3)) for v in st] or [0.0]
    total = shots[-1]['fb']/FPS
    json.dump(dict(vo=vo, shots=shots, units=units, total=total), open('timeline.json', 'w'), indent=1)
    print(f'{len(shots)} shots, {total/60:.2f} min'); return shots

def render_one(k):
    import plan
    tl = json.load(open('timeline.json')); s = tl['shots'][k]
    out = f'clips/{k:03d}.mp4'
    if os.path.exists(out): return k, 0
    fac = plan.PLAN[s['unit']][s['j']][1]; t0 = time.time()
    d, sfx = fac(s['dur'], s['offs'])
    tmp = out.replace('.mp4', '.tmp.mp4'); d.render(tmp)
    if hasattr(d, 'close'): d.close()
    os.rename(tmp, out)
    json.dump(dict(sfx=[(s['start'] + a, n) for a, n in sfx], kind=fac.kind), open(f'clips/{k:03d}.json', 'w'))
    return k, time.time() - t0

def render(ids=None):
    from multiprocessing import Pool
    tl = json.load(open('timeline.json')); os.makedirs('clips', exist_ok=True)
    ids = ids or list(range(len(tl['shots'])))
    # maps first (slowest) so both workers stay busy
    import plan
    kinds = {k: plan.PLAN[tl['shots'][k]['unit']][tl['shots'][k]['j']][1].kind for k in ids}
    ids.sort(key=lambda k: (kinds[k] != 'map', k))
    with Pool(2) as pool:
        for k, dt in pool.imap_unordered(render_one, ids):
            print(f'shot {k:03d} {kinds[k]:4s} {dt:6.1f}s', flush=True)

CAP = [('now about five point six billion', 'now about $5.6 billion'), ('nearly forty kilometres', 'nearly 40 km'), ('five point six billion dollar', '$5.6 billion'), ('five point six billion dollars', '$5.6 billion'), ('five point six billion', '5.6 billion'),
       ('three point six billion dollars', '$3.6 billion'), ('six point six five billion', '6.65 billion'), ('one point six five billion', '1.65 billion'),
       ('fourteen hundred and forty three kilometres', '1,443 km'), ('fourteen hundred kilometres', '1,400 km'), ('two hundred and ninety six kilometres', '296 km'),
       ('eleven hundred and forty seven', '1,147'), ('two hundred and thirty thousand', '230,000'), ('two hundred and sixteen thousand', '216,000'),
       ('two hundred and forty six thousand', '246,000'), ('twenty five thousand', '25,000'), ('sixty thousand', '60,000'), ('three hundred and eighty million dollars', '$380 million'),
       ('three hundred million dollars', '$300 million'), ('three hundred and seventy nine million tonnes', '379 million tonnes'), ('one hundred thousand', '100,000'),
       ('two hundred and thirty rivers', '230 rivers'), ('four hundred kilometres', '400 km'), ('forty two billion dollar', '$42 billion'),
       ('one and a half and two and a half billion dollars', '$1.5 and $2.5 billion'), ('two billion dollars', '$2 billion'),
       ('forty degrees Celsius', '40°C'), ('fifty degrees', '50°C'), ('sixty two percent', '62%'), ('fifteen percent', '15%'), ('fifty five percent', '55%'),
       ('ninety four percent', '94%'), ('ninety six percent', '96%'), ('ninety percent', '90%'), ('seventy eight percent', '78%'), ('thirty percent', '30%'),
       ('twelve percent', '12%'), ('a thousand kilometres', '1,000 km'), ('twenty five years', '25 years'), ('more than twenty', 'more than 20'),
       ('second of December', '2nd of December'), ('first of October', '1st of October'), ('twenty fifth of November', '25th of November'),
       ('eighteenth of November', '18th of November'), ('more than twenty years', 'more than 20 years'), ('six pumping stations', 'six pumping stations'),
       ('S and P', 'S&P')]
def cap_text(s):
    for a, b in CAP: s = s.replace(a, b)
    return s
def srt():
    tl = json.load(open('timeline.json')); out = []; n = 1
    def ts(x): h = int(x//3600); m = int(x%3600//60); s = x%60; return f'{h:02d}:{m:02d}:{int(s):02d},{int(round((s%1)*1000)):03d}'
    for u, i, t, d in tl['vo']:
        s = cap_text(CH[u][i]); words = s.split(); chunks = []; cur = []
        for w in words:
            if len(' '.join(cur + [w])) > 84 and cur: chunks.append(cur); cur = [w]
            else: cur.append(w)
        if cur: chunks.append(cur)
        nw = sum(len(c) for c in chunks); tt = t
        for c in chunks:
            dd = d*len(c)/nw; line = ' '.join(c)
            if len(line) > 42:
                mid = len(c)//2; best = min(range(1, len(c)), key=lambda k: abs(len(' '.join(c[:k])) - len(' '.join(c[k:])))); line = ' '.join(c[:best]) + '\n' + ' '.join(c[best:])
            out.append(f'{n}\n{ts(tt)} --> {ts(tt + dd - 0.02)}\n{line}\n'); n += 1; tt += dd
    open('uganda.srt', 'w').write('\n'.join(out))
    names = {'S00': 'Coming up', 'CH1': 'The oil', 'CH2': 'The pipeline', 'CH3': 'The promises', 'CH4': 'Where it stands', 'CH5': 'The money', 'CH6': 'The cost', 'CH7': 'The bigger picture', 'CH8': 'The verdict'}
    ch = []
    for u, a, b in tl['units']:
        if names.get(u): ch.append(f'{int(a//60)}:{int(a%60):02d} {names[u]}')
    ch[0] = '0:00 Coming up'; open('chapters.txt', 'w').write('\n'.join(ch)); print('\n'.join(ch))

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'layout': layout()
    elif cmd == 'render': render([int(x) for x in sys.argv[2:]] or None)
    elif cmd == 'srt': srt()
