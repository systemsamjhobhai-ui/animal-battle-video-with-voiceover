"""Synthesised sound effects for the Earth-stops film, mixed under the voice.
usage: python3 sfx.py voice.mp3 mix.wav [sfx-only.wav]   (needs numpy, ffmpeg)
The voice samples are not altered; effects dip while it speaks."""
import sys, subprocess, wave, numpy as np
SR = 48000; END = 37.0; N = int(SR * END); rng = np.random.default_rng(5)
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', sys.argv[1], '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
v = np.frombuffer(raw, np.float32).astype(float); v = np.pad(v, (0, max(0, N - len(v))))[:N]
out = np.zeros((N, 2))
T = lambda d: np.arange(int(d * SR)) / SR
def band(x, lo, hi):
    """band-pass with soft edges, done in the frequency domain"""
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR) + 1e-9
    return np.fft.irfft(X / np.sqrt(1 + (lo / f) ** 4) / np.sqrt(1 + (f / hi) ** 4), len(x))
def noise(d, lo, hi):
    x = band(rng.standard_normal(int(d * SR)), lo, hi); return x / (x.std() + 1e-9) * .25
def env(d, a, r):
    t = T(d); return np.minimum(1, t / max(a, 1e-4)) * np.minimum(1, (d - t) / max(r, 1e-4))
def put(x, t, g=1., pan=0., wide=0.):
    i = int(t * SR); x = x * g
    if i < 0: x = x[-i:]; i = 0
    x = x[:N - i]; l = x * np.cos((pan + 1) * np.pi / 4) * 1.41; r = x * np.sin((pan + 1) * np.pi / 4) * 1.41
    if wide: k = int(wide * SR); r = np.concatenate([np.zeros(k), r])[:len(l)]
    out[i:i + len(l), 0] += l; out[i:i + len(r), 1] += r
def whoosh(d, peak=.6, lo=250, hi=3500):
    """noise whose colour rises to `peak` then falls"""
    t = T(d) / d; e = np.where(t < peak, (t / peak) ** 2.4, ((1 - t) / (1 - peak)) ** 1.6); k = np.clip(e, 0, 1)
    return noise(d, lo, lo * 4) * e * (1 - k * .5) + noise(d, lo * 3, hi) * e * k
def boom(d=1.6, f0=95, f1=32, grit=.5):
    t = T(d); f = f1 + (f0 - f1) * np.exp(-t * 9); s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 3.2)
    s2 = np.sin(2 * np.pi * np.cumsum(f * 2.02) / SR) * np.exp(-t * 6) * .45
    return np.tanh((s + s2) * 1.6) * .6 + noise(d, 60, 900) * np.exp(-t * 4.5) * grit * 2 + noise(d, 900, 7000) * np.exp(-t * 26) * grit * 1.4
def blast(d=1.9): t = T(d); return boom(d, 80, 28, .8) + noise(d, 80, 1600) * np.exp(-t * 2.6) * (1 + .5 * np.sin(t * 47) * np.exp(-t * 3)) * .9
def shatter(d=1.1, n=46):
    x = noise(d, 2500, 11000) * np.exp(-T(d) * 15) * .8
    for _ in range(n):
        q = rng.random() ** 1.8 * d * .8; L = rng.uniform(.04, .18); t = T(L); f = rng.uniform(2300, 8200); i = int(q * SR); g = np.sin(2 * np.pi * f * t) * np.exp(-t * 40) * rng.uniform(.03, .13); x[i:i + len(g)] += g[:len(x) - i]
    return x
def rubble(d, n, lo=120, hi=1500):
    x = np.zeros(int(d * SR))
    for _ in range(n):
        L = rng.uniform(.03, .14); g = noise(L, lo * rng.uniform(.8, 2), hi * rng.uniform(.5, 1.5)) * np.exp(-T(L) * 34) * rng.uniform(.3, 1.2); i = int(rng.random() * (len(x) - len(g))); x[i:i + len(g)] += g
    return x
