# Sound cues of the Dashrath Manjhi explainer, run by sfx.py
END = 37.9; UNDER = 14.5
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
def roar(d, a=.3, b=.8): t = T(d); return (noise(d, 30, 260) * 1.3 + noise(d, 260, 1500) * .45) * (.8 + .2 * np.sin(t * 13 + np.sin(t * 5) * 2)) * env(d, a, b)
def nuke(d=3.): t = T(d); return boom(d, 70, 22, .9) * 1.1 + noise(d, 28, 380) * np.exp(-t * 1.1) * 1.2
def geiger(d, rate):
    x = np.zeros(int(d * SR))
    for _ in range(int(d * rate)):
        g = noise(.012, 1500, 9000) * np.exp(-T(.012) * 420) * rng.uniform(.5, 1.3); i = int(rng.random() * (len(x) - len(g))); x[i:i + len(g)] += g
    return x
def fire(d): x = noise(d, 90, 900) * .7; c = geiger(d, 26); return (x + c * .9) * env(d, .2, .5)
def rocket(d, a=.02, b=.4): t = T(d); return (noise(d, 30, 320) * 1.5 + noise(d, 320, 3800) * .8) * (.85 + .15 * np.sin(t * 90 + 3 * np.sin(t * 17))) * env(d, a, b)
def alarm(d, f=980): t = T(d); g = ((t * 3.2) % 1 < .55) * 1.; return (np.sin(2 * np.pi * np.where((t * 3.2) % 2 < 1, f, f * .8) * t) + .3 * np.sin(2 * np.pi * 2 * f * t)) * np.convolve(g, np.ones(300) / 300, 'same') * .12 * env(d, .02, .05)
def jetn(d): t = T(d); return (noise(d, 70, 700) * .9 + noise(d, 1800, 5200) * .16) * env(d, min(.1, d / 4), min(.15, d / 4))
def water(d): t = T(d); return noise(d, 250, 2600) * (.5 + .5 * np.sin(t * 2.4) ** 2) * env(d, min(.3, d / 3), min(.3, d / 3)) * .45
def splash(d=1.4): t = T(d); return noise(d, 120, 7000) * np.exp(-t * 3.6) * 1.2 + boom(d, 90, 40, .2) * .7

def moto(d, f=46): t = T(d); p_ = 2 * np.pi * np.cumsum(f * (1 + .06 * np.sin(t * 3))) / SR; return np.tanh(np.maximum(0, np.sin(p_)) ** 6 * 3 * (.8 + .2 * np.sin(p_ / 2))) * .35 * env(d, min(.2, d / 3), min(.3, d / 3))
def rifle(): return shot(.7, 1.2) + np.pad(boom(1.1, 95, 34, .4), (0, max(0, len(shot(.7, 1.2)) - len(boom(1.1, 95, 34, .4)))))[:len(shot(.7, 1.2))] * .5
def flash(): t = T(.35); return noise(.35, 1500, 9000) * np.exp(-t * 32) * .8 + np.sin(2 * np.pi * 3200 * t) * np.exp(-t * 12) * .05
def tvhum(d): t = T(d); return (np.sin(2 * np.pi * 120 * t) * .12 + noise(d, 2500, 7000) * .12) * env(d, .1, .1)

def burst(a, b, rate, g=1., pan=0.):
    for i in range(int((b - a) * rate)): put(shot(.35, .5), a + i / rate, g * rng.uniform(.8, 1.1), pan)
def crack(): t = T(.14); return noise(.14, 2200, 11000) * np.exp(-t * 60) * .7 + np.sin(2 * np.pi * np.cumsum(3200 * np.exp(-t * 14)) / SR) * np.exp(-t * 30) * .18
def wind(d, g=1.): return gust(d, 160, 900, .5) * env(d, min(.5, d / 3), min(.5, d / 3)) * g
def steps(a, b, r=.24, g=.3):
    k = 0
    while a < b: put(noise(.11, 500, 4200) * env(.11, .01, .08), a, g, .15 * (-1) ** k); a += r; k += 1
def drum(g=1.): return boom(.7, 92, 40, .12) * g

