"""Builds rigged people (GLB, metres, Y up) from MakeHuman data.
usage: python3 people.py <makehuman-data/public/data> <targets.npz> <outdir>"""
import sys, json, struct, io, os, re
import numpy as np
from PIL import Image, ImageFilter
B, TN, OUT = sys.argv[1:4]
Z = np.load(TN); H = json.load(open(B + '/models/human_full_size.json'))
BASE = np.array(H['vertices'], float).reshape(-1, 3)
JP = H['metadata']['joint_pos_idxs']
RIG = json.load(open(B + '/../../src/json/rigs/default.json'))['bones']
clean = lambda n: n.split('____')[0]

def order():
    out = []
    def add(n):
        if n in out: return
        p = RIG[n]['parent']
        if p: add(p)
        out.append(n)
    for n in RIG: add(n)
    return out
BONES = order(); BI = {n: i for i, n in enumerate(BONES)}

def faces(d):
    f = d['faces']; i = 0; q = []
    while i < len(f):
        t = f[i]; i += 1; n = 4 if t & 1 else 3
        v = f[i:i+n]; i += n; m = 0
        if t & 2: m = f[i]; i += 1
        if t & 4: i += 1
        uv = v
        if t & 8: uv = f[i:i+n]; i += n
        if t & 16: i += 1
        if t & 32: i += n
        if t & 64: i += 1
        if t & 128: i += n
        q.append((v, uv, m))
    return q
HF = faces(H)

def skin_of(d):
    nv = len(d['vertices']) // 3; k = len(d['skinIndices']) // nv
    idx = np.zeros((nv, 4), int); w = np.zeros((nv, 4))
    idx[:, :min(k, 4)] = np.array(d['skinIndices']).reshape(nv, k)[:, :4]; w[:, :min(k, 4)] = np.array(d['skinWeights'], float).reshape(nv, k)[:, :4]
    mp = np.array([BI.get(clean(b['name']), 0) for b in d['bones']])
    w[w.sum(1) == 0, 0] = 1
    return mp[idx], w / w.sum(1, keepdims=True)
HS = skin_of(H)

def tgt(v, n, a):
    k = 'targets/' + n
    if k + '.index' not in Z.files: print('  missing target', n); return
    v[Z[k + '.index']] += Z[k + '.vector'] * 1e-3 * a

def body(c):
    v = BASE.copy(); g = c['sex']
    for age, aw in c['age'].items():
        for e, w in c['eth'].items(): tgt(v, f'macrodetails/{e}-{g}-{age}', w * aw)
        m, wt = c.get('muscle', 'averagemuscle'), c.get('weight', 'averageweight')
        tgt(v, f'macrodetails/universal-{g}-{age}-{m}-{wt}', aw)
        h = c.get('height', 0)
        if h: tgt(v, f'macrodetails/height/{g}-{age}-{m}-{wt}-{"max" if h > 0 else "min"}height', abs(h) * aw)
    for n, a in c.get('face', {}).items(): tgt(v, n, a)
    return v

def normals(v, tris):
    n = np.zeros_like(v); a, b, c = v[tris[:, 0]], v[tris[:, 1]], v[tris[:, 2]]
    fn = np.cross(b - a, c - a)
    for k in range(3): np.add.at(n, tris[:, k], fn)
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)

def mesh(v, fl, uvs, skin):
    """expand to unique (vertex, uv) pairs"""
    mp = {}; P = []; T = []; raw = []
    for f, u, _ in fl:
        ids = []
        for a, b in zip(f, u):
            k = (a, b)
            if k not in mp: mp[k] = len(P); P.append(k)
            ids.append(mp[k])
        for j in range(1, len(ids) - 1):
            T.append((ids[0], ids[j], ids[j+1])); raw.append((f[0], f[j], f[j+1]))
    P = np.array(P); N = normals(v, np.array(raw)); uv = np.array(uvs).reshape(-1, 2)[P[:, 1]].copy(); uv[:, 1] = 1 - uv[:, 1]
    return dict(p=v[P[:, 0]], n=N[P[:, 0]], uv=uv, j=skin[0][P[:, 0]], w=skin[1][P[:, 0]], i=np.array(T))

