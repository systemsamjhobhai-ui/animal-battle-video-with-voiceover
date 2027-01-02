# Sound cues of the Nuranang 1962 explainer, run by sfx.py
END = 49.7; UNDER = 14.5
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
# bed: cold, heroic, then a hymn for the memorial
for a, d, n, g in ((0, 4.7, (55, 82.4, 110, 130.8), 1.), (4.45, 4., (61.7, 92.5, 123.5, 146.8), .8), (8.2, 3., (65.4, 98, 130.8, 164.8), .9), (11., 3., (51.9, 77.8, 103.8, 123.5), .95), (13.6, 3.9, (55, 82.4, 110, 130.8), .95), (17.3, 3.6, (65.4, 98, 130.8, 155.6), 1.), (20.75, 2.6, (49, 73.4, 98, 116.5), .85), (23.1, 2.7, (55, 82.4, 110, 130.8), .9), (25.55, 3.6, (58.3, 87.3, 116.5, 138.6), .95), (28.9, 3.7, (65.4, 98, 130.8, 155.6), .95), (32.35, 2.4, (55, 82.4, 110, 130.8), 1.), (34.55, 2., (51.9, 77.8, 103.8, 130.8), .7), (36.3, 2.95, (43.7, 65.4, 87.3, 130.8), .95), (39., 2.6, (49, 73.4, 98, 123.5), .85), (41.4, 4.1, (65.4, 98, 130.8, 164.8), .8), (45.25, 2.6, (73.4, 110, 146.8, 185), .8), (47.6, 2.1, (65.4, 98, 130.8, 196), 1.05)): put(pad(d, n), a, g, 0, .016)
for a, d in ((0, 11.2), (11., 9.9), (20.7, 18.4), (47.5, 2.2)): put(wind(d), a, .42, 0, .016)
# hook
put(blast(1.6), 0., .8, -.4); put(hit(1.), 0., .9); steps(.02, 1.3, .21, .5); put(echo(scream(1.0, 250, 'm', .8, 3), .4, .4), .1, .22); put(blast(1.5), .42, .75, .5); put(blast(1.4), .85, .6, -.2); put(hit(1.), .42, .6)
put(whoosh(.5, .5, 250, 4000), 1.2, .6); put(crowd(3.2, 26, 4), 1.35, .4, 0, .014); steps(1.4, 4.4, .11, .2); put(riser(1., 80, 900), 1.35, .55); put(boom(2., 84, 26, .6), 2.28, 1.35); put(hit(1.), 2.85, .8)
for i in range(5): put(drum(), 2.9 + i * .32, .7)
# 1962
for a, p_ in ((4.5, -.4), (4.8, .4), (5.05, -.6), (5.35, .1), (5.6, .6)): put(blast(1.5), a, .62, p_)
put(hit(1.), 4.6, .9); steps(4.5, 6., .22, .35)
# the mountains, the name
put(gust(2.4, 200, 1800, .9) * env(2.4, .3, .4), 5.95, .8, 0, .014); put(hit(.7), 6.28, .6); put(whoosh(.9, .6, 150, 2200), 5.85, .5)
put(whoosh(.5, .5, 250, 3500), 8.1, .5); put(beat(), 8.4, .9); put(riser(.9, 90, 900), 8.4, .5); put(boom(2., 88, 27, .5), 9.32, 1.3); put(bell(1.2), 9.34, .25); put(drum(), 9.98, .9); put(cloth(.4), 8.8, .5)
# the gun
put(clank(310, .4), 11.02, .5); burst(11.12, 13.65, 10, .36, .25); put(hit(1.), 11.75, .6)
for i in range(9): put(ping(2900 + 130 * i), 11.3 + i * .26, .16, .5)
# the crawl
burst(13.7, 17.25, 9, .15, .1)
for i in range(18): put(crack(), 13.72 + i * .19 + rng.uniform(0, .06), .42, rng.uniform(-.8, .8)); put(thud(), 13.8 + i * .19, .25, rng.uniform(-.6, .6))
for i in range(8): put(cloth(.3), 13.75 + i * .43, .65, .3 * (-1) ** i)
put(hit(.8), 14.42, .3); put(hit(1.), 15.45, .6)
for i in range(6): put(beat(), 13.8 + i * .58, .8)
# grenade, capture
put(ping(3300), 17.34, .5); put(whoosh(.8, .5, 300, 5000), 17.55, .85); burst(17.3, 18.1, 9, .14, .4); put(blast(2.3), 18.37, 1.45); put(boom(2.2, 72, 22, .8), 18.38, 1.5); put(rubble(1.3, 30), 18.6, .6, .2)
put(clank(170, .7), 19.2, .7, -.2); put(clank(260, .5), 19.58, .28, .2); put(hit(1.), 19.64, .5); burst(20.17, 20.8, 11, .36); put(echo(scream(.8, 240, 'm', .8, 6), .4, .4), 20.0, .15)
# alone
steps(20.8, 23., .5, .2); put(beat(), 20.95, 1.); put(beat(), 21.75, 1.); put(beat(), 22.5, 1.); put(hit(.8), 22.05, .5); put(howl(2.3) * .6, 20.8, .1)
# one man, many posts
burst(23.27, 23.72, 7, .3, -.6); burst(24.02, 24.47, 7, .36, .6); burst(24.72, 25.55, 7, .36, 0); steps(23.2, 25.6, .26, .4); put(hit(.8), 23.47, .6)
for i, p_ in enumerate((-.7, .7, 0, -.4, .5)): burst(25.62 + i * .1, 28.8, 3.1 + i * .5, .15, p_)
put(crowd(3., 9, 21), 25.7, .28); put(riser(1.4, 90, 1000), 25.9, .5); put(boom(1.8, 85, 28, .5), 27.3, .75); put(whoosh(.8, .5, 400, 6000), 26.9, .6)
# three days
for i in range(14): put(tick(i % 2 == 0), 28.95 + i * .235, .42, .2 * (-1) ** i)
for i in range(4): burst(29.0 + i * .84, 29.45 + i * .84, 8, .17, .2)
put(hit(1.), 30.18, .8); put(hit(1.), 31.45, .7); put(whoosh(1.2, .6, 120, 1800), 29.6, .5); put(whoosh(1.2, .6, 120, 1800), 30.7, .5)
# they fall
burst(32.4, 34.3, 10, .2); put(crowd(2.1, 24, 9), 32.37, .45, 0, .014)
for i in range(14): put(thud(), 32.7 + i * .1, .4, rng.uniform(-.7, .7))
put(boom(1.8, 86, 27, .5), 32.8, 1.2); put(hit(1.), 33.58, .8)
# the record, the fall
put(cloth(.3), 34.66, 1.); put(whoosh(.4, .4, 300, 4500), 34.55, .5); put(thud(), 34.88, .9); put(bell(.7), 35.5, .2)
put(wind(3.), 36.2, .7)
for a in (36.45, 37.95): put(echo(bell(1.6), .6, 1.1) * .8, a, .3)
put(boom(2., 58, 28, .1), 37.96, 1.); put(clank(200, .6), 37.0, .2)
for i in range(3): put(beat(), 36.5 + i * (.55 + i * .12), .9 - i * .25)
# the room
put(hum(2.5, 60), 39.03, .3); put(riser(1.5, 80, 700), 39.1, .5); put(clank(480, .2), 39.55, .35); put(beat(), 39.3, .9); put(beat(), 39.95, .9); put(hit(.9), 40.4, .7)
put(bell(1.1), 41.6, .25)
for i in range(4): put(cloth(.35), 41.5 + i * .5, .9, .3 * (-1) ** i)
put(hit(.8), 42.38, .6); put(noise(1.7, 1800, 8000) * env(1.7, .2, .5), 43.55, .3, .2)
for i in range(3): put(cloth(.4), 43.6 + i * .55, .6, .3 * (-1) ** i)
put(hit(.8), 43.73, .6); put(clank(420, .25), 43.55, .25)
for i in range(11): put(cloth(.16), 45.35 + i * .19, .75, .15 * (-1) ** i)
put(hit(.8), 45.6, .6); put(bell(1.2), 46.6, .32); put(ping(2400), 46.62, .4)
# salute
for i in range(5): put(drum(), 47.7 + i * .25, .6)
put(thud(), 48.22, 1.); put(hit(1.), 48.42, .65); put(boom(1.4, 80, 30, .3), 48.85, 1.1); put(bell(1.), 48.9, .25)