def strike(g=1., pan=0., big=1):
    """steel on stone: a short ring, a crack and a low knock"""
    put(ping(2300 + rng.uniform(-200, 300)), at_[0], .22 * g, pan); put(noise(.1, 900, 7000) * env(.1, .002, .09), at_[0], .75 * g, pan); put(thud(), at_[0], .9 * g, pan)
    if big: put(rubble(.7, 12), at_[0] + .05, .28 * g, pan)
at_ = [0]
def blow(t, g=1., pan=0., big=1): at_[0] = t; strike(g, pan, big)
def steps(a, b, r=.5, g=.2):
    k = 0
    while a < b: put(noise(.1, 400, 3600) * env(.1, .01, .08), a, g, .15 * (-1) ** k); a += r; k += 1
def drum(g=1.): return boom(.7, 92, 40, .12) * g
def birds(d, n=7):
    o = T(d) * 0
    for i in range(n):
        m = T(.09); f = rng.uniform(2600, 3900); c = np.sin(2 * np.pi * np.cumsum(f + 700 * np.sin(m * 60)) / SR) * env(.09, .01, .06) * .2; j = int(rng.uniform(0, d - .25) * SR)
        for q in (0, .11): z = j + int(q * SR); o[z:z + len(c)] += c[:len(o[z:z + len(c)])]
    return o
# bed: resolve, home, loss, work, then a warm hymn
for a, d, n, g in ((0, 3.7, (55, 82.4, 110, 130.8), 1.), (3.45, 3.8, (65.4, 98, 130.8, 164.8), .8), (7.05, 1.6, (55, 82.4, 110, 130.8), .8), (8.4, 2.9, (51.9, 77.8, 103.8, 123.5), .9), (11.05, 1.9, (43.7, 65.4, 87.3, 103.8), .9), (12.65, 2., (49, 73.4, 98, 116.5), .95), (14.4, 2.6, (55, 82.4, 110, 130.8), 1.), (16.8, 2.1, (58.3, 87.3, 116.5, 146.8), .6), (18.7, 3.3, (55, 82.4, 110, 130.8), .95), (21.75, 2.3, (58.3, 87.3, 116.5, 138.6), .95), (23.85, 2.1, (65.4, 98, 130.8, 155.6), 1.05), (25.7, 2.4, (65.4, 98, 130.8, 164.8), 1.05), (27.8, 2.7, (73.4, 110, 146.8, 185), 1.), (30.3, 3.7, (61.7, 92.5, 123.5, 155.6), .9), (33.7, 1.8, (65.4, 98, 130.8, 164.8), .8), (35.1, 2.7, (65.4, 98, 130.8, 196), 1.05)): put(pad(d, n), a, g, 0, .016)
put(gust(37.4, 150, 700, .4) * env(37.4, .3, .6), 0, .28, 0, .016)
# hook
for t, p in ((.05, .2), (.58, .25), (1.11, .2)): blow(t, 1.25, p)
put(boom(1.2, 84, 30, .4), .05, 1.1); put(hit(.8), .55, .6); put(riser(.9, 80, 900), .5, .45)
put(boom(2.4, 74, 24, .7), 1.42, 1.5); put(rubble(1.7, 46), 1.5, .8); put(gust(1.6, 60, 400, .9) * env(1.6, .1, .8), 1.45, .8); put(hit(1.), 2.36, .9)
# the village, the man
put(whoosh(.5, .5, 250, 3500), 3.4, .5); put(birds(3.2, 9), 3.6, .55, .3); steps(3.6, 5.1, .5, .22); put(hit(.7), 3.65, .5); put(bell(1.), 4.3, .16)
put(whoosh(.45, .5, 250, 3500), 4.95, .4); put(boom(1.7, 88, 28, .5), 5.86, 1.15); put(drum(), 6.38, .9); put(clank(300, .3), 5.5, .25); put(cloth(.35), 5.3, .5)
# hurt, and the hill in between
put(rubble(.9, 20), 7.0, .6, -.2); put(clank(520, .25), 7.1, .5, -.4); put(hit(.8), 7.2, .6); put(beat(), 7.7, 1.); put(beat(), 8.15, .9); put(cloth(.4), 7.4, .6)
put(whoosh(.7, .5, 150, 2400), 8.35, .6); put(tick(True), 8.57, .6); put(tick(False), 8.82, .6); put(boom(1.9, 76, 25, .5), 9.36, 1.2); put(riser(1.5, 90, 800), 9.1, .4)
for i in range(8): put(tick(i % 2 == 0), 9.2 + i * .2, .22, -.6 + i * .15)
put(hit(.8), 9.97, .5)
# loss
put(beat(), 11.2, .9); put(beat(), 11.95, .7); put(beat(), 12.55, .45); put(echo(bell(1.3), .5, 1.1), 11.72, .28); put(gust(1.7, 200, 900, .8) * env(1.7, .3, .5), 11.1, .5)
# the vow
put(riser(1.8, 60, 700), 12.8, .6); put(drum(), 12.86, .8); put(drum(), 13.66, .9); put(whoosh(.5, .5, 200, 2600), 13.2, .5); put(boom(1.5, 70, 26, .3), 13.64, .9)
for i in range(4): put(drum(), 14.5 + i * .29, .6 + .1 * i)
put(whoosh(.35, .7, 300, 5000), 15.55, .9); blow(15.77, 1.7, .3); put(boom(2., 80, 25, .8), 15.77, 1.35); put(rubble(1.2, 40), 15.85, .6, .3); put(hit(1.), 16.05, .7)
# laughter
put(whoosh(.3, .4, 400, 5000), 16.75, .5); put(crowd(1.9, 10, 31), 16.9, .42, 0, .014); put(hit(.9), 17.96, .8)
for i in range(9): put(beat(), 17.0 + i * .19, .2)
# hammer and chisel
for i in range(6): blow(18.767 + .35 + .48 * i, 1. if i % 2 == 0 else .85, .2, i % 2 == 0)
put(boom(1.4, 86, 30, .4), 20.02, .9); put(drum(), 20.96, .9)
# the years
for a, H in ((21.833, (.3, .8)), (22.9, (.25, .75)), (23.933, (.3, .85, 1.4))):
    put(whoosh(.45, .6, 200, 3000), a - .15, .6); put(hit(.9), a + .05, .6)
    for h_ in H: blow(a + h_, .95, .3)