class GLB:
    def __init__(s): s.b = bytearray(); s.g = dict(asset=dict(version='2.0', generator='people.py'), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], accessors=[], bufferViews=[], materials=[], textures=[], images=[], samplers=[dict(wrapS=10497, wrapT=10497)], skins=[])
    def view(s, d, t=None):
        while len(s.b) % 4: s.b.append(0)
        s.g['bufferViews'].append(dict(buffer=0, byteOffset=len(s.b), byteLength=len(d), **({'target': t} if t else {}))); s.b += d
        return len(s.g['bufferViews']) - 1
    def acc(s, a, ct, ty, t=None):
        x = dict(bufferView=s.view(a.tobytes(), t), componentType=ct, count=len(a), type=ty)
        if ty == 'VEC3': x['min'] = a.min(0).tolist(); x['max'] = a.max(0).tolist()
        s.g['accessors'].append(x); return len(s.g['accessors']) - 1
    def tex(s, im, alpha=False):
        o = io.BytesIO(); im.convert('RGBA' if alpha else 'RGB').save(o, 'PNG' if alpha else 'JPEG', **({} if alpha else dict(quality=90)))
        s.g['images'].append(dict(bufferView=s.view(o.getvalue()), mimeType='image/png' if alpha else 'image/jpeg'))
        s.g['textures'].append(dict(source=len(s.g['images']) - 1, sampler=0)); return len(s.g['textures']) - 1
    def mat(s, name, im=None, color=(1, 1, 1, 1), rough=.8, nrm=None, alpha=False, metal=0, double=True):
        m = dict(name=name, doubleSided=double, pbrMetallicRoughness=dict(baseColorFactor=list(color), roughnessFactor=rough, metallicFactor=metal))
        if im is not None: m['pbrMetallicRoughness']['baseColorTexture'] = dict(index=s.tex(im, alpha))
        if nrm is not None: m['normalTexture'] = dict(index=s.tex(nrm))
        if alpha: m['alphaMode'] = 'MASK'; m['alphaCutoff'] = .45
        s.g['materials'].append(m); return len(s.g['materials']) - 1
    def add(s, name, m, mat):
        f = lambda a, t: np.ascontiguousarray(a.astype(t))
        pr = dict(attributes=dict(POSITION=s.acc(f(m['p'] * .1, '<f4'), 5126, 'VEC3', 34962), NORMAL=s.acc(f(m['n'], '<f4'), 5126, 'VEC3', 34962), TEXCOORD_0=s.acc(f(m['uv'], '<f4'), 5126, 'VEC2', 34962),
            JOINTS_0=s.acc(f(m['j'], '<u2'), 5123, 'VEC4', 34962), WEIGHTS_0=s.acc(f(m['w'], '<f4'), 5126, 'VEC4', 34962)), indices=s.acc(f(m['i'].reshape(-1), '<u4'), 5125, 'SCALAR', 34963), material=mat)
        s.g['meshes'].append(dict(name=name, primitives=[pr])); s.g['nodes'].append(dict(name=name, mesh=len(s.g['meshes']) - 1, skin=0)); s.g['scenes'][0]['nodes'].append(len(s.g['nodes']) - 1)
    def save(s, p):
        s.g['buffers'] = [dict(byteLength=len(s.b))]; j = json.dumps(s.g).encode(); j += b' ' * (-len(j) % 4); s.b += b'\0' * (-len(s.b) % 4)
        open(p, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(s.b)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(s.b), 0x004E4942) + s.b)

def noise(n, cells, seed):
    r = np.random.default_rng(seed).random((cells, cells)); r = np.pad(r, ((0, 1), (0, 1)), 'wrap')
    x = np.linspace(0, cells, n, endpoint=False); i = x.astype(int); f = x - i; f = f * f * (3 - 2 * f)
    a = r[i][:, i] * (1 - f) + r[i][:, i+1] * f; b = r[i+1][:, i] * (1 - f) + r[i+1][:, i+1] * f
    return a * (1 - f[:, None]) + b * f[:, None]
