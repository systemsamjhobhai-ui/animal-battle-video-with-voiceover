# Sound cues of the Air Force One explainer, run by sfx.py
END = 53.2; UNDER = 14.5
#---
def shot(far=.3, d=.7):
    """rifle report: dry crack, short thump, the range wall answering"""
    t = T(.2); x = noise(.2, 700, 9000) * np.exp(-t * 75) * 3 + np.sin(2 * np.pi * np.cumsum(70 + 160 * np.exp(-t * 60)) / SR) * np.exp(-t * 26) * 1.1 + noise(.2, 120, 1400) * np.exp(-t * 34) * 1.3
    return echo(np.tanh(x), far, d)
def ping(f=2600): t = T(.3); return (np.sin(2 * np.pi * np.cumsum(f * np.exp(-t * 1.5)) / SR) * np.exp(-t * 16) * .22 + noise(.3, 2000, 9000) * np.exp(-t * 60) * .8)
def cheer(d, n, sd=0): return crowd(d, n, sd) + noise(d, 350, 2400) * .14 * (.8 + .2 * np.sin(T(d) * 5)) * env(d, .2, .3)
def pad(d, notes, soft=1.):
    t = T(d); x = sum(np.sin(2 * np.pi * f * t * (1 + k) + p) / (1 + k) ** 1.6 * (.75 + .25 * np.sin(t * (.5 + .13 * i) + i)) for i, f in enumerate(notes) for k, p in ((0, 0), (1, .5), (2, 1.1), (3, .2))); return x * .11 * env(d, min(.8, d / 3), min(.8, d / 3)) * soft
def beat(): t = T(.42); h = lambda q, g: np.where(t > q, np.sin(2 * np.pi * np.cumsum(52 + 50 * np.exp(-np.maximum(0, t - q) * 35)) / SR) * np.exp(-np.maximum(0, t - q) * 20) * g, 0); return h(0, 1.) + h(.17, .7)
def engine(d, f=62): t = T(d); w = f * (1 + .05 * np.sin(t * 2.1)); p_ = 2 * np.pi * np.cumsum(w) / SR; return (np.tanh(sum(np.sin(p_ * k) / k for k in (1, 2, 3, 5)) * .8) * .16 + noise(d, 90, 700) * .3) * env(d, min(.3, d / 3), min(.35, d / 3))
def kick(): t = T(.28); return np.sin(2 * np.pi * np.cumsum(46 + 90 * np.exp(-t * 32)) / SR) * np.exp(-t * 15) * .9
def casing(f=3600): t = T(.4); return sum(np.sin(2 * np.pi * f * m * np.maximum(0, t - q)) * np.exp(-np.maximum(0, t - q) * 30) * (t > q) * g for q, g in ((0, .12), (.11, .07), (.19, .04)) for m in (1, 1.51))
def hit(g=.8): return boom(.9, 105, 40, .22) * g

def snap(): t = T(.16); return noise(.16, 900, 9000) * np.exp(-t * 90) * 1.6 + np.sin(2 * np.pi * 240 * t) * np.exp(-t * 45) * .6
def cloth(d=.35): return noise(d, 400, 3800) * env(d, .08, .2) * .5
def jetn(d, a=.1, b=.3, hi=1400):
    t = T(d); return (noise(d, 60, hi) * .55 + np.sin(2 * np.pi * 92 * t) * .12 + np.sin(2 * np.pi * 2350 * t) * .012) * env(d, a, b)
def zap(d=.8): t = T(d); return (np.sin(2 * np.pi * (1900 + 420 * np.sin(2 * np.pi * 47 * t)) * t) * .1 + noise(d, 2500, 9000) * .16) * (.55 + .45 * np.sign(np.sin(2 * np.pi * 31 * t))) * env(d, .02, .1)
def lock(): t = T(.09); return np.sin(2 * np.pi * 1750 * t) * env(.09, .005, .03) * .16
# bed
for a, d, n, g in ((0, 4.6, (69.3, 103.8, 138.6, 164.8), .9), (4.3, 5.3, (87.3, 130.8, 174.6, 220, 261.6), .95), (9.4, 6, (73.4, 110, 146.8, 174.6), .9), (15.2, 9.3, (82.4, 123.5, 164.8, 207.7), .8), (24.2, 4.5, (98, 146.8, 196, 246.9), .75), (28.4, 5.4, (73.4, 110, 146.8, 220), .85), (33.5, 5.1, (65.4, 98, 130.8, 155.6), .9), (38.4, 5.7, (69.3, 103.8, 138.6), .9), (43.9, 9.3, (87.3, 130.8, 174.6, 220, 261.6), .95)): put(pad(d, n), a, g, 0, .016)
for i in range(84):
    q = .6 + i * .6
    if not (14 < q < 15.2 or 33.9 < q < 36.4 or 38.5 < q < 40.2 or 42.9 < q < 44 or q > 51.6): put(kick(), q, .4)
