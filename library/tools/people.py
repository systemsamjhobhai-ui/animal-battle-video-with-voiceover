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

def lips(im, rgb):
    """lipstick: the reddest skin, dyed"""
    if not rgb: return im
    q = np.asarray(im, float); rd = (q[..., 0] - q[..., 1]) / np.maximum(q[..., 0], 1); t = np.quantile(rd, .988); m = np.clip((rd - t) / (.06 * t + 1e-6) + .3, 0, 1); m = np.asarray(Image.fromarray((m * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(3)), float)[..., None] / 255 * .7; g = q.mean(-1, keepdims=True); return Image.fromarray(np.clip(q * (1 - m) + g / 120 * np.array(rgb) * m, 0, 255).astype('uint8'))

def build(name, c):
    v = body(c); k = np.ptp(v[:13380, 1]) / np.ptp(BASE[:13380, 1]); g = GLB(); hide = np.zeros(len(v), bool); worn = []
    for it in c['wear']:
        kind, n = it['id'].split('/'); d = json.load(open(f'{B}/proxies/{kind}/{n}/{n}.json'))
        ref = np.array(d['ref_vIdxs']); w = np.array(d['weights'], float); off = np.array(d['offsets'], float)
        p = (v[ref] * w[..., None]).sum(1) + off * k * it.get('off', 1)
        dv = d['metadata'].get('deleteVerts') or []
        if len(dv) and not it.get('keep'): hide |= np.resize(np.array(dv, bool), len(v)) if len(dv) == len(v) else np.pad(np.array(dv, bool), (0, max(0, len(v) - len(dv))))[:len(v)]
        worn.append((it, kind, n, d, p))
    if c.get('kurta'): hide |= np.array([sum(w for j, w in zip(HS[0][i], HS[1][i]) if re.match(c.get('under', r'(upperarm|lowerarm0[12]|spine|clavicle|shoulder|breast|pelvis|upperleg|lowerleg|root)'), BONES[j])) > .8 and v[i, 1] < v[JP['neck01____head'], 1].mean() - (1.35 if c.get('open') else .1) for i in range(len(v))])
    bf = [f for f in HF if f[2] == 0 and not all(hide[a] for a in f[0])]
    used = [BI[x] for x in BI]
    floor = min([p[:, 1].min() for _, kd, n, _, p in worn if 'hoe' in n or 'oots' in n] + [v[[a for f in bf for a in f[0]], 1].min()])
    shift = np.array([0, -floor, 0]); v += shift
    g.add('body', mesh(v, bf, H['uvs'][0], HS), g.mat('skin', lips(skin_img(*c['skin']), c.get('lips')), rough=.55, double=False))
    for it, kind, n, d, p in worn:
        p = p + shift; m = d['materials'][0]; td = f'{B}/proxies/{kind}/{n}/'
        im = Image.open(td + (('textures/' + it['tex']) if 'tex' in it else m['mapDiffuse'])) if 'mapDiffuse' in m else None
        col = (1, 1, 1, 1) if im else tuple(m.get('colorDiffuse', [1, 1, 1])) + (1,)
        al = kind in ('hair', 'eyebrows', 'eyelashes', 'eyes') or (im is not None and im.mode in ('RGBA', 'LA', 'P') and np.asarray(im.convert('RGBA'))[..., 3].min() < 100)
        if 'camo' in it: im = camo(im, it['camo']); al = False
        if 'rgb' in it and im: 
            A = im.convert('RGBA').split()[3]; im = recolor(im, it['rgb'], it.get('amt', 1)); 
            if al: im = im.convert('RGBA'); im.putalpha(A.resize(im.size))
        if 'flat' in it: A = im.convert('RGBA').split()[3]; im = Image.new('RGBA', im.size, it['flat'] + (255,)); im.putalpha(A); al = True
        if 'tee' in it and im: im = plain(im, it['id'].split('/')[-1], *it['tee'])
        if 'guard' in it and im:  # shirt and trousers of the same suit dyed apart: denim is the blue part
            q = np.asarray(im.convert('RGB'), float); g_ = q.mean(-1, keepdims=True); dn = np.clip((q[..., 2:] - q[..., :1] - 6) / 14, 0, 1); dn = np.asarray(Image.fromarray((dn[..., 0] * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(4)), float)[..., None] / 255; a_, b_ = (np.array(c, float) for c in it['guard']); lo = [g_[(dn > .5)].mean() if (dn > .5).any() else 120, g_[(dn <= .5)].mean()]; print('guard', (dn > .5).mean(), lo); q = (g_ / lo[1]) ** .8 * a_ * (1 - dn) + (g_ / lo[0]) ** .7 * b_ * dn; im = Image.fromarray(np.clip(q, 0, 255).astype('uint8'))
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
    if c.get('kurta'):
        # kurta (sleeves, body, knee-length skirt), churidar and sleeveless bandhgala jacket, all cut from the helper suit
        mid = lambda *n: {i for i, m in enumerate(H['materials']) if m['DbgName'] in n}; ti, sk_ = mid('helper-tights'), mid('helper-skirt')
        J = lambda n: v[JP[n + '____head'], :].mean(0); hip, knee, neck = J('upperleg01.L')[1], J('lowerleg01.L')[1], J('neck01')[1]; wr = abs(J('wrist.L')[0]); sh = abs(J('upperarm01.L')[0])
        arm = np.array([sum(w for j, w in zip(HS[0][i], HS[1][i]) if re.match(r'(upperarm|lowerarm|wrist|finger|metacarpal)', BONES[j])) for i in range(len(v))])
        tg = [f for f in HF if f[2] in ti]; sg = [f for f in HF if f[2] in sk_]
        def puff(fl, off, it):
            T = np.array([(f[0], f[j], f[j+1]) for f, _, _ in fl for j in range(1, len(f) - 1)]); vv = v.copy(); q = np.zeros(len(vv), bool); q[T.ravel()] = True
            for _ in range(it):
                a_ = np.zeros_like(vv); n_ = np.zeros(len(vv))
                for a, b in ((0, 1), (1, 2), (2, 0)): np.add.at(a_, T[:, a], vv[T[:, b]]); np.add.at(a_, T[:, b], vv[T[:, a]]); np.add.at(n_, T[:, a], 1); np.add.at(n_, T[:, b], 1)
                vv[q] = vv[q] * .5 + a_[q] / n_[q, None] * .5
            return vv + normals(vv, T) * off
        def weave(rgb, seed):
            n = 1024; r = np.random.default_rng(seed); f = (noise(n, 24, seed) - .5) * .03 + (noise(n, 90, seed + 1) - .5) * .04 + (r.random((n, n)) - .5) * .06; return Image.fromarray(np.clip(np.array(rgb) * (1 + f[..., None]), 0, 255).astype('uint8'))
        def hgt(seed):  # hanging folds: long and thin, bent by slow noise
            n = 1024; y, x = np.indices((n, n)) / n; w_ = noise(n, 6, seed) + .5 * noise(n, 13, seed + 2); q = lambda k, p: .5 + .5 * np.sin(2 * np.pi * (x * k + 1.3 * w_ + p)); return q(9, .1) ** 2 * noise(n, 5, seed + 4) + .6 * q(17, .6) ** 2 * noise(n, 8, seed + 5) + .35 * noise(n, 30, seed + 6)
        def folds(seed):
            h = np.asarray(Image.fromarray((hgt(seed) * 120).clip(0, 255).astype('uint8')).filter(ImageFilter.GaussianBlur(3)), float) / 120; gx = np.roll(h, -2, 1) - np.roll(h, 2, 1); gy = np.roll(h, -2, 0) - np.roll(h, 2, 0); N = np.stack([-gx * 3.6, gy * 3.6, np.ones_like(h)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True); return Image.fromarray((N * 127 + 128).clip(0, 255).astype('uint8'))
        def worn_(rgb, seed):  # woven cloth with folds, dust and old stains
            n = 1024; r = np.random.default_rng(seed); h = hgt(seed); st = np.clip((noise(n, 5, seed + 8) * .6 + noise(n, 17, seed + 9) * .4 - .5) * 3.2, 0, 1)[..., None] * c.get('dirt', .25); a = np.array(rgb) * (.86 + .15 * np.clip(h, 0, 1) + (r.random((n, n)) - .5) * .09 + .05 * (np.indices((n, n)).sum(0) % 4 < 2))[..., None]; return Image.fromarray(np.clip(a * (1 - st) + np.array((118, 88, 56)) * st, 0, 255).astype('uint8'))
        W_ = np.zeros((len(v), len(BONES))); [np.add.at(W_, (np.arange(len(v)), HS[0][:, k]), HS[1][:, k]) for k in range(4)]
        def tri(nm, P, N, w, I, rgb, seed, rough):
            j = np.argsort(-w, 1)[:, :4]; q = np.take_along_axis(w, j, 1); q /= q.sum(1, keepdims=True)
            g.add(nm, dict(p=P, n=N, uv=np.stack([P[:, 0] * .22 + P[:, 2] * .22, P[:, 1] * .22], 1), j=j, w=q, i=I), g.mat(nm, weave(rgb, seed) if c.get('jacket') else worn_(rgb, seed), rough=rough, nrm=None if c.get('jacket') else folds(seed)))
        def put(nm, fl, vv, rgb, seed, cuts, rough=.9, hem=.07):
            """keep the part of the cloth where every field is positive, cut exactly along the line, with a folded edge"""
            T = np.array([(f[0], f[j], f[j+1]) for f, _, _ in fl for j in range(1, len(f) - 1)]); N = normals(vv, T); P, Q, w = list(vv), list(N), list(W_); F = [list(x) for x in cuts]; T = [tuple(t) for t in T]; rim = []
            for k in range(len(F)):
                out, mp, cutv = [], {}, set()
                def mid_(a, b):
                    key = (min(a, b), max(a, b))
                    if key not in mp:
                        t = F[k][a] / (F[k][a] - F[k][b]); mp[key] = len(P); P.append(P[a] * (1 - t) + P[b] * t); Q.append(Q[a] * (1 - t) + Q[b] * t); w.append(w[a] * (1 - t) + w[b] * t)
                        for h in F: h.append(h[a] * (1 - t) + h[b] * t)
                    return mp[key]
                for t in T:
                    poly = []; ed = []
                    for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
                        if F[k][a] > 0: poly.append(a)
                        if (F[k][a] > 0) != (F[k][b] > 0): m_ = mid_(a, b); poly.append(m_); ed.append((m_, F[k][a] > 0))
                    for i in range(1, len(poly) - 1): out.append((poly[0], poly[i], poly[i+1]))
                    if len(ed) == 2: rim.append((ed[0][0], ed[1][0]) if ed[0][1] else (ed[1][0], ed[0][0]))
                T = out
            n0 = len(P); mp = {}
            for a, b in rim:  # turn the hem inward so the cloth has thickness
                for x in (a, b):
                    if x not in mp: mp[x] = len(P); P.append(P[x] - Q[x] * hem); Q.append(Q[x]); w.append(w[x])
                T += [(a, b, mp[b]), (a, mp[b], mp[a])]
            used_ = sorted({i for t in T for i in t}); ix = {i: k for k, i in enumerate(used_)}; A = lambda L: np.array([L[i] for i in used_]); n = A(Q); tri(nm, A(P), n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9), A(w), np.array([[ix[i] for i in t] for t in T]), rgb, seed, rough)
        def smooth(f, fl, it=8):
            E_ = np.array([(a, b) for q, _, _ in fl for a, b in zip(q, q[1:] + q[:1])]); f = f.astype(float).copy()
            for _ in range(it): s_ = np.zeros(len(f)); n_ = np.zeros(len(f)); np.add.at(s_, E_[:, 0], f[E_[:, 1]]); np.add.at(s_, E_[:, 1], f[E_[:, 0]]); np.add.at(n_, E_[:, 0], 1); np.add.at(n_, E_[:, 1], 1); k_ = n_ > 0; f[k_] = f[k_] * .5 + .5 * s_[k_] / n_[k_]
            return f
        X = np.abs(v); wl, el = J('wrist.L'), J('lowerarm01.L'); d_ = (wl - el) / np.linalg.norm(wl - el); al = (np.c_[X[:, 0], v[:, 1:]] - wl) @ d_; ar = smooth(arm, tg, 10); one = np.ones(len(v))
        legs = [f for f in tg if all(arm[a] < .3 and v[a, 1] < hip + .6 for a in f[0])]; body_ = [f for f in tg if all(v[a, 1] > hip - 1.2 for a in f[0])]; zn = J('neck01')[2]
        kv = puff(sg, .08 + .4 * np.clip((hip + .1 - v[:, 1:2]) / 1.4, 0, 1) if c.get('dhoti') else .1, 3 if c.get('dhoti') else 2); lo_ = c.get('low', c['kurta']); ft = J('foot.L')[1]
        if c.get('sari'): put('kurta_low', sg, puff(sg, .12, 2), c['sari'], 11, [v[:, 1] - ft - .25])
        elif c.get('dhoti'): put('kurta_low', sg, kv, c['kurta'], 11, [kv[:, 1] - knee - 1.5]); put('churidar', legs, puff(legs, .24, 7), lo_, 13, [v[:, 1] - ft - c['dhoti'], hip - .9 - v[:, 1]])
        else: put('kurta_low', sg, kv, c['kurta'], 11, [kv[:, 1] - knee + .35]); put('churidar', legs, puff(legs, .06, 1), lo_, 13, [v[:, 1] - ft - .15])
        put('kurta_top', body_, puff(body_, .16, 3), c['kurta'], 12, [np.where(arm > .3, -c.get('sleeve', .12) - al, 1), v[:, 1] - hip + .3] + ([np.maximum((X[:, 0] - .72) * 2, np.where(v[:, 2] > J('neck01')[2], neck - .55 - 1.1 * np.clip(.3 - X[:, 0], 0, 1) - v[:, 1], neck + .05 - v[:, 1]))] if c.get('open') else []))
        jt = [f for f in tg if all(v[a, 1] > hip - 2.2 and (v[a, 1] > hip or arm[a] < .3) for a in f[0])]; jv = puff(jt, .3, 6); a2 = smooth(ar, tg, 40); rn = np.hypot(jv[:, 0], (jv[:, 2] - zn) * .9)
        if c.get('pallu'):  # the loose end: from the right hip over the left shoulder, front and back
            x0, y0_, x1, y1_ = -1.5, hip + .6, 1.0, neck - .1; dx, dy = x1 - x0, y1_ - y0_; L_ = np.hypot(dx, dy); dd = ((jv[:, 0] - x0) * dy - (jv[:, 1] - y0_) * dx) / L_
            put('pallu', jt, jv, c.get('pallu', c['sari']), 17, [.95 - dd, dd + .75, .34 - a2, jv[:, 1] - hip + .5], .85, .12)
        if c.get('jacket'):
            put('jacket', jt, jv, c['jacket'], 14, [.3 - a2, jv[:, 1] - hip + .25, np.maximum((rn - .8) * 2, neck - .95 - jv[:, 1])], .78, .2)
            # placket, buttons, welt pocket and handkerchief, laid on the front of the jacket
            T = np.array([(f[0], f[j], f[j+1]) for f, _, _ in jt for j in range(1, len(f) - 1)]); jn = normals(jv, T); fr = np.unique(T); fr = fr[(jn[fr, 2] > .2) & (ar[fr] < .3)]
            def on(x, y): d2 = (jv[fr, 0] - x) ** 2 + (jv[fr, 1] - y) ** 2; i = np.argsort(d2)[:6]; q = 1 / (d2[i] + 1e-3); q /= q.sum(); n = (jn[fr[i]] * q[:, None]).sum(0); return np.array([x, y, (jv[fr[i], 2] * q).sum()]), n / np.linalg.norm(n), (W_[fr[i]] * q[:, None]).sum(0)
            def strip(nm, pts, half, th, rgb):  # a ribbon through pts, half = half width vector
                P, Q, w, I = [], [], [], []
                for x, y in pts:
                    for sx, lift in ((-1, 0), (-.8, 1), (.8, 1), (1, 0)): a_, n_, w_ = on(x + half[0] * sx, y + half[1] * sx); P.append(a_ + n_ * (th * lift + .012)); Q.append(n_); w.append(w_)
                for i in range(len(pts) - 1):
                    for k in range(3): a_ = i * 4 + k; I += [(a_, a_ + 1, a_ + 5), (a_, a_ + 5, a_ + 4)] if half[0] else [(a_, a_ + 5, a_ + 1), (a_, a_ + 4, a_ + 5)]
                tri(nm, np.array(P), np.array(Q), np.array(w), np.array(I), rgb, 15, .8)
            y1, y0 = neck - 1.1, hip - .22; dark = tuple(.72 * k_ for k_ in c['jacket']); strip('placket', [(0, y) for y in np.linspace(y0, y1, 26)], (.13, 0), .03, c['jacket']); strip('seam', [(.15, y) for y in np.linspace(y0, y1, 26)], (.012, 0), .03, dark)
            P, Q, w, I = [], [], [], []; sp = [(np.sin(a) * np.cos(b_), np.sin(a) * np.sin(b_), np.cos(a)) for a in np.linspace(0, np.pi / 2, 5) for b_ in np.linspace(0, 2 * np.pi, 13)]
            for y in np.linspace(y1 - .15, y0 + .5, 6):
                a_, n_, w_ = on(0, y); k0 = len(P)
                for q in sp: P.append(a_ + np.array([q[0] * .075, q[1] * .075, .035 + q[2] * .035])); Q.append(np.array(q)); w.append(w_)
                for i in range(4):
                    for k in range(12): e_ = k0 + i * 13 + k; I += [(e_, e_ + 13, e_ + 1), (e_ + 1, e_ + 13, e_ + 14)]
            tri('buttons', np.array(P), np.array(Q), np.array(w), np.array(I), (70, 44, 24), 16, .35)
            py = neck - 2.55; strip('hanky', [(x, py + .17 + .1 * np.sin((x - .55) * 9)) for x in np.linspace(.6, .98, 9)], (0, .13), .02, (238, 236, 230)); strip('pocket', [(x, py + (x - .5) * .12) for x in np.linspace(.5, 1.1, 9)], (0, .075), .05, tuple(.9 * k_ for k_ in c['jacket']))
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
GLAM = {**{f'eyes/{s}-eye-{k}': w for s in 'lr' for k, w in (('scale-incr', .55), ('height2-incr', .35), ('corner2-up', .35), ('bag-decr', .5))}, **{f'cheek/{s}-cheek-bones-incr': .35 for s in 'lr'}, 'head/head-oval': .7, 'head/head-fat-decr': .35, 'head/head-age-decr': .4, 'chin/chin-width-decr': .5, 'chin/chin-height-decr': .25, 'chin/chin-prominent-decr': .2, 'nose/nose-scale-horiz-decr': .5, 'nose/nose-nostrils-width-decr': .4, 'nose/nose-volume-decr': .35, 'nose/nose-hump-decr': .3, 'mouth/mouth-angles-up': .55, 'mouth/mouth-upperlip-volume-incr': .4, 'mouth/mouth-lowerlip-volume-incr': .3, 'mouth/mouth-scale-horiz-decr': .15}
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
 spg1=dict(sex='male', age={'young': .8, 'old': .2}, eth=ind, muscle='maxmuscle', height=.3, skin=sk('male', 'young', .34), face={'head/head-square': .5, 'chin/chin-width-incr': .4},
   wear=[EY, LA, BR(7), H0('short04', rgb=(24, 21, 20)), H0('Moustache', rgb=(24, 21, 20)), C('male_elegantsuit01', suit=(24, 25, 30), tie=(34, 42, 74)), C('shoes03')]),
 spgx=dict(sex='male', age={'young': .8, 'old': .2}, eth=ind, muscle='maxmuscle', height=.3, vest=(30, 32, 38), skin=sk('male', 'young', .34), face={'head/head-square': .5, 'chin/chin-width-incr': .4},
   wear=[EY, LA, BR(7), H0('short04', rgb=(24, 21, 20)), H0('Moustache', rgb=(24, 21, 20)), C('male_elegantsuit01', suit=(24, 25, 30), tie=(34, 42, 74)), C('shoes03')]),
 spg2=dict(sex='male', age={'young': .6, 'old': .4}, eth=ind, muscle='maxmuscle', height=.22, skin=sk('male', 'middleage', .48), face={'head/head-oval': .5, 'nose/nose-hump-incr': .4},
   wear=[EY, LA, BR(3), H0('short04', rgb=(34, 29, 26)), C('male_elegantsuit01', suit=(30, 34, 44), tie=(112, 24, 30)), C('shoes03')]),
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
 pm=dict(sex='male', age={'old': .75, 'young': .25}, eth={'caucasian': .6, 'asian': .2, 'african': .2}, weight='averageweight', muscle='averagemuscle', height=.0, kurta=(236, 232, 222), jacket=(200, 128, 62), skin=sk('male', 'old', .14), face={'mouth/mouth-angles-up': .8, 'head/head-square': .2, 'head/head-fat-incr': .55, 'neck/neck-double-incr': .35, 'nose/nose-volume-incr': .3, 'nose/nose-width3-incr': .35, 'forehead/forehead-scale-vert-incr': .15, 'chin/chin-height-decr': .2, 'mouth/mouth-scale-horiz-decr': .1, **{f'eyes/{q}-eye-{n}': w for q in 'lr' for n, w in (('height2-decr', .3), ('bag-incr', .45))}, **{f'cheek/{q}-cheek-volume-incr': .5 for q in 'lr'}},
   wear=[EY, LA, dict(id='eyebrows/eyebrow012', flat=(178, 174, 168)), H0('short04', rgb=(232, 231, 228)), H0('Full_beard', rgb=(238, 237, 234)), H0('Moustache', rgb=(232, 231, 228)), C('shoes03')]),
 jfk=dict(sex='male', age={'young': .62, 'old': .38}, eth={'caucasian': 1}, height=.2, skin=sk('male', 'middleage', .0), face={'head/head-square': .45, 'head/head-fat-incr': .22, 'chin/chin-width-incr': .4, 'chin/chin-prominent-incr': .25, 'chin/chin-cleft-incr': .2, 'nose/nose-point-up': .15, 'nose/nose-scale-vert-incr': .15, 'nose/nose-width3-decr': .1, 'mouth/mouth-angles-up': .55, 'mouth/mouth-scale-horiz-incr': .3, 'eyebrows/eyebrows-trans-down': .35, 'forehead/forehead-scale-vert-incr': .2, **{f'cheek/{q}-cheek-bones-incr': .35 for q in 'lr'}, **{f'eyes/{q}-eye-{n}': w for q in 'lr' for n, w in (('height2-decr', .35), ('bag-incr', .3))}},
   wear=[dict(id='eyes/HighPolyEyes', tex='grey_eye.png') if os.path.exists(B + '/proxies/eyes/HighPolyEyes/textures/grey_eye.png') else dict(id='eyes/HighPolyEyes', tex='blue_eye.png'), LA, dict(id='eyebrows/eyebrow007', rgb=(96, 62, 38)), H0('short04', rgb=(104, 66, 38)), C('male_elegantsuit01', suit=(52, 60, 76), tie=(24, 34, 70)), C('shoes03')]),
 jackie=dict(sex='female', age={'young': .85, 'old': .15}, eth={'caucasian': 1}, height=.1, weight='minweight', skin=sk('female', 'young', .0), face={'head/head-square': .4, 'mouth/mouth-angles-up': .45, 'mouth/mouth-scale-horiz-incr': .2, **{f'eyes/{q}-eye-trans-out': .5 for q in 'lr'}, **{f'cheek/{q}-cheek-bones-incr': .4 for q in 'lr'}},
   wear=[EY, LA, dict(id='eyebrows/eyebrow010', rgb=(40, 28, 22)), H0('short02', rgb=(38, 26, 20)), C('female_elegantsuit01', flat=(214, 96, 138)), C('shoes03')]),
 oswald=dict(sex='male', age={'young': .9, 'old': .1}, eth={'caucasian': 1}, height=.0, weight='minweight', skin=sk('male', 'young', .0), face={'head/head-oval': .5, 'chin/chin-width-decr': .25, 'mouth/mouth-scale-horiz-decr': .2, 'mouth/mouth-angles-down': .3, 'forehead/forehead-scale-vert-incr': .5, 'eyebrows/eyebrows-trans-down': .2},
   wear=[EY, LA, dict(id='eyebrows/eyebrow001', rgb=(64, 44, 30)), H0('short04', rgb=(62, 42, 28)), C('male_casualsuit01', rgb=(40, 40, 46)), C('shoes03')]),
 ruby=dict(sex='male', age={'old': .5, 'young': .5}, eth={'caucasian': 1}, height=-.05, weight='maxweight', skin=sk('male', 'middleage', .05), face={'head/head-round': .4, 'nose/nose-volume-incr': .4},
   wear=[EY, LA, BR(7), H0('short02', rgb=(40, 30, 26)), C('male_elegantsuit01', suit=(40, 34, 32), tie=(70, 60, 54)), C('shoes03')]),
 tec=dict(sex='male', age={'old': .5, 'young': .5}, eth={'caucasian': 1}, height=.3, muscle='maxmuscle', skin=sk('male', 'middleage', .04), face={'head/head-square': .5},
   wear=[EY, LA, BR(3), H0('short04', rgb=(70, 50, 36)), C('male_elegantsuit01', suit=(168, 150, 118), tie=(50, 42, 38)), C('shoes03')]),
 man60=dict(sex='male', age={'old': .4, 'young': .6}, eth={'caucasian': .9, 'african': .1}, height=.1, skin=sk('male', 'middleage', .04), face={'head/head-oval': .4},
   wear=[EY, LA, BR(3), H0('short04', rgb=(92, 66, 44)), C('male_elegantsuit01', suit=(92, 84, 74), tie=(110, 30, 30)), C('shoes03')]),
 lady60=dict(sex='female', age={'young': .6, 'old': .4}, eth={'caucasian': 1}, skin=sk('female', 'young', .0), face={'mouth/mouth-angles-up': .4},
   wear=[EY, LA, BR(10), H0('Wig_bun_blonde', rgb=(120, 78, 46)), C('Coat', rgb=(170, 34, 40), amt=.85), C('shoes03')]),
 lady60b=dict(sex='female', age={'young': .5, 'old': .5}, eth={'caucasian': .8, 'african': .2}, weight='maxweight', skin=sk('female', 'middleage', .05), face={'mouth/mouth-angles-up': .4},
   wear=[EY, LA, BR(10), H0('Wig_bun_blonde', rgb=(170, 130, 78)), C('female_elegantsuit01', rgb=(84, 130, 170), amt=.9), C('shoes03')]),
 kid60=dict(sex='male', age={'child': 1}, eth={'caucasian': 1}, height=.35, skin=sk('male', 'young', .0), face={'mouth/mouth-angles-up': .6},
   wear=[EY, LA, BR(3), H0('short02', rgb=(150, 104, 58)), C('male_casualsuit06', tee=((186, 60, 44), (70, 84, 110))), C('shoes06')]),
 jaswant=dict(sex='male', age={'young': 1}, eth={'caucasian': .45, 'african': .15, 'asian': .4}, height=.05, skin=sk('male', 'young', .46), face={'head/head-oval': .3, 'mouth/mouth-angles-up': .15, 'chin/chin-width-incr': .2, **{f'cheek/{q}-cheek-bones-incr': .3 for q in 'lr'}},
   wear=[EY, LA, BR(1), H0('short04', **blk), C('male_casualsuit01', rgb=(98, 94, 64)), C('shoes03')]),
 garhwali=dict(sex='male', age={'young': .8, 'old': .2}, eth={'caucasian': .45, 'african': .2, 'asian': .35}, height=.0, skin=sk('male', 'middleage', .48), face={'head/head-square': .3},
   wear=[EY, LA, BR(7), H0('short04', **blk), H0('Moustache', **blk), C('male_casualsuit01', rgb=(94, 90, 62)), C('shoes03')]),
 pla=dict(sex='male', age={'young': .9, 'old': .1}, eth={'asian': 1}, height=.0, skin=(['young_asian_male'], [1]), face={'head/head-round': .3},
   wear=[EY, LA, BR(1), H0('short02', rgb=(150, 124, 84)), C('male_casualsuit01', rgb=(158, 136, 84)), C('shoes03', rgb=(70, 62, 40))]),
 manjhi=dict(sex='male', age={'young': .85, 'old': .15}, eth={'caucasian': .35, 'african': .4, 'asian': .25}, weight='minweight', height=-.1, open=1, dirt=.5, kurta=(186, 168, 130), low=(200, 188, 158), dhoti=1.5, sleeve=2.1, under=r'(upperarm|spine|clavicle|shoulder|breast|pelvis|upperleg|root)', skin=sk('male', 'middleage', .66), face={'head/head-oval': .5, 'nose/nose-volume-incr': .25, **{f'cheek/{q}-cheek-bones-incr': .5 for q in 'lr'}},
   wear=[EY, LA, BR(7), H0('short04', **blk), H0('Moustache', **blk)]),
 manjhi2=dict(sex='male', age={'young': .5, 'old': .5}, eth={'caucasian': .35, 'african': .4, 'asian': .25}, weight='minweight', height=-.1, open=1, dirt=.75, kurta=(170, 152, 114), low=(186, 172, 140), dhoti=1.6, sleeve=2.1, under=r'(upperarm|spine|clavicle|shoulder|breast|pelvis|upperleg|root)', skin=sk('male', 'middleage', .7), face={'head/head-oval': .5, 'nose/nose-volume-incr': .3, **{f'cheek/{q}-cheek-bones-incr': .6 for q in 'lr'}},
   wear=[EY, LA, BR(7), H0('short04', rgb=(74, 70, 66)), H0('Full_beard', rgb=(66, 62, 58)), H0('Moustache', rgb=(66, 62, 58))]),
 manjhi3=dict(sex='male', age={'young': .2, 'old': .8}, eth={'caucasian': .35, 'african': .4, 'asian': .25}, weight='minweight', height=-.1, open=1, dirt=.6, kurta=(184, 172, 144), low=(198, 188, 164), dhoti=1.6, sleeve=2.1, under=r'(upperarm|spine|clavicle|shoulder|breast|pelvis|upperleg|root)', skin=sk('male', 'old', .66), face={'head/head-oval': .5, 'nose/nose-volume-incr': .35, **{f'cheek/{q}-cheek-bones-incr': .6 for q in 'lr'}},
   wear=[EY, LA, dict(id='eyebrows/eyebrow012', flat=(168, 164, 158)), H0('short04', rgb=(206, 203, 198)), H0('Full_beard', rgb=(214, 211, 206)), H0('Moustache', rgb=(206, 203, 198))]),
 falguni=dict(sex='female', age={'young': 1}, eth={'caucasian': .45, 'african': .3, 'asian': .25}, weight='minweight', height=-.15, open=1, kurta=(188, 134, 40), sari=(168, 36, 46), pallu=(182, 42, 50), sleeve=3.1, under=r'(upperarm01|spine|clavicle|shoulder|breast|pelvis|upperleg|root)', skin=sk('female', 'young', .5), face={'mouth/mouth-angles-up': .2},
   wear=[EY, LA, BR(10), H0('Wig_bun_blonde', rgb=(26, 20, 18))]),
 gaon1=dict(sex='male', age={'old': .8, 'young': .2}, eth=ind, weight='averageweight', open=1, kurta=(206, 190, 150), low=(214, 206, 184), dhoti=1.2, sleeve=.5, skin=sk('male', 'old', .5), face={'head/head-round': .5},
   wear=[EY, LA, BR(7), H0('short04', rgb=(190, 188, 184)), H0('Moustache', rgb=(200, 198, 194))]),
 gaon2=dict(sex='male', age={'young': 1}, eth=ind, open=1, kurta=(62, 98, 132), low=(206, 196, 172), dhoti=1.0, sleeve=.5, skin=sk('male', 'young', .55), face={'head/head-oval': .4},
   wear=[EY, LA, BR(3), H0('short02', **blk), H0('Moustache', **blk)]),
 gaon3=dict(sex='female', age={'young': .5, 'old': .5}, eth=ind, open=1, kurta=(60, 96, 70), sari=(38, 120, 96), pallu=(44, 132, 104), sleeve=3.1, under=r'(upperarm01|spine|clavicle|shoulder|breast|pelvis|upperleg|root)', skin=sk('female', 'middleage', .45), face={'mouth/mouth-angles-up': .4},
   wear=[EY, LA, BR(10), H0('Wig_bun_blonde', rgb=(40, 34, 32))]),
 eng1=dict(sex='male', age={'young': .7, 'old': .3}, eth={'caucasian': 1}, height=.0, skin=sk('male', 'middleage', .0), face={'head/head-square': .4, 'chin/chin-width-incr': .3},
   wear=[EY, LA, BR(7), H0('short04', rgb=(62, 44, 32)), H0('Moustache', rgb=(62, 44, 32)), C('male_worksuit01', tint=(.17, .18, .21)), C('shoes03')]),
 eng2=dict(sex='male', age={'old': .75, 'young': .25}, eth={'caucasian': 1}, height=.0, skin=sk('male', 'old', .0), face={'head/head-square': .3},
   wear=[EY, LA, BR(7), H0('short04', rgb=(150, 146, 140)), H0('Full_beard', rgb=(156, 152, 146)), H0('Moustache', rgb=(156, 152, 146)), C('male_elegantsuit01', suit=(22, 26, 38), tie=(20, 20, 24)), C('shoes03')]),
 eng3=dict(sex='male', age={'young': .95, 'old': .05}, eth={'caucasian': 1}, height=.0, skin=sk('male', 'young', .0), face={'head/head-oval': .4},
   wear=[EY, LA, BR(7), H0('short04', rgb=(96, 62, 36)), C('male_casualsuit01', rgb=(132, 122, 104)), C('shoes03')]),
 band1=dict(sex='male', age={'young': .8, 'old': .2}, eth={'caucasian': 1}, height=.0, skin=sk('male', 'middleage', .0), face={'head/head-oval': .5, 'mouth/mouth-angles-up': .1},
   wear=[EY, LA, BR(7), H0('short04', rgb=(44, 32, 26)), C('male_elegantsuit01', suit=(20, 20, 25), tie=(226, 224, 218)), C('shoes03')]),
 band2=dict(sex='male', age={'young': .55, 'old': .45}, eth={'caucasian': 1}, height=.0, skin=sk('male', 'middleage', .0), face={'head/head-round': .4},
   wear=[EY, LA, BR(7), H0('short04', rgb=(70, 48, 32)), H0('Moustache', rgb=(70, 48, 32)), C('male_elegantsuit01', suit=(20, 20, 25), tie=(226, 224, 218)), C('shoes03')]),
 band3=dict(sex='male', age={'young': 1}, eth={'caucasian': 1}, height=.0, skin=sk('male', 'young', .0), face={'head/head-oval': .2, 'chin/chin-width-decr': .2},
   wear=[EY, LA, BR(7), H0('short02', rgb=(120, 82, 48)), C('male_elegantsuit01', suit=(20, 20, 25), tie=(226, 224, 218)), C('shoes03')]),
 gent1=dict(sex='male', age={'old': .5, 'young': .5}, eth={'caucasian': 1}, height=.0, skin=sk('male', 'middleage', .0), face={'head/head-square': .3},
   wear=[EY, LA, BR(7), H0('short04', rgb=(58, 42, 32)), H0('Moustache', rgb=(58, 42, 32)), C('male_elegantsuit01', suit=(62, 56, 52), tie=(60, 26, 30)), C('shoes03')]),
 gent2=dict(sex='male', age={'young': .7, 'old': .3}, eth={'caucasian': 1}, height=.0, skin=sk('male', 'middleage', .0), face={'head/head-oval': .4},
   wear=[EY, LA, BR(7), H0('short04', rgb=(86, 60, 40)), C('male_elegantsuit01', suit=(44, 48, 58), tie=(40, 44, 60)), C('shoes03')]),
 seaman=dict(sex='male', age={'young': .8, 'old': .2}, eth={'caucasian': 1}, height=.0, skin=sk('male', 'middleage', .0), face={'head/head-square': .3},
   wear=[EY, LA, BR(7), H0('short04', rgb=(74, 54, 38)), H0('Moustache', rgb=(74, 54, 38)), C('male_casualsuit01', rgb=(28, 34, 56)), C('shoes03')]),
 dame1=dict(sex='female', age={'young': .8, 'old': .2}, eth={'caucasian': 1}, height=-0.1, kurta=(44, 70, 104), sari=(38, 60, 92), sleeve=.2, dirt=.0, under=r'(upperarm|lowerarm0[12]|spine|clavicle|shoulder|breast|pelvis|upperleg|root)', skin=sk('female', 'young', .0), face={'mouth/mouth-angles-down': .15},
   wear=[EY, LA, BR(10), H0('Wig_bun_blonde', rgb=(92, 58, 34)), C('shoes03')]),
 dame2=dict(sex='female', age={'young': .5, 'old': .5}, eth={'caucasian': 1}, height=-0.1, kurta=(112, 40, 52), sari=(84, 30, 42), sleeve=.2, dirt=.0, under=r'(upperarm|lowerarm0[12]|spine|clavicle|shoulder|breast|pelvis|upperleg|root)', skin=sk('female', 'middleage', .0), face={'mouth/mouth-angles-down': .15},
   wear=[EY, LA, BR(10), H0('Wig_bun_blonde', rgb=(58, 40, 30)), C('shoes03')]),
 dame3=dict(sex='female', age={'young': 1}, eth={'caucasian': 1}, height=-0.1, kurta=(186, 172, 140), sari=(150, 134, 104), sleeve=.2, dirt=.0, under=r'(upperarm|lowerarm0[12]|spine|clavicle|shoulder|breast|pelvis|upperleg|root)', skin=sk('female', 'young', .0), face={'mouth/mouth-angles-down': .15},
   wear=[EY, LA, BR(10), H0('Wig_bun_blonde', rgb=(168, 122, 66)), C('shoes03')]),
 kid1=dict(sex='female', age={'child': 1}, eth={'caucasian': 1}, height=0.3, kurta=(212, 206, 192), sari=(206, 200, 186), sleeve=.2, dirt=.0, under=r'(upperarm|lowerarm0[12]|spine|clavicle|shoulder|breast|pelvis|upperleg|root)', skin=sk('female', 'young', .0), face={'mouth/mouth-angles-down': .15},
   wear=[EY, LA, BR(10), H0('long01', rgb=(150, 96, 50)), C('shoes03')]),
 kid2=dict(sex='male', age={'child': 1}, eth={'caucasian': 1}, height=.35, skin=sk('male', 'young', .0), face={'mouth/mouth-angles-down': .1},
   wear=[EY, LA, BR(3), H0('short02', rgb=(110, 74, 44)), C('male_casualsuit01', rgb=(92, 78, 62)), C('shoes03')]),
 neerja=dict(sex='female', age={'young': 1}, eth=ind, height=.1, skin=sk('female', 'young', .17), face=GLAM,
   wear=[EY, LA, dict(id='eyebrows/eyebrow001', rgb=(46, 30, 26)), H0('long01', rgb=(44, 30, 26)), C('female_elegantsuit01', rgb=(28, 42, 82), amt=.85), C('shoes03', rgb=(24, 28, 44))]),
 bismil=dict(sex='male', age={'young': 1}, eth=ind, height=0.05, open=1, dirt=.18, kurta=(226, 214, 186), low=(232, 226, 208), dhoti=1.0, sleeve=0.35, skin=sk('male', 'young', 0.3), face={'head/head-square': .35, 'head/head-fat-incr': .25, 'chin/chin-width-incr': .25, 'mouth/mouth-angles-up': .15},
   wear=[EY, LA, BR(7), H0('short04', **blk), H0('Moustache', **blk), C('shoes04')]),
 ashfaq=dict(sex='male', age={'young': 1}, eth={'caucasian': .6, 'african': .1, 'asian': .3}, height=0.12, muscle='maxmuscle', open=1, dirt=.18, kurta=(74, 88, 112), low=(206, 200, 184), dhoti=1.0, sleeve=0.35, skin=sk('male', 'young', 0.14), face={'head/head-oval': .5, 'head/head-rectangular': .3, 'chin/chin-prominent-incr': .25, 'nose/nose-scale-vert-incr': .25, 'mouth/mouth-angles-up': .25},
   wear=[EY, LA, BR(1), H0('short02', **blk), H0('Moustache', **blk), C('shoes04')]),
 azad=dict(sex='male', age={'young': 1}, eth=ind, height=-0.02, muscle='maxmuscle', open=1, dirt=.18, kurta=(168, 92, 44), low=(228, 220, 200), dhoti=1.0, sleeve=0.35, skin=sk('male', 'young', 0.36), face={'head/head-round': .35, 'head/head-fat-incr': .25, 'neck/neck-scale-horiz-incr': .3, 'chin/chin-width-incr': .3, 'mouth/mouth-angles-up': .2},
   wear=[EY, LA, BR(7), H0('short04', **blk), H0('Moustache', **blk), C('shoes04')]),
 lahiri=dict(sex='male', age={'young': 1}, eth=ind, height=-0.05, weight='minweight', open=1, dirt=.18, kurta=(236, 230, 214), low=(238, 234, 222), dhoti=1.0, sleeve=0.35, skin=sk('male', 'young', 0.28), face={'head/head-oval': .7, 'chin/chin-width-decr': .3},
   wear=[EY, LA, BR(3), H0('short02', **blk), C('shoes04')]),
 kr1=dict(sex='male', age={'young': 1}, eth=ind, height=0.05, open=1, dirt=.18, kurta=(108, 84, 60), low=(204, 194, 168), dhoti=1.0, sleeve=0.35, skin=sk('male', 'young', 0.45), face={'head/head-square': .4},
   wear=[EY, LA, BR(8), H0('short04', **blk), C('shoes04')]),
 kr2=dict(sex='male', age={'young': 1}, eth=ind, height=-0.1, open=1, dirt=.18, kurta=(70, 92, 70), low=(214, 206, 184), dhoti=1.0, sleeve=0.35, skin=sk('male', 'young', 0.5), face={'head/head-round': .5},
   wear=[EY, LA, BR(1), H0('short02', **blk), H0('Moustache', **blk), C('shoes04')]),
 kr3=dict(sex='male', age={'young': 1}, eth=ind, height=0.1, open=1, dirt=.18, kurta=(120, 46, 42), low=(210, 202, 182), dhoti=1.0, sleeve=0.35, skin=sk('male', 'young', 0.32), face={'head/head-oval': .4, 'nose/nose-volume-incr': .3},
   wear=[EY, LA, BR(3), H0('short04', **blk), C('shoes04')]),
 kr4=dict(sex='male', age={'young': 1}, eth=ind, height=0.05, open=1, dirt=.18, kurta=(150, 140, 118), low=(196, 188, 164), dhoti=1.0, sleeve=0.35, skin=sk('male', 'young', 0.42), face={'head/head-rectangular': .4},
   wear=[EY, LA, BR(7), H0('short02', **blk), H0('Full_beard', **blk), H0('Moustache', **blk), C('shoes04')]),
 gora=dict(sex='male', age={'young': .4, 'old': .6}, eth={'caucasian': 1}, height=.12, skin=sk('male', 'middleage', .0), face={'head/head-square': .4, 'chin/chin-width-incr': .2, 'mouth/mouth-angles-down': .4},
   wear=[EY, LA, BR(7), H0('short04', rgb=(120, 78, 44)), H0('Moustache', rgb=(128, 82, 46)), C('male_casualsuit01', rgb=(158, 134, 90)), C('shoes03')]),
 sipahi=dict(sex='male', age={'young': .8, 'old': .2}, eth=ind, height=.1, skin=sk('male', 'middleage', .45), face={'head/head-square': .3},
   wear=[EY, LA, BR(8), H0('short04', **blk), H0('Moustache', **blk), C('male_casualsuit01', rgb=(150, 126, 82)), C('shoes03')]),
 rguard=dict(sex='male', age={'young': .4, 'old': .6}, eth=ind, height=.0, skin=sk('male', 'middleage', .36), face={'head/head-round': .4},
   wear=[EY, LA, BR(7), H0('short04', rgb=(70, 66, 62)), H0('Moustache', rgb=(70, 66, 62)), C('male_casualsuit01', rgb=(34, 40, 62)), C('shoes03')]),
 crew2=dict(sex='female', age={'young': 1}, eth=ind, height=.05, skin=sk('female', 'young', .24), face={'mouth/mouth-angles-up': .3, 'head/head-round': .3},
   wear=[EY, LA, BR(10), H0('ponytail01', **blk), C('female_elegantsuit01', rgb=(28, 42, 82), amt=.85), C('shoes03', rgb=(24, 28, 44))]),
 hj1=dict(sex='male', age={'young': .75, 'old': .25}, eth={'caucasian': .8, 'african': .2}, height=.15, skin=sk('male', 'middleage', .18), face={'head/head-square': .4, 'nose/nose-hump-incr': .4, 'mouth/mouth-angles-down': .5},
   wear=[EY, LA, BR(7), H0('short02', rgb=(28, 24, 22)), H0('Moustache', rgb=(28, 24, 22)), C('male_casualsuit01', guard=((122, 140, 164), (74, 72, 62))), C('shoes03')]),
 hj2=dict(sex='male', age={'young': 1}, eth={'caucasian': .75, 'african': .25}, height=.0, skin=sk('male', 'young', .22), face={'head/head-oval': .5, 'mouth/mouth-angles-down': .5},
   wear=[EY, LA, BR(7), H0('short01', rgb=(26, 22, 20)), H0('Full_beard', rgb=(34, 28, 26)), C('male_casualsuit01', guard=((122, 140, 164), (74, 72, 62))), C('shoes03')]),
 hj3=dict(sex='male', age={'young': .6, 'old': .4}, eth={'caucasian': .8, 'african': .2}, height=-.1, weight='maxweight', skin=sk('male', 'middleage', .2), face={'head/head-round': .5, 'mouth/mouth-angles-down': .6},
   wear=[EY, LA, BR(7), H0('short01', rgb=(28, 24, 22)), C('male_casualsuit01', guard=((122, 140, 164), (74, 72, 62))), C('shoes03')]),
 nk1=dict(sex='female', age={'child': 1}, eth=ind, height=.25, skin=sk('female', 'young', .2), face={'mouth/mouth-angles-down': .3},
   wear=[EY, LA, BR(10), H0('ponytail01', **blk), C('female_casualsuit01', rgb=(214, 92, 118), amt=.5), C('shoes05')]),
 nk2=dict(sex='male', age={'child': 1}, eth=ind, height=.3, skin=sk('male', 'young', .25), face={'mouth/mouth-angles-down': .2},
   wear=[EY, LA, BR(3), H0('short02', **blk), C('male_casualsuit04', tee=((206, 168, 54), (70, 84, 120))), C('shoes06')]),
 nk3=dict(sex='male', age={'child': 1}, eth={'caucasian': 1}, height=.15, skin=sk('male', 'young', .0), face={'mouth/mouth-angles-down': .2, 'head/head-round': .5},
   wear=[EY, LA, BR(3), H0('short03', rgb=(150, 108, 62)), C('male_casualsuit04', tee=((60, 128, 120), (96, 82, 66))), C('shoes06')]),
 officer=dict(sex='male', age={'young': .6, 'old': .4}, eth={'caucasian': 1}, height=.2, muscle='maxmuscle', skin=sk('male', 'middleage', .05),
   wear=[EY, LA, BR(7), H0('short02', rgb=(74, 54, 40)), C('male_casualsuit01', rgb=(34, 44, 78)), C('shoes03')]),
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