def thunder(d=2.2): t = T(d); return noise(d, 1200, 8000) * np.exp(-t * 20) * 1.1 + noise(d, 40, 420) * np.exp(-t * 1.8) * (.6 + .4 * np.sin(t * 19 + np.sin(t * 7) * 3)) * 1.5
def clank(f, d=.5): t = T(d); return sum(np.sin(2 * np.pi * f * m * t) * np.exp(-t * k) * a for m, k, a in [(1, 8, .3), (2.76, 12, .2), (5.4, 18, .13), (8.9, 30, .08)]) + noise(d, 800, 6000) * np.exp(-t * 60) * .6
def gust(d, lo=180, hi=1100, rate=1.7): t = T(d); return noise(d, lo, hi) * (.62 + .38 * np.sin(2 * np.pi * rate * t + 1.5 * np.sin(t * 2.3)))
def howl(d, f=430): t = T(d); ff = f * (1 + .16 * np.sin(2 * np.pi * .8 * t) + .05 * np.sin(2 * np.pi * 2.3 * t)); return (np.sin(2 * np.pi * np.cumsum(ff) / SR) + .5 * np.sin(2 * np.pi * np.cumsum(ff * 1.5) / SR)) * .07 + noise(d, 300, 900) * .25
def water(d): t = T(d); return noise(d, 50, 380) * 1.2 + noise(d, 380, 2600) * (.55 + .18 * np.sin(2 * np.pi * 1.3 * t)) + noise(d, 2600, 9000) * .3
def riser(d, f0=70, f1=330): t = T(d) / d; return np.sin(2 * np.pi * np.cumsum(f0 * (f1 / f0) ** t) / SR) * t ** 2 * .3 + noise(d, 400, 4000) * t ** 3 * .6
def hum(d, f=46): t = T(d); return (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 1.5 * t + np.sin(t * 3))) * .3
def tick(hi=True): t = T(.09); return (np.sin(2 * np.pi * (2300 if hi else 1750) * t) * np.exp(-t * 90) + noise(.09, 1500, 9000) * np.exp(-t * 160) * 2) * .7
def bell(d=.9): t = T(d); return sum(np.sin(2 * np.pi * f * t) for f in (1480, 2210, 3390)) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 21 * t))) * np.exp(-t * 2.4) * .13

