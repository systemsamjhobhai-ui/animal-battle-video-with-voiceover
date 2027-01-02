# Sound cues of the SPG gear explainer, run by sfx.py
END = 47.1; UNDER = 12.5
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
# bed
for a, d, n, g in ((0, 4.4, (73.4, 110, 146.8, 174.6), .8), (3.8, 7.2, (69.3, 103.8, 138.6, 164.8), .85), (10.7, 7.0, (82.4, 123.5, 164.8, 196), .75), (17.3, 6.6, (73.4, 110, 146.8, 220), .8), (23.4, 5.6, (87.3, 130.8, 174.6, 207.7), .8), (28.6, 6.4, (73.4, 110, 146.8, 174.6), .85), (34.6, 3.4, (65.4, 98, 130.8, 155.6), .9), (37.7, 2.8, (69.3, 103.8, 138.6), .8), (40.2, 7, (87.3, 130.8, 174.6, 220, 261.6), .95)): put(pad(d, n), a, g, 0, .016)
for i in range(78):
    q = .6 + i * .58
    if not (28.6 < q < 31.1 or 36.4 < q < 38.3 or 42.5 < q < 43.3 or q > 46): put(kick(), q, .42)
# briefcase
put(whoosh(1.0, .5, 250, 4200), .05, .9); put(cheer(3.6, 9, 61), .1, .35, 0, .014); put(hit(), 1.44, .9); put(clank(900, .2), 1.5, .4)
for i in range(14): put(cloth(.2), 1.8 + i * .06, .5, .6 * np.sin(i * 2))
put(boom(1.1, 130, 38, .5), 2.84, 1.3); put(whoosh(.5, .2, 400, 5000), 2.86, .9); put(whoosh(.3, .5), 2.95, .5)
for i in range(4): put(bell(.3), 3.95 + i * .34, .5)
put(riser(.6, 90, 340), 4.72, .7); put(whoosh(.35, .6, 300, 6000), 5.15, 1.1)
for i, q in enumerate((5.32, 5.62, 5.88, 6.12)): put(snap(), q, 1.1, .2 * (-1) ** i); put(clank(420 + 90 * i, .35), q, .6)
put(boom(1.0, 105, 36, .3), 6.14, 1.1); put(hum(.8, 46), 6.1, .5)
for i in range(13): put(shot(.3, .5), 6.98 + i * .09, .6, .4); put(clank(1500 + 210 * (i % 5), .25), 7.01 + i * .09, .7, -.2)
put(whoosh(.6, .5), 8.15, .7); put(cloth(.5), 8.5, .9); put(feet(.8, 4, 71), 8.45, .7); put(hit(), 9.32, .9); put(crowd(2.2, 7, 72), 8.3, .3, 0, .014)
# gear
put(whoosh(.7, .5, 150, 1800), 10.7, .7)
for i in range(4): put(tick(True), 11.18 + i * .2, .9); put(bell(.25), 11.18 + i * .2, .25)
put(whoosh(.8, .5), 12.65, .7); put(hit(), 13.44, .9); put(whoosh(.5, .5, 600, 5000), 15.1, .5); t = T(1.2); put(np.sin(2 * np.pi * np.cumsum(500 + 260 * t) / SR) * env(1.2, .2, .5) * .06, 15.3, .8)
for q in (15.6, 16.15, 16.65): put(cloth(.15), q, .6)
put(whoosh(.6, .5), 17.3, .7); put(hit(.8), 17.95, .8)
for i in range(4): put(tick(False), 18.85 + i * .22, .4)
t = T(.9); put(band(scream(.9, 180, 'm', .9, 5), 900, 2600) * (.3 + .7 * (np.sin(t * 31) > -.2)) + noise(.9, 1500, 4000) * .06, 18.8, .7)
put(whoosh(.5, .5), 19.55, .7); put(boom(1., 110, 38, .3), 20.2, 1.2); put(feet(.4, 8, 73), 20.1, 1.); put(horn(.35, (520, 660)), 20.45, .5)
t = T(.95); put(noise(.95, 1200, 6500) * env(.95, .2, .2) * .5 + np.sin(2 * np.pi * np.cumsum(300 + 500 * t) / SR) * .05, 21.3, 1.); put(hit(), 22.34, 1.1)
put(whoosh(.5, .5), 23.45, .6); put(cloth(.3), 24.1, .9); put(clank(1100, .25), 24.2, .7); put(hit(), 24.5, 1.); put(clank(760, .3), 24.9, .6)
put(whoosh(.9, .4, 200, 4000), 25.5, .9)
for i in range(7): put(casing(3000 + 200 * (i % 4)), 25.9 + i * .3, .4, .6 * np.sin(i))
put(hit(1.), 27.48, 1.2)
# 900 a minute
for i in range(31): put(shot(.18, .35), 28.73 + i * .0667, .62, .05)
for i in range(10): put(casing(3400 + 150 * (i % 5)), 29.2 + i * .17, .5, .4)
put(hit(), 29.8, .9)
put(whoosh(.9, .4, 200, 4000), 31.0, .9); put(hit(1.), 31.84, 1.2); put(whoosh(.5, .5), 33.2, .7); put(cloth(.35), 33.35, .8); put(clank(620, .3), 33.72, .8)
# the guns fall
put(hum(2.8, 41), 34.8, .6); put(riser(1.2, 60, 200), 35.2, .5); put(crunch(.5), 36.45, .9, -.4); put(thud(), 36.45, 1.); put(crunch(.5), 36.59, .9, .4); put(boom(1.2, 110, 34, .5), 36.6, 1.2)
# shots, everyone drops
put(shot(.7, 1.3), 38.2, 1.3, .5); put(shot(.7, 1.3), 38.52, 1.0, .5); put(shot(.7, 1.3), 38.84, .8, .5); put(crowd(1.5, 20, 74), 38.3, 1.0, 0, .012); ahh(38.35, 620, .7, -.5, .5, 'f', .3, 41); ahh(38.5, 300, .6, .5, .5, 'm', .35, 42); put(feet(.7, 8, 75), 38.45, .8)
# the leap
put(whoosh(1.7, .55, 120, 2200), 40.35, 1.1); put(hum(2.3, 43), 40.4, .6); put(beat(), 40.9, 1.); put(beat(), 41.6, 1.); put(thud(), 42.13, 1.1); put(feet(.25, 3, 76), 42.1, .9)
t = T(.9); put(np.sin(2 * np.pi * np.cumsum(1400 - 800 * (t / .9) ** 5) / SR) * (t / .9) ** 3 * .06 + noise(.9, 1500, 7000) * (t / .9) ** 4 * .5, 41.93, .9, .4)
put(boom(1.4, 130, 36, .6), 42.84, 1.6); put(thud(), 42.84, 1.2); put(ping(1700), 42.85, .8); put(casing(2600), 43.5, .9)
# the question
put(whoosh(.6, .5), 43.8, .6); put(cloth(.3), 44.0, .8); put(bell(.9), 44.3, .5); put(hit(), 44.95, 1.); put(hit(.9), 45.8, .9); t = T(1.1); put(sum(np.sin(2 * np.pi * f * t) * np.exp(-t * 2.6) for f in (523, 659, 784)) * .07, 45.85, 1.)