def camo(im, cols, seed=1):
    n = 1024; im = im.convert('RGB').resize((n, n)); L = np.asarray(im.convert('L'), float) / 255
    loc = np.asarray(Image.fromarray((L * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(40)), float) / 255
    sh = np.clip(L / np.maximum(loc, .04), .45, 1.5)[..., None]
    o = np.ones((n, n, 3)) * np.array(cols[0])
    for k, c in enumerate(cols[1:]):
        m = noise(n, 14, seed + k * 7) * .55 + noise(n, 34, seed + k * 7 + 1) * .3 + noise(n, 80, seed + k * 7 + 2) * .15
        o[m > np.quantile(m, .66 + .06 * k)] = c
    return Image.fromarray(np.clip(o * sh, 0, 255).astype('uint8'))
def recolor(im, rgb, amt=1.0):
    a = np.asarray(im.convert('RGB').resize((1024, 1024)), float); L = a.mean(2, keepdims=True); g = L / max(np.median(L[L > 12]), 1)
    return Image.fromarray(np.clip(a * (1 - amt) + np.clip(.45 + .55 * g, .3, 1.45) * np.array(rgb) * amt, 0, 255).astype('uint8'))

LOGO = {'male_casualsuit04': (254, 52, 320, 118, 0, 64), 'male_casualsuit06': (226, 60, 320, 106, 0, 46), 'female_casualsuit01': (362, 78, 448, 160, -88, 0), 'female_casualsuit02': (362, 78, 448, 160, -88, 0)}
def plain(im, id, top, low):
    """T-shirt without the print, shirt and trousers in their own colours"""
    im = im.convert('RGB').resize((1024, 1024)); x0, y0, x1, y1, dx, dy = [2 * v for v in LOGO[id]]; im.paste(im.crop((x0 + dx, y0 + dy, x1 + dx, y1 + dy)), (x0, y0)); a = np.asarray(im, float); L = a.mean(2, keepdims=True); yy, xx = np.mgrid[0:1024, 0:1024]
    cut = 436 if id.startswith('male') else 440; lowm = (yy > cut) & ~((xx > 770) & (yy > 560) if id.startswith('female') else (xx > 9999)); o = np.zeros_like(a)
    for m, c in ((~lowm, top), (lowm, low)): g = L[m]; g = g / np.median(g); o[m] = np.clip(.5 + .5 * g, .3, 1.5) * np.array(c)
    return Image.fromarray(np.clip(o, 0, 255).astype('uint8'))

def skin_img(names, ws):
    o = 0
    for n, w in zip(names, ws):
        d = f'{B}/skins/{n}/textures/'; f = sorted(x for x in os.listdir(d) if 'diffuse' in x)[0]
        o = o + np.asarray(Image.open(d + f).convert('RGB').resize((2048, 2048), Image.LANCZOS), float) * w
    return Image.fromarray(np.clip(o, 0, 255).astype('uint8'))

def build(name, c):
    v = body(c); k = np.ptp(v[:13380, 1]) / np.ptp(BASE[:13380, 1]); g = GLB(); hide = np.zeros(len(v), bool); worn = []
    for it in c['wear']:
        kind, n = it['id'].split('/'); d = json.load(open(f'{B}/proxies/{kind}/{n}/{n}.json'))
        ref = np.array(d['ref_vIdxs']); w = np.array(d['weights'], float); off = np.array(d['offsets'], float)
        p = (v[ref] * w[..., None]).sum(1) + off * k * it.get('off', 1)
        dv = d['metadata'].get('deleteVerts') or []
        if len(dv) and not it.get('keep'): hide |= np.resize(np.array(dv, bool), len(v)) if len(dv) == len(v) else np.pad(np.array(dv, bool), (0, max(0, len(v) - len(dv))))[:len(v)]
        worn.append((it, kind, n, d, p))
    bf = [f for f in HF if f[2] == 0 and not all(hide[a] for a in f[0])]
    used = [BI[x] for x in BI]
    floor = min([p[:, 1].min() for _, kd, n, _, p in worn if 'hoe' in n or 'oots' in n] + [v[[a for f in bf for a in f[0]], 1].min()])
    shift = np.array([0, -floor, 0]); v += shift
    g.add('body', mesh(v, bf, H['uvs'][0], HS), g.mat('skin', skin_img(*c['skin']), rough=.55, double=False))
    for it, kind, n, d, p in worn:
        p = p + shift; m = d['materials'][0]; td = f'{B}/proxies/{kind}/{n}/'
        im = Image.open(td + (('textures/' + it['tex']) if 'tex' in it else m['mapDiffuse'])) if 'mapDiffuse' in m else None
        col = (1, 1, 1, 1) if im else tuple(m.get('colorDiffuse', [1, 1, 1])) + (1,)
        al = kind in ('hair', 'eyebrows', 'eyelashes', 'eyes') or (im is not None and im.mode in ('RGBA', 'LA', 'P') and np.asarray(im.convert('RGBA'))[..., 3].min() < 100)
        if 'camo' in it: im = camo(im, it['camo']); al = False
        if 'rgb' in it and im: 
            A = im.convert('RGBA').split()[3]; im = recolor(im, it['rgb'], it.get('amt', 1)); 
            if al: im = im.convert('RGBA'); im.putalpha(A.resize(im.size))
        if 'tee' in it and im: im = plain(im, it['id'].split('/')[-1], *it['tee'])
        if 'suit' in it and im:  # dye the dark cloth only, then repaint the tie (red) or open the collar
            from PIL import ImageDraw
            q = np.asarray(im.convert('RGB'), float); g_ = q.mean(-1, keepdims=True); dk = np.clip((90 - g_) / 40, 0, 1); q = q * (1 - dk) + (g_ / 44 * np.array(it['suit'])) * dk
            k = im.size[0] / 512; pl = [(150 + x / 8, y / 8) for x, y in ((366, 372), (440, 326), (486, 360), (494, 430), (404, 612), (318, 722), (272, 752), (304, 560), (346, 480))]
            mk = Image.new('L', im.size); ImageDraw.Draw(mk).polygon([(x * k, y * k) for x, y in pl], fill=255); mk = np.asarray(mk.filter(ImageFilter.GaussianBlur(.5 * k)), float)[..., None] / 255
            q = q * (1 - mk) + np.array(it['tie']) * mk
            if 'open' in it:
                mk = Image.new('L', im.size); ImageDraw.Draw(mk).polygon([((150 + x / 8) * k, y / 8 * k) for x, y in ((356, 384), (440, 312), (492, 356), (488, 404), (412, 548), (398, 548))], fill=255); mk = np.asarray(mk.filter(ImageFilter.GaussianBlur(.5 * k)), float)[..., None] / 255
                q = q * (1 - mk) + np.array(it['open']) * mk
            mk = mk * 0; im = Image.fromarray(np.clip(q * (1 - mk) + np.array(it['tie']) * mk, 0, 255).astype('uint8'))
        if 'tint' in it: col = tuple(it['tint']) + (1,)
        if im and max(im.size) > 1024: im = im.resize([int(s * 1024 / max(im.size)) for s in im.size], Image.LANCZOS)
        nr = Image.open(td + m['mapNormal']) if 'mapNormal' in m and os.path.exists(td + m['mapNormal']) else None
        g.add(n, mesh(p, faces(d), d['uvs'][0], skin_of(d)), g.mat(kind + ':' + n, im, col, {'eyes': .12, 'hair': .5}.get(kind, it.get('rough', .85)), nr, al))
    if c.get('vest'):
        # armour carrier: torso faces of the helper suit, pushed outward and given a fabric material
        ti = {BI[x] for x in ('spine01', 'spine02', 'spine03', 'spine04', 'breast.L', 'breast.R', 'clavicle.L', 'clavicle.R', 'shoulder01.L', 'shoulder01.R')}
        ids = [i for i, m in enumerate(H['materials']) if m['DbgName'] == 'helper-tights']
        wt = np.array([sum(w for j, w in zip(HS[0][i], HS[1][i]) if j in ti) for i in range(len(v))])
        lo, hi = JP['spine04____head'], JP['neck01____head']; ylo = v[lo, 1].mean(); yhi = v[hi, 1].mean()
        fl = [f for f in HF if f[2] in ids and all(wt[a] > .55 and ylo - .2 < v[a, 1] and abs(v[a, 0]) < 1.25 and not (v[a, 1] > yhi - .95 and abs(v[a, 0]) < .72) for a in f[0])]
        par = {}  # keep the front and back panels, dropping stray shoulder faces
        def find(x):
            while par.setdefault(x, x) != x: x = par[x]
            return x
        for f, _, _ in fl:
            for a in f[1:]: par[find(a)] = find(f[0])
        rt = [find(f[0][0]) for f in fl]; fl = [f for f, q in zip(fl, rt) if rt.count(q) > .15 * len(rt)]
        T = np.array([(f[0], f[j], f[j+1]) for f, _, _ in fl for j in range(1, len(f) - 1)]); N = normals(v, T)
        vv = v.copy()
        for _ in range(6):
            s = np.zeros_like(vv); cnt = np.zeros(len(vv))
            for a, b in ((0, 1), (1, 2), (2, 0)):
                np.add.at(s, T[:, a], vv[T[:, b]]); np.add.at(s, T[:, b], vv[T[:, a]]); np.add.at(cnt, T[:, a], 1); np.add.at(cnt, T[:, b], 1)
            q = cnt > 0; vv[q] = vv[q] * .5 + s[q] / cnt[q, None] * .5
        vv = vv + normals(vv, T) * .6
        n = 512; r = np.random.default_rng(3); tx = np.ones((n, n, 3)) * np.array(c['vest']) * (1 + .12 * (np.indices((n, n)).sum(0) % 4 < 2) - .06)[..., None] * (.94 + .12 * r.random((n, n, 1)))
        ok = np.isin(HS[0], list(ti)); w_ = HS[1] * ok; HV = (np.where(ok, HS[0], 0), w_ / np.maximum(w_.sum(1, keepdims=True), 1e-9))
        m = mesh(vv, fl, H['uvs'][0], HV); m['uv'] = m['p'][:, :2] * .8
        g.add('vest', m, g.mat('vest', Image.fromarray(np.clip(tx, 0, 255).astype('uint8')), rough=.95))
    # skeleton: every bone keeps identity rest rotation, so a pose is a plain rotation about its joint
    jp = {b: v[JP[b + '____head']].mean(0) * .1 for b in BONES}; n0 = len(g.g['nodes'])
    for b in BONES:
        pr = RIG[b]['parent']; t = jp[b] - (jp[pr] if pr else 0)
        ch = [n0 + BI[x] for x in BONES if RIG[x]['parent'] == b]
        g.g['nodes'].append(dict(name=b.replace('.', '_'), translation=t.tolist(), extras=dict(tail=(v[JP[b + '____tail']].mean(0) * .1 - jp[b]).tolist()), **({'children': ch} if ch else {})))
    g.g['scenes'][0]['nodes'].append(n0)
    ib = np.tile(np.eye(4), (len(BONES), 1, 1)); ib[:, 3, :3] = [-jp[b] for b in BONES]
    g.g['skins'] = [dict(joints=[n0 + i for i in range(len(BONES))], skeleton=n0, inverseBindMatrices=g.acc(ib.astype('<f4'), 5126, 'MAT4'))]
    hd = v[:13380][v[:13380, 1] > v[JP['neck03____head'], 1].mean() + .35] * .1
    g.g['nodes'][n0].setdefault('extras', {}).update(head=[hd.min(0).tolist(), hd.max(0).tolist()], height=float(v[:13380, 1].max() * .1))
    g.save(f'{OUT}/{name}.glb'); print(f'{name}: {v[:13380,1].max()*.1:.2f} m, {os.path.getsize(f"{OUT}/{name}.glb")/1e6:.1f} MB')

ind = {'caucasian': .5, 'african': .2, 'asian': .3}
def sk(sex, age, dark=.35): return ([f'{age}_caucasian_{sex}', f'{age}_african_{sex}'], [1 - dark, dark])
EY = dict(id='eyes/HighPolyEyes', tex='brown_eye.png'); LA = dict(id='eyelashes/eyelashes02')
BR = lambda n: dict(id=f'eyebrows/eyebrow{n:03d}')
H0 = lambda n, **k: dict(id='hair/' + n, **k); C = lambda n, **k: dict(id='clothes/' + n, **k)
blk = dict(rgb=(26, 22, 20), amt=.75)
P = dict(
 commando=dict(sex='male', age={'young': 1}, eth=ind, muscle='maxmuscle', height=.3, skin=sk('male', 'young', .3), vest=(62, 64, 46), face={'chin/chin-width-incr': .4, 'head/head-square': .4},
   wear=[EY, LA, BR(1), H0('short04'), C('male_casualsuit01', camo=[(104, 104, 72), (66, 74, 46), (74, 58, 40), (34, 36, 28)]), C('shoes03')]),
 guard=dict(sex='male', age={'young': .45, 'old': .55}, eth={'caucasian': .4, 'african': .35, 'asian': .25}, weight='maxweight', skin=sk('male', 'middleage', .5),
   wear=[EY, LA, BR(7), H0('short02', **blk), H0('Moustache'), C('male_casualsuit01', rgb=(150, 122, 78)), C('shoes01')]),
 businessman=dict(sex='male', age={'young': .7, 'old': .3}, eth=ind, height=.2, skin=sk('male', 'middleage', .3), face={'nose/nose-hump-incr': .5},
   wear=[EY, LA, BR(3), H0('short04'), C('male_elegantsuit01'), C('shoes03')]),
 worker=dict(sex='male', age={'young': 1}, eth={'caucasian': .3, 'african': .45, 'asian': .25}, height=-.2, skin=sk('male', 'young', .55), face={'head/head-oval': .6},
   wear=[EY, LA, BR(8), H0('short04'), C('male_worksuit01', tint=(.8, .8, .8)), C('shoes01')]),
 uncle=dict(sex='male', age={'old': .8, 'young': .2}, eth=ind, weight='maxweight', height=-.35, skin=sk('male', 'old', .35), face={'head/head-round': .7, 'nose/nose-volume-incr': .6},
   wear=[EY, LA, BR(7), H0('short02', rgb=(150, 148, 145)), H0('Moustache'), C('glasses'), C('male_casualsuit03', rgb=(92, 128, 160), amt=.6), C('shoes04')]),
 fisherman=dict(sex='male', age={'old': .5, 'young': .5}, eth={'caucasian': .25, 'african': .4, 'asian': .35}, weight='minweight', skin=sk('male', 'old', .6),
   wear=[EY, LA, BR(1), H0('short04'), H0('Full_beard'), C('Fishing_Hat_01'), C('male_casualsuit06', rgb=(168, 150, 120), amt=.35), C('shoes02')]),
 agent=dict(sex='male', age={'young': .75, 'old': .25}, eth={'caucasian': .85, 'african': .15}, muscle='maxmuscle', height=.3, skin=sk('male', 'middleage', .08), face={'head/head-square': .5, 'chin/chin-width-incr': .4},
   wear=[EY, LA, BR(3), H0('short04', rgb=(70, 52, 38)), C('male_elegantsuit01', suit=(24, 25, 30), tie=(46, 52, 78)), C('shoes03')]),
 agent2=dict(sex='male', age={'young': .6, 'old': .4}, eth={'african': .8, 'caucasian': .2}, muscle='maxmuscle', height=.25, skin=sk('male', 'middleage', .9), face={'head/head-oval': .4},
   wear=[EY, LA, BR(8), H0('short04', rgb=(28, 24, 22)), C('male_elegantsuit01', suit=(30, 34, 44), tie=(120, 24, 30)), C('shoes03')]),
 marksman=dict(sex='male', age={'young': 1}, eth={'caucasian': .8, 'asian': .2}, muscle='maxmuscle', height=.15, skin=sk('male', 'young', .12), vest=(34, 36, 38), face={'chin/chin-width-incr': .4},
   wear=[EY, LA, BR(1), H0('short04', rgb=(60, 44, 32)), C('male_casualsuit01', rgb=(58, 62, 52)), C('shoes03')]),
 cop=dict(sex='male', age={'young': .6, 'old': .4}, eth={'caucasian': 1}, height=.1, skin=sk('male', 'middleage', .05), vest=(20, 22, 30),
   wear=[EY, LA, BR(7), H0('short02', rgb=(84, 62, 44)), C('male_casualsuit01', rgb=(32, 40, 66)), C('shoes03')]),
 roofboy=dict(sex='male', age={'young': .75, 'child': .25}, eth={'caucasian': 1}, weight='minweight', height=.05, skin=sk('male', 'young', .02), face={'head/head-oval': .6},
   wear=[EY, LA, BR(3), H0('short03', rgb=(112, 84, 52)), C('male_casualsuit04', tee=((126, 130, 130), (86, 82, 70))), C('shoes06')]),
 fan1=dict(sex='male', age={'old': .6, 'young': .4}, eth={'caucasian': 1}, weight='maxweight', skin=sk('male', 'middleage', .03), face={'head/head-round': .5},
   wear=[EY, LA, BR(7), H0('short02', rgb=(150, 120, 84)), H0('Full_beard', rgb=(140, 104, 70)), C('male_casualsuit06', tee=((150, 24, 32), (58, 72, 100))), C('shoes02')]),
 fan2=dict(sex='female', age={'young': .7, 'old': .3}, eth={'caucasian': 1}, skin=sk('female', 'young', .03), face={'mouth/mouth-angles-up': .3},
   wear=[EY, LA, BR(10), H0('long01', rgb=(206, 164, 98)), C('female_casualsuit01', tee=((34, 62, 132), (66, 82, 112))), C('shoes05')]),
 fan3=dict(sex='male', age={'young': 1}, eth={'caucasian': .9, 'african': .1}, skin=sk('male', 'young', .05), height=.1,
   wear=[EY, LA, BR(1), H0('short01', rgb=(92, 64, 40)), C('male_casualsuit04', tee=((214, 212, 204), (52, 64, 92))), C('shoes06')]),
 fan4=dict(sex='female', age={'old': .8, 'young': .2}, eth={'caucasian': 1}, weight='maxweight', skin=sk('female', 'old', .02),
   wear=[EY, LA, BR(10), H0('bob01', rgb=(196, 176, 150)), C('female_casualsuit02', tee=((178, 40, 50), (70, 86, 118))), C('shoes05')]),
 fireman=dict(sex='male', age={'old': .5, 'young': .5}, eth={'caucasian': 1}, skin=sk('male', 'middleage', .03),
   wear=[EY, LA, BR(7), H0('short04', rgb=(120, 104, 88)), C('male_worksuit01', tint=(1, .8, .5)), C('shoes01')]),
 president=dict(sex='male', age={'old': .8, 'young': .2}, eth={'caucasian': 1}, weight='maxweight', height=.24, skin=sk('male', 'old', .0), face={'head/head-square': .35, 'head/head-fat-incr': .1, 'chin/chin-width-incr': .35, 'neck/neck-double-incr': .6, 'chin/chin-prominent-decr': .2, 'mouth/mouth-scale-horiz-decr': .35, 'mouth/mouth-trans-forward': .35, 'mouth/mouth-angles-down': .25, 'mouth/mouth-lowerlip-volume-incr': .4, 'mouth/mouth-upperlip-height-decr': .3, 'nose/nose-volume-incr': .25, 'nose/nose-width3-incr': .3, 'eyebrows/eyebrows-trans-down': .5, 'forehead/forehead-scale-vert-incr': .25, **{f'eyes/{q}-eye-{n}': w for q in 'lr' for n, w in (('height2-decr', .5), ('height1-decr', .4), ('height3-decr', .5), ('bag-incr', .35), ('corner2-up', .5), ('scale-decr', .25))}, **{f'cheek/{q}-cheek-volume-incr': .2 for q in 'lr'}},
   wear=[dict(id='eyes/HighPolyEyes', tex='blue_eye.png'), LA, dict(id='eyebrows/eyebrow007', rgb=(330, 262, 165)), H0('short04', rgb=(198, 150, 82)), C('male_elegantsuit01', suit=(20, 28, 62), tie=(188, 16, 24)), C('shoes03')]),
 president_rally=dict(sex='male', age={'old': .8, 'young': .2}, eth={'caucasian': 1}, weight='maxweight', height=.24, skin=sk('male', 'old', .0), face={'head/head-square': .35, 'head/head-fat-incr': .1, 'chin/chin-width-incr': .35, 'neck/neck-double-incr': .6, 'chin/chin-prominent-decr': .2, 'mouth/mouth-scale-horiz-decr': .35, 'mouth/mouth-trans-forward': .35, 'mouth/mouth-angles-down': .25, 'mouth/mouth-lowerlip-volume-incr': .4, 'mouth/mouth-upperlip-height-decr': .3, 'nose/nose-volume-incr': .25, 'nose/nose-width3-incr': .3, 'eyebrows/eyebrows-trans-down': .5, 'forehead/forehead-scale-vert-incr': .25, **{f'eyes/{q}-eye-{n}': w for q in 'lr' for n, w in (('height2-decr', .5), ('height1-decr', .4), ('height3-decr', .5), ('bag-incr', .35), ('corner2-up', .5), ('scale-decr', .25))}, **{f'cheek/{q}-cheek-volume-incr': .2 for q in 'lr'}},
   wear=[dict(id='eyes/HighPolyEyes', tex='blue_eye.png'), LA, dict(id='eyebrows/eyebrow007', rgb=(330, 262, 165)), H0('short04', rgb=(198, 150, 82)), C('male_elegantsuit01', suit=(20, 28, 62), tie=(206, 207, 210), open=(204, 205, 208)), C('shoes03')]),
 woman=dict(sex='female', age={'young': 1}, eth=ind, skin=sk('female', 'young', .28), face={'mouth/mouth-angles-up': .5},
   wear=[EY, LA, BR(10), H0('long01', **blk), C('female_elegantsuit01'), C('shoes03')]),
 dadi=dict(sex='female', age={'old': 1}, eth=ind, weight='averageweight', height=-.4, skin=sk('female', 'old', .35), face={'mouth/mouth-angles-up': .5},
   wear=[EY, LA, BR(10), H0('Wig_bun_blonde', rgb=(165, 163, 160)), C('Coat', rgb=(128, 44, 52), amt=.8), C('shoes01')]),
 girl=dict(sex='female', age={'child': 1}, eth=ind, height=.35, skin=sk('female', 'young', .25), face={'mouth/mouth-angles-up': .6},
   wear=[EY, LA, BR(10), H0('ponytail01', **blk), C('female_casualsuit01', rgb=(210, 120, 40), amt=.15), C('Rucksack1'), C('shoes05')]),
 boy=dict(sex='male', age={'child': 1}, eth=ind, height=.35, skin=sk('male', 'young', .35), face={'mouth/mouth-angles-up': .6},
   wear=[EY, LA, BR(3), H0('short02', **blk), C('male_casualsuit04'), C('shoes06')]),
)
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for n in (sys.argv[4:] or P): build(n, P[n])