# 0 halt / jolt
put(hum(1.3) * env(1.3, .05, .02), 0, .7); put(whoosh(1.24, .97, 200, 3000), 0, .8); put(boom(2.0, 120, 30), 1.24, 1.1)
put(blast(1.5), 1.73, .8); put(shatter(1.2, 70), 1.78, .8, .2, .011); put(whoosh(1.2, .35), 1.75, 1.0); put(rubble(1.1, 40), 1.85, .6)
# rush / roofs / hay
put(gust(1.95, 350, 2600, 3) * env(1.95, .15, .3), 2.9, 1.0, 0, .013); put(whoosh(.6, .5), 3.15, .9, -.7); put(whoosh(.6, .5), 3.6, .9, .7); put(clank(310), 3.3, .5, -.5); put(whoosh(1.15, .85, 300, 4200), 4.02, 1.0)
t = T(.5); put(np.sin(2 * np.pi * np.cumsum(150 * np.exp(-t * 7) + 48) / SR) * np.exp(-t * 8) * .9 + noise(.5, 300, 5000) * np.exp(-t * 11) * 1.3, 5.16, 1.0); put(noise(.8, 2500, 9000) * np.exp(-T(.8) * 4) * rng.uniform(.2, 1, int(.8 * SR)), 5.2, .5)
# spin / speed / ride
put(hum(3.9) * env(3.9, .2, .4), 5.9, .55); put(gust(1.5, 200, 1200, .9) * env(1.5, .2, .2), 5.9, .6); put(riser(1.15), 7.4, .8)
for i in range(12): put(tick(False), 7.5 + 1.0 * (i / 12) ** .8, .22)
put(boom(1.1, 110, 42, .35), 8.55, .8); put(gust(2.6, 200, 1000, 1.1) * env(2.6, .2, .05), 9.77, .6); put(riser(1.3, 60, 210), 11.05, .6)
# stop / ghosts / side
put(boom(1.7, 125, 32), 12.36, 1.1); put(whoosh(.9, .3), 12.4, 1.0, -.4)
for i in range(4): put(whoosh(.35, .5, 500, 5000), 13.3 + i * .26, .55, .6 - i * .4)
put(gust(1.75, 350, 2800, 3.2) * env(1.75, .15, .2), 14.6, 1.0, 0, .013); put(whoosh(.5, .5), 14.95, .8, .7); put(whoosh(.5, .5), 15.6, .8, -.6)
# disaster bed 16.3 -> 24.9
put(noise(8.7, 45, 160) * env(8.7, .5, .6), 16.3, .5, 0, .017); put(gust(8.6, 180, 900, .7) * env(8.6, .6, .7), 16.3, .6, 0, .019)
put(thunder(), 16.65, .65, .5); put(blast(), 16.92, .75, -.5)
put(thunder(), 17.9, .7, .3); put(rubble(1.6, 110, 90, 1300), 17.7, 1.1); put(blast(), 18.2, .85, -.6); put(blast(), 18.6, .85, .6); put(thunder(1.7), 18.9, .6, -.3); put(shatter(1.2, 60), 18.05, .55, .4, .012)
put(blast(), 19.4, 1.0, -.3); put(blast(), 19.72, .95, .3); put(blast(), 20.04, .9, -.2); put(shatter(1.3, 120), 19.45, .85, 0, .012); put(rubble(1.3, 120, 130, 1800), 19.35, 1.0)
put(blast(), 20.62, .9, -.5); put(blast(), 21.0, .95, .5); [put(clank(f, .7), q, .7, p) for f, q, p in ((190, 20.75, -.4), (260, 20.98, .3), (150, 21.25, .1), (330, 21.42, -.5))]; put(whoosh(.8, .6, 150, 2500), 20.8, 1.0); put(thunder(1.8), 21.3, .7)
put(howl(1.6) * env(1.6, .15, .3), 21.6, 1.1); put(gust(1.6, 500, 3500, 3.4) * env(1.6, .1, .25), 21.6, .85, 0, .013); put(thunder(1.8), 22.15, .75, .3)
put(howl(2.0, 300) * env(2.0, .2, .5), 23.0, .9); [put(thunder(1.6), 23 + q, .55, p) for q, p in ((.5, -.5), (.95, .5), (1.5, 0))]
# sea
put(water(2.1) * env(2.1, .5, .1) * .5, 24.9, .55, 0, .017); put(riser(1.9, 38, 74), 25.0, .7)
put(water(6.1) * env(6.1, .25, .25) * (.75 + .25 * T(6.1) / 6.1), 26.9, 1.0, 0, .019); put(noise(6.1, 45, 140) * env(6.1, .3, .3), 26.9, .5)
put(boom(1.8, 70, 28), 26.95, .8); put(whoosh(1.2, .5, 120, 2200), 27.9, .8, .4); put(boom(1.8, 75, 28), 29.2, .85); put(whoosh(1.3, .55, 120, 2400), 30.1, .8, -.3); put(boom(2, 80, 26), 31.05, .9); [put(clank(f, .6), q, .5, p) for f, q, p in ((210, 31.5, -.5), (170, 31.9, .5), (280, 32.3, -.2))]; put(rubble(1.5, 80), 31.3, .8)
# the block comes down: windows burst, the frame gives way, rooms hit the street
put(shatter(1.0, 70), 31.2, .5, -.2); put(blast(1.6), 31.62, .55, -.15); put(rubble(1.5, 60), 31.7, .7); put(boom(1.6, 64, 26), 32.1, .7, .2); put(shatter(.7, 40), 32.2, .3, .4); put(rubble(1.0, 44), 32.35, .6, .1)
# clock
put(noise(1.5, 30, 140) * env(1.5, .02, .05), 32.97, .8); put(blast(1.3), 33.27, .4, -.5); put(blast(1.0), 33.82, .4, .5)
for i in range(5): put(tick(i % 2 == 0), 33.05 + i * .27, 1.0); put(boom(.25, 70, 45, .1), 33.05 + i * .27, .35)
put(bell(.4), 34.1, .5)
# ruin
put(boom(2.4, 100, 26), 34.6, 1.1); put(whoosh(1.5, .25, 150, 2500), 34.52, .9); put(hum(2.3, 41) * env(2.3, .2, 1.2), 34.65, .8); put(gust(2.3, 150, 700, .6) * env(2.3, .3, 1.3), 34.65, .55, 0, .019)

# ---- people and street: voices, feet, horns, sirens, brakes, bending metal ----
def echo(x, far=.5, d=.9):
    """street echo; far 0..1 also dulls the sound"""
    k = int(d * SR); ir = rng.standard_normal(k) * np.exp(-np.arange(k) / SR * 6.5); ir = band(ir, 200, 3200); ir /= np.sqrt((ir ** 2).sum()); n = len(x) + k
    w = np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(ir, n), n); y = np.pad(x, (0, k)) * (1 - far * .7) + w * far * .8; return band(y, 120, 6500 - 3600 * far)
