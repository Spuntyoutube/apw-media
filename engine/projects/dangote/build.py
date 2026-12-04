# Timeline + parallel shot render for the Bishoftu video.  usage: python3 build.py layout|render [ids]|preview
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

CAP = [('Six hundred and twenty-nine', '629'), ('six hundred and twenty-nine', '629'), ('five hundred and twenty-five naira', '₦525'), ('five hundred and twenty-five', '525'),
       ('six hundred and fifty thousand', '650,000'), ('six hundred and fifty', '650'), ('six hundred and eighty-two', '682'),
       ('three point seven million', '3.7 million'), ('one hundred and twenty', '120'), ('more than eighty percent', 'more than 80%'), ('More than eighty percent', 'More than 80%'),
       ('thirty-nine US cents', '39 US cents'), ('ten shares', '10 shares'), ('four dollars', '$4'), ('eleven billion', '11 billion'), ('four point one billion', '4.1 billion'),
       ('Thirty percent', '30%'), ('five point three billion', '5.3 billion'), ('two billion dollars', '$2 billion'), ('twenty percent', '20%'), ('fifty-eight billion dollars', '$58 billion'),
       ('four percent', '4%'), ('ten million', '10 million'), ('one point five billion dollars', '$1.5 billion'), ('four hundred and seventy-six million', '$476 million'),
       ('One point eight billion dollars', '$1.8 billion'), ('Four point seven three billion', '$4.73 billion'), ('six point two', '$6.2'), ('five point seven billion', '$5.7 billion'),
       ('one and a half billion dollar', '$1.5 billion'), ('one point six million', '1.6 million'), ('thirty to forty percent', '30 to 40%'), ('thirty percent', '30%'),
       ('W T I', 'WTI'), ('forty-eight million', '48 million'), ('forty-two percent', '42%'), ('forty-seven percent', '47%'), ('four hundred thousand', '400,000'),
       ('eighty-three thousand', '83,000'), ('one thousand naira', '₦1,000'), ('one hundred and eighty-five', '₦185'), ('more than thirty', 'more than 30'), ('N N P C', 'NNPC'),
       ('twenty percent', '20%'), ('under seven', 'under 7%'), ('fourteen point three billion dollars', '$14.3 billion'), ('one point four million', '1.4 million'),
       ('seven hundred thousand', '700,000'), ('twenty billion dollars', '$20 billion')]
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
    open('dangote.srt', 'w').write('\n'.join(out))
    names = {'S00': 'Coming up', 'TITLE': None, 'S01': 'The refinery', 'CH1': 'The frenzy', 'CH2': 'Money machine, or lucky year?', 'CH3': 'Oil from Texas', 'CH4': 'The petrol paradox', 'CH5': 'The M-word', 'CH6': 'The bet'}
    ch = []
    for u, a, b in tl['units']:
        if names.get(u): ch.append(f'{int(a//60)}:{int(a%60):02d} {names[u]}')
    ch[0] = '0:00 Coming up'; open('chapters.txt', 'w').write('\n'.join(ch)); print('\n'.join(ch))

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'layout': layout()
    elif cmd == 'render': render([int(x) for x in sys.argv[2:]] or None)
    elif cmd == 'srt': srt()