# missile, jammer
put(jetn(2.1, .02, .2, 3200), 0, .8); put(whoosh(1.2, .3, 300, 5000), 0, .9)
for i in range(9): put(lock(), .15 + i * .2, .5, .3)
put(riser(.8, 90, 420), 1.2, .6); put(zap(1.2), 2.27, .9); put(whoosh(.3, .5), 2.25, .6); put(boom(.9, 120, 38, .3), 3.0, 1.1); put(whoosh(1.1, .3, 200, 2600), 3.05, .9, .5)
t = T(.9); put(np.sin(2 * np.pi * np.cumsum(900 - 700 * t) / SR) * env(.9, .02, .4) * .08, 3.05, .8, .4)
# fly-past
put(jetn(1.9, .25, .7), 4.3, 1.5); put(whoosh(1.3, .5, 120, 2200), 4.3, 1.1); put(hit(), 5.14, 1.); put(hit(1.), 5.66, 1.1); put(jetn(3.3, .2, .6, 900), 6.1, .8); put(hit(), 8.3, .9); put(hit(), 8.68, 1.)
# missile behind, flares, decoy
put(jetn(1.4, .05, .1, 2800), 9.4, 1.0, .4)
for i in range(8): put(lock(), 9.5 + i * .15, .6, .3)
for i in range(13): put(thud(), 11.0 + i * .125, .55, .6 * (-1) ** i); put(noise(.3, 900, 7000) * env(.3, .01, .25) * .4, 11.01 + i * .125, .7, .6 * (-1) ** i)
put(whoosh(.6, .4), 10.7, .7); put(hit(), 11.76, .8); put(whoosh(1.6, .7, 200, 3600), 12.75, 1.1, .3); put(boom(1.5, 125, 34, .6), 14.39, 1.7); put(crunch(.6), 14.42, .7); put(hit(), 14.5, .6)
# inside
put(whoosh(.9, .6, 250, 4600), 15.3, 1.); put(zap(.8), 15.4, .45)
for i in range(3): put(tick(True), 15.94 + i * .16, .6); put(bell(.25), 15.94 + i * .16, .3)
for q in (16.85, 18.08, 18.78, 22.42, 24.28): put(whoosh(.4, .5), q, .6)
for q in (17.54, 18.18): put(hit(.7), q, .8)
put(clank(520, .4), 20.35, .8); put(whoosh(.5, .6, 200, 2400), 20.35, .6); put(clank(880, .3), 21.05, .8); put(thud(), 21.05, .7); put(hum(.9, 60), 21.15, .4); put(bell(.6), 21.2, .35)
for i in range(4): put(np.sin(2 * np.pi * 880 * T(.1)) * env(.1, .01, .04) * .12, 21.5 + i * .62, .5)
put(hit(.8), 22.7, .8); put(hit(.7), 24.55, .8)
for i in range(22): put(tick(i % 2 == 0), 25.8 + i * .062, .75, .5 * np.sin(i)); 
for i in range(7): put(clank(1500 + 130 * i, .12), 25.9 + i * .19, .35, .4 * np.cos(i))
put(bell(.7), 27.1, .5); put(hit(), 27.1, .8)
# refuelling
for i in range(4): put(np.sin(2 * np.pi * 660 * T(.14)) * env(.14, .01, .05) * .14, 28.55 + i * .26, .6)
put(hit(), 29.55, .8); put(jetn(3.1, .3, .5, 1000), 30.7, 1.0); put(whoosh(.9, .6), 30.95, .7); put(clank(360, .5), 31.82, 1.1); put(thud(), 31.82, 1.); t = T(1.6); put(noise(1.6, 200, 1500) * env(1.6, .2, .3) * .3 + np.sin(2 * np.pi * np.cumsum(160 + 170 * t) / SR) * env(1.6, .2, .2) * .06, 31.9, .9); put(bell(.7), 33.2, .5)
# the far flash and the wave
put(boom(2.2, 90, 28, .5), 34.1, 1.5); t = T(1.6); put(noise(1.6, 50, 700) * (t / 1.6) ** 2 * .7, 34.1, 1.1); put(boom(1.2, 140, 40, .4), 35.68, 1.4); put(zap(.9), 35.7, .7); put(whoosh(.9, .2, 300, 6000), 35.6, 1.)
for i in range(5): put(tick(False), 36.58 + i * .07, .6)
put(hum(1.5, 55), 36.9, .4); put(bell(.6), 36.95, .5); put(hit(), 37.0, .8)
# the secret
put(boom(1.3, 80, 32, .5), 38.5, .9); put(riser(1.3, 60, 260), 38.9, .5); put(beat(), 39.1, .9); put(beat(), 39.65, .9); put(hit(1.), 40.42, 1.1); put(jetn(3.4, .5, .8, 700), 40.3, .6); put(whoosh(.25, .5, 500, 6000), 43.33, 1.); put(boom(1.1, 125, 36, .4), 43.42, 1.5)
for i in range(7): put(thud(), 44.1 + i * .425, .4); put(clank(700 + 40 * (i % 2), .1), 44.12 + i * .425, .22 if i > 2 else 0.)
put(jetn(2.9, .2, .8), 46.8, 1.2); put(whoosh(1.0, .5, 150, 3000), 46.8, 1.); t = T(.35); put(noise(.35, 900, 3200) * env(.35, .01, .05) * .3, 47.95, .6); put(boom(1.1, 120, 36, .4), 48.14, 1.4); put(hit(1.), 48.14, 1.); put(bell(.8), 48.2, .4)
# question
put(whoosh(.6, .5), 49.7, .7)
for i in range(4): put(tick(True), 50.95 + i * .16, .9); put(bell(.25), 50.95 + i * .16, .3)
put(hit(), 51.85, .55); t = T(1.1); put(sum(np.sin(2 * np.pi * f * t) * np.exp(-t * 2.6) for f in (523, 659, 784)) * .07, 51.9, 1.)