def scream(d=1., f0=620, kind='f', fall=.75, sd=0):
    """open-mouth shout: rough glottal pulse through the formants of AAH"""
    r = np.random.default_rng(sd + 90); t = T(d); u = t / d; wob = np.cumsum(r.standard_normal(len(t))) / SR; wob = band(r.standard_normal(len(t)), 3, 14); wob /= wob.std() + 1e-9
    f = f0 * (.8 + .32 * np.minimum(1, u / .16)) * (1 - (1 - fall) * np.clip((u - .55) / .45, 0, 1) ** 1.5) * (1 + .018 * np.sin(2 * np.pi * 6.3 * t + sd) + .012 * wob)
    ph = np.cumsum(f) / SR; src = sum(np.sin(2 * np.pi * k * ph) / k ** .75 for k in range(1, 14)) * (1 + .3 * np.sin(np.pi * ph * 2 * .5)) + r.standard_normal(len(t)) * .5
    F = [(980, 130, 1), (1550, 180, .8), (3000, 300, .55), (4100, 400, .25)] if kind == 'f' else [(820, 110, 1), (1250, 140, .75), (2650, 250, .45), (3500, 350, .2)]
    X = np.fft.rfft(src); q = np.fft.rfftfreq(len(src), 1 / SR); H = sum(g * np.exp(-((q - c) / (b * 1.6)) ** 2) for c, b, g in F) + .05; y = np.tanh(np.fft.irfft(X * H, len(src)) * .9)
    return y / (y.std() + 1e-9) * .2 * np.minimum(1, t / .05) * np.minimum(1, (d - t) / (.3 * d))
def crowd(d, n, sd=0):
    """many far voices at once"""
    r = np.random.default_rng(sd); x = np.zeros(int((d + 1) * SR))
    for i in range(n):
        L = r.uniform(.45, 1.1); m = r.random() < .5; y = scream(L, r.uniform(250, 400) if m else r.uniform(480, 760), 'm' if m else 'f', r.uniform(.6, .9), sd * 50 + i) * r.uniform(.3, 1); q = int(r.uniform(0, max(.05, d - L)) * SR); x[q:q + len(y)] += y
    x = echo(x, .8); return x[:int(d * SR)] / (x.std() + 1e-9) * .16 * env(d, .12, .3)
def feet(d, n=3, sd=0):
    r = np.random.default_rng(sd); x = np.zeros(int((d + .2) * SR))
    for j in range(n):
        q = r.uniform(0, .2)
        while q < d: L = .09; y = (noise(L, 90, 700) * 1.3 + noise(L, 1200, 5000) * .5) * np.exp(-T(L) * 55) * r.uniform(.5, 1); i = int(q * SR); x[i:i + len(y)] += y; q += .215 * r.uniform(.93, 1.07)
    return x[:int(d * SR)]
