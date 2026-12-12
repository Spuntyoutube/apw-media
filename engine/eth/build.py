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

CAP = [('forty four tonnes', '44 tonnes'), ('five point six five billion dollars', '$5.65 billion'), ('thirty three million dollar', '$33 million'),
       ('more than half a million', 'more than half a million'), ('fifty seven birr', '57 birr'), ('twenty six percent', '26%'),
       ('four point two tonnes', '4.2 tonnes'), ('thirty five to sixty percent', '35 to 60%'), ('twenty ninth of July', '29th of July'),
       ('one hundred and sixty', '160'), ('three point four billion dollars', '$3.4 billion'), ('twenty six tonnes', '26 tonnes'),
       ('ten tonnes', '10 tonnes'), ('one hundred thousand', '100,000'), ('two tonnes', '2 tonnes'),
       ('one hundred and thirty two million dollars', '$132 million'), ('one hundred million', '100 million'),
       ('nineteen tonnes', '19 tonnes'), ('eighty times', '80 times'), ('thirty nine tonnes', '39 tonnes'), ('five tonnes', '5 tonnes'),
       ('less than three', 'less than 3'), ('eighteen thousand kilograms', '18,000 kilograms'), ('thirty times', '30 times'),
       ('eleven billion dollars', '$11 billion'), ('eight point three billion', '$8.3 billion'), ('five and a half billion', '$5.5 billion'),
       ('sixty two percent', '62%'), ('three point one billion', '$3.1 billion'), ('seventy eight percent', '78%'),
       ('six point eight billion dollars', '$6.8 billion'), ('nine percent', '9%'), ('eight point four billion dollars', '$8.4 billion'),
       ('three hundred and fifteen billion birr', '315 billion birr'), ('two hundred and seventy five billion', '275 billion'),
       ('fifty seven billion birr', '57 billion birr'), ('eighty seven percent', '87%'), ('fifteen percent', '15%'),
       ('two hundred and eighty six billion birr', '286 billion birr'), ('one point eight billion dollars', '$1.8 billion'),
       ('forty percent', '40%'), ('four point eight billion dollars', '$4.8 billion'), ('thirty five percent', '35%'),
       ('four thousand dollars', '$4,000'), ('three and a half', '3.5')]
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
    open('ethiopia.srt', 'w').write('\n'.join(out))
    names = {'S00': 'Coming up', 'CH1': 'Broke', 'CH2': 'The gold switch', 'CH3': 'Tigray', 'CH4': 'The gold pipeline', 'CH5': 'The record', 'CH6': 'The catch', 'CH7': 'The oil shock', 'CH8': 'The verdict'}
    ch = []
    for u, a, b in tl['units']:
        if names.get(u): ch.append(f'{int(a//60)}:{int(a%60):02d} {names[u]}')
    ch[0] = '0:00 Coming up'; open('chapters.txt', 'w').write('\n'.join(ch)); print('\n'.join(ch))

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'layout': layout()
    elif cmd == 'render': render([int(x) for x in sys.argv[2:]] or None)
    elif cmd == 'srt': srt()
