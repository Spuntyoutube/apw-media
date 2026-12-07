# Timeline + parallel shot render for the Sudan video.  usage: python3 build.py layout|render [ids]|preview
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

CAP = [('M twenty-three', 'M23'), ('C M O C', 'CMOC'), ('fourth of December 2025', '4 December 2025'), ('three quarters', 'three-quarters'),
       ('fifteen percent', '15%'), ('forty percent', '40%'), ('nine billion dollars', '$9 billion'), ('nine billion dollar', '$9 billion'),
       ('two hundred and forty-eight thousand tonnes', '248,000 tonnes'), ('thirty-five thousand tonnes', '35,000 tonnes'),
       ('fifty million dollar', '$50 million'), ('Twelve thousand tonnes', '12,000 tonnes'), ('one hundred thousand', '100,000'),
       ('five hundred and fifty-three million dollars', '$553 million'), ('one point three billion dollars', '$1.3 billion'),
       ('twelfth of October', '12 October'), ('eighteen years', '18 years'), ('thirtieth of November', '30 November'),
       ('more than one hundred thousand people', 'more than 100,000 people'), ('twenty-third of November', '23 November'),
       ('more than eighty percent', 'more than 80%'), ('twenty percent', '20%'), ('Twelve thousand', '12,000')]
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
    open('congo.srt', 'w').write('\n'.join(out))
    names = {'S00': 'Coming up', 'CH1': 'What was signed', 'CH2': 'The list and the money', 'CH3': 'The long road west', 'CH4': 'Peace in the east?', 'CH5': 'The verdict'}
    ch = []
    for u, a, b in tl['units']:
        if names.get(u): ch.append(f'{int(a//60)}:{int(a%60):02d} {names[u]}')
    ch[0] = '0:00 Coming up'; open('chapters.txt', 'w').write('\n'.join(ch)); print('\n'.join(ch))

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'layout': layout()
    elif cmd == 'render': render([int(x) for x in sys.argv[2:]] or None)
    elif cmd == 'srt': srt()