def horn(d=.5, f=(415, 520)): t = T(d); return np.tanh(sum(np.sin(2 * np.pi * g * k * t) / k for g in f for k in (1, 2, 3, 4, 5)) * .8) * .2 * env(d, .012, .05)
def siren(d, lo=620, hi=1250, rate=.9): t = T(d); f = lo + (hi - lo) * (.5 - .5 * np.cos(2 * np.pi * rate * t)); p_ = 2 * np.pi * np.cumsum(f) / SR; return np.tanh(np.sin(p_) * 1.6 + .3 * np.sin(2 * p_)) * .18 * env(d, .1, .25)
def skid(d=.7): t = T(d); w_ = band(rng.standard_normal(len(t)), 5, 60); w_ /= w_.std(); f = 1150 * (1 - .22 * t / d) * (1 + .02 * w_); p_ = 2 * np.pi * np.cumsum(f) / SR; return (np.sin(p_) + .6 * np.sin(1.51 * p_) + .3 * np.sin(2.3 * p_)) * .11 * env(d, .05, .2) + noise(d, 900, 5000) * .35 * env(d, .05, .2)
def groan(d=1.1, f=92): t = T(d); w_ = band(rng.standard_normal(len(t)), 1, 9); w_ /= w_.std(); p_ = 2 * np.pi * np.cumsum(f * (1 + .16 * w_)) / SR; return np.tanh(sum(np.sin(p_ * k) / k ** .6 for k in (1, 2.02, 3.1, 4.7, 7.3, 11.2)) * 1.2) * .28 * env(d, .15, .35)
def crunch(d=.7): return (clank(140, d) + clank(233, d) * .8 + noise(d, 200, 4500) * np.exp(-T(d) * 9) * 1.5 + rubble(d, 26, 600, 5000)) * .8
def splash(d=1.1): t = T(d); return noise(d, 300, 7500) * np.minimum(1, t / .05) * np.exp(-t * 4) * 1.3 + rubble(d, 40, 1200, 7000) * .5
def zap(d=.4): t = T(d); return np.sign(np.sin(2 * np.pi * 100 * t)) * noise(d, 1500, 9000) * (rng.random(len(t) // 960 + 1).repeat(960)[:len(t)] > .35) * np.exp(-t * 3) * 1.2
def thud(): t = T(.35); return np.sin(2 * np.pi * np.cumsum(60 + 90 * np.exp(-t * 30)) / SR) * np.exp(-t * 13) * .9 + noise(.35, 200, 2200) * np.exp(-t * 30)
ahh = lambda t0, f, d, pan, g=.6, k='f', far=.35, sd=0: put(echo(scream(d, f, k, sd=sd), far), t0, g, pan)
# everybody is thrown: shouts pass the camera
put(horn(.35), 1.5, .5, -.6); put(skid(.5), 1.45, .5, .5); ahh(1.8, 330, 1.0, 0, .7, 'm', .25, 1); ahh(1.92, 640, .9, -.5, .55, 'f', .35, 2); ahh(2.1, 560, .8, .5, .45, 'f', .45, 3); put(crunch(.6), 2.05, .6, -.5)
put(crowd(1.6, 9, 1), 3.0, .45); ahh(4.2, 350, .6, .2, .5, 'm', .4, 4); put(thud(), 5.18, .9)
ahh(12.45, 340, .9, .1, .5, 'm', .4, 5); ahh(12.55, 620, .8, -.4, .4, 'f', .5, 6); put(crowd(1.5, 7, 2), 14.65, .35)
# close-up, then the road splits
ahh(16.45, 690, 1.15, 0, .85, 'f', .15, 7); put(feet(1.5, 4, 1), 17.7, .6); put(groan(1.2, 60), 17.75, .6); put(thud(), 18.25, .8, -.3); ahh(18.0, 360, .7, -.4, .5, 'm', .35, 8); put(crowd(1.5, 9, 3), 17.75, .4)
put(groan(1.1, 78), 19.35, .8, -.2); put(shatter(.9, 50), 19.9, .5, .5); put(crowd(1.1, 8, 4), 19.35, .35)
# cars in the air
put(horn(.9, (370, 466)), 20.55, .5, -.3); put(horn(.5, (311, 392)), 21.05, .5, .5); put(siren(1.1, rate=1.6), 20.5, .5, .2); put(crunch(.7), 20.95, .9, .3); put(crunch(.6), 21.35, .7, -.4); put(skid(.5), 20.5, .4, -.5)
ahh(21.75, 350, .9, .1, .65, 'm', .35, 9); put(zap(.5), 21.75, .5, .4); put(zap(.4), 22.45, .45, .4); put(groan(1.0, 130), 21.9, .45, .3)
# the sea comes in
put(crowd(2.1, 10, 5), 27.0, .35); ahh(27.3, 600, .9, .3, .4, 'f', .5, 10)
put(feet(1.8, 7, 2), 29.2, .75); put(crowd(1.8, 15, 6), 29.25, .6); ahh(29.3, 640, 1.0, -.4, .6, 'f', .3, 11); ahh(29.6, 340, .8, .4, .6, 'm', .3, 12); put(thud(), 29.98, .9); ahh(30.35, 700, .6, -.6, .4, 'f', .4, 13); put(horn(.8, (233, 294)), 29.5, .5, .4); put(crunch(.7), 30.2, .7, .4); put(splash(), 30.45, .8)
put(crowd(1.9, 16, 7), 31.05, .55); put(groan(1.3, 66), 31.25, .9); put(siren(1.7, 560, 1100, 1.1), 31.1, .35, .5); put(feet(1.2, 5, 3), 31.05, .45); put(crunch(.8), 31.95, .9, .5); put(splash(1.3), 31.8, .9); put(splash(1.0), 32.4, .8, -.4); ahh(31.5, 660, .8, .4, .45, 'f', .45, 14)
# after: one alarm far away, still running
al = np.concatenate([np.concatenate([horn(.16, (640, 810)), np.zeros(int(.2 * SR))]) for _ in range(6)]); put(echo(al, .9), 34.95, .2, -.5)

# level: effects dip under speech, rise in the gaps, never push the sum over the ceiling
w = int(.03 * SR); e = np.sqrt(np.convolve(v ** 2, np.ones(w) / w, 'same')); g = np.zeros(N); a, r = np.exp(-1 / (.02 * SR)), np.exp(-1 / (.22 * SR)); y = 0.
step = 48; E = e[::step]; G = np.zeros(len(E)); A, Rr = a ** step, r ** step
for i, x in enumerate(E): y = x + (y - x) * (A if x > y else Rr); G[i] = y
duck = np.interp(np.arange(N), np.arange(len(G)) * step, 1 / (1 + (G / .05) ** 1.3 * 1.15)); duck = np.maximum(duck, .4)
def phone(x):
    """tame sub-bass a phone cannot play, add presence so hits read on small speakers"""
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR) + 1e-9; return np.fft.irfft(X / np.sqrt(1 + (75 / f) ** 4) * (1 + .9 * np.exp(-(np.log2(f / 1400) / 1.5) ** 2)), len(x))
out = np.stack([phone(out[:, 0]), phone(out[:, 1])], 1)
slow = np.sqrt(np.convolve((out ** 2).mean(1), np.ones(SR) / SR, 'same')) + .02; out *= ((slow / .2) ** -.45)[:, None]  # even out beds so single hits stand clear
sp = e > .03; out = np.tanh(out * 1.1) * duck[:, None]; rms = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
tail = np.minimum(1, (N - np.arange(N)) / (.25 * SR)); out *= tail[:, None]
want = rms(v[sp]) - 9.5; out *= 10 ** ((want - rms(band(out.mean(1), 150, 12000)[sp])) / 20)
# carve the speech band: while a word sounds, effects there stay at least 7 dB under it
mid = np.stack([band(out[:, c], 350, 3800) for c in (0, 1)], 1); lev = lambda x: np.sqrt(np.convolve(x ** 2, np.ones(7200) / 7200, 'same')) + 1e-6
need = np.minimum(1, lev(band(v, 350, 3800)) * 10 ** (-7 / 20) / lev(mid.mean(1))); talk = np.clip((lev(v) - .008) / .02, 0, 1)
out -= mid * (talk * (1 - need))[:, None]
# hard rule: over any third of a second the effects sit 6.5 dB or more under the word being spoken, and 7 dB under the usual voice level in the pauses
W = int(.33 * SR); rl = lambda x: 20 * np.log10(np.sqrt(np.maximum(np.convolve(x ** 2, np.ones(W) / W, 'same'), 0)) + 1e-6)
ref = rms(v[sp]); lv = rl(v); cap = np.where(lv > ref - 14, np.clip(lv - 6.5, ref - 15, ref - 7), ref - 7); dn = np.minimum(0, cap - rl(out.mean(1)) - .5)
h = int(.12 * SR) // 48; d8 = np.pad(dn[::48], h, mode='edge'); d8 = np.lib.stride_tricks.sliding_window_view(d8, 2 * h + 1).min(1); d8 = np.convolve(np.pad(d8, h, mode='edge'), np.ones(2 * h + 1) / (2 * h + 1), 'valid')
out *= 10 ** (np.interp(np.arange(N), np.arange(len(d8)) * 48, d8) / 20)[:, None]
mix = out + v[:, None]; C = .95; over = np.abs(mix).max(1) > C
room = np.clip((C - np.abs(v)) / (np.abs(out).max(1) + 1e-9), 0, 1); k = int(.004 * SR) // 2 * 2 + 1  # give way to the voice at peaks
pad = np.pad(room, k // 2, mode='edge'); mn = np.lib.stride_tricks.sliding_window_view(pad, k).min(1); sm = np.convolve(np.pad(mn, k // 2, mode='edge'), np.ones(k) / k, 'valid'); out *= np.minimum(sm, room)[:, None]; mix = out + v[:, None]
print(f'voice {rms(v[sp]):.1f} dB, effects under speech {rms(out[sp].mean(1)):.1f} dB, effects in gaps {rms(out[~sp].mean(1)):.1f} dB, peak {np.abs(mix).max():.3f}, limited {over.mean() * 100:.2f}%')
def save(p, x):
    f = wave.open(p, 'wb'); f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes()); f.close()
save(sys.argv[2], mix)
if len(sys.argv) > 3: save(sys.argv[3], out)