for i in range(19): put(tick(i % 2 == 0), 21.85 + i * .2, .24, .3 * (-1) ** i)
put(noise(1.05, 1500, 9000) * env(1.05, .08, .2), 22.9, .22); put(boom(1.2, 60, 26, .9), 23.3, .5, -.4); put(boom(1.9, 84, 26, .6), 24.48, 1.3); put(rubble(1.4, 44), 24.9, .6)
# the road
put(whoosh(2., .6, 120, 2400), 25.8, .7); put(bell(1.3), 27.12, .3); put(hit(1.), 27.1, .8); put(riser(1.3, 90, 1000), 25.8, .45)
for i in range(16): put(tick(i % 2 == 0), 27.9 + i * .09, .25, -.5 + i * .06)
put(whoosh(1.4, .5, 200, 3000), 27.85, .5); put(hit(.9), 29.35, .6); put(boom(1.6, 88, 29, .4), 29.52, 1.)
put(whoosh(.5, .5, 250, 3500), 30.2, .5); put(hit(.8), 30.48, .5); put(riser(1.3, 80, 900), 30.6, .45)
for i in range(12): put(tick(i % 2 == 0), 32.1 + i * .06, .28)
put(whoosh(.7, .6, 300, 6000), 31.9, .6); put(bell(1.4), 32.56, .35); put(boom(1.6, 88, 29, .4), 32.56, 1.)
# the question
put(birds(3.6, 7), 33.9, .4, -.3); steps(33.9, 35.2, .5, .16); put(beat(), 34.1, .8); put(beat(), 34.9, .8)
put(echo(bell(1.5), .5, 1.1), 35.34, .32); put(echo(ping(1760), .3, .5), 35.9, .3); put(echo(ping(2217), .3, .5), 36.4, .26); put(hit(.7), 36.4, .5); put(boom(1.3, 80, 30, .3), 37.0, .8)
