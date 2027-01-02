# Sound cues of the nuclear bomb explainer, run by sfx.py
END = 37.5; UNDER = 14.5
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
# bed: low and dark
for a, d, n, g in ((0, 5.6, (55, 82.4, 110, 130.8), .9), (5.4, 4.6, (65.4, 98, 146.8, 196), .8), (9.7, 5.4, (55, 82.4, 103.8, 130.8), .9), (14.9, 7.2, (49, 73.4, 98, 116.5), .95), (21.9, 5.5, (58.3, 87.3, 116.5, 138.6), .85), (27.2, 4.1, (61.7, 92.5, 123.5, 146.8), .85), (31.1, 3., (55, 82.4, 110, 130.8), .9), (33.9, 3.6, (65.4, 98, 130.8, 155.6), .9)): put(pad(d, n), a, g, 0, .016)
# the fall: whistle going down, wind
t = T(2.9); put(np.sin(2 * np.pi * np.cumsum(1500 - 340 * t + 14 * np.sin(t * 31)) / SR) * env(2.9, .05, .1) * .1, 0, .8, .2); put(gust(2.9, 250, 1800, 2.4) * env(2.9, .05, .2), 0, .8, 0, .01); put(hit(), 1.3, .7)
for i in range(4): put(beat(), 3.0 + i * .56, .8)
put(hit(.7), 3.3, .6); put(hit(.7), 4.12, .6); put(riser(1.0, 90, 900), 4.42, .8)
# flash: a dull thump and ringing, the real bang comes with the shockwave
put(boom(1.6, 60, 26, .2), 5.42, 1.3); t = T(3.4); put(np.sin(2 * np.pi * 3150 * t) * np.exp(-t * 1.3) * .05, 5.45, .9); put(whoosh(1.1, .15, 400, 7000), 5.38, .9); put(hit(), 6.55, .7)
put(whoosh(1.5, .55, 200, 5200), 7.15, .8); put(hit(.9), 7.3, .6)
# fireball
put(boom(2.2, 62, 24, .5), 9.72, 1.4); put(roar(2.5, .15, .5), 9.75, .9, -.1, .012); put(hit(1.), 10.83, .9)
put(roar(3.0, .9, .3), 12.0, .8, .2, .012); put(fire(3.1), 12.0, .8, -.3)
for i, q in enumerate((13.3, 13.75, 14.1, 14.35)): put(boom(.7, 130, 45, .5), q, .5, (-.6, .5, -.3, .6)[i])
put(hit(), 13.15, .7)
put(roar(2.6, .2, .4), 14.9, .6); put(riser(1.3, 50, 420), 16.1, .8); put(hit(1.), 15.5, .7)
# the blast
put(nuke(3.4), 17.42, 1.8, 0, .008); put(whoosh(1.5, .6, 120, 3200), 17.4, 1.2); put(rubble(1.6, 90), 18.0, .9, .2); put(hit(1.), 17.9, .9)
put(gust(1.4, 120, 1500, 5) * env(1.4, .05, .2), 19.05, 1.1); put(rubble(1.5, 80), 19.1, .9, -.3); put(shatter(1.2, 60), 19.15, .5, .4); put(shatter(1.1, 50), 19.6, .4, -.5); put(clank(210, .6), 19.5, .5, .3)
for i, q in enumerate((19.2, 19.5, 19.9)): put(echo(scream(.7, (560, 330, 610)[i], 'f' if i != 1 else 'm', .7, i), .75, .5), q, .16, (-.5, .4, .1)[i])
put(boom(1.5, 95, 30, .9), 20.38, 1.5); put(rubble(1.9, 150, 90, 1300), 20.4, 1.2, 0, .01); put(shatter(1.3, 70), 20.5, .5, .3); put(boom(1., 110, 36, .6), 20.8, .9, -.4); put(boom(1., 110, 34, .6), 21.18, .9, .4)
# fallout: wind, ash, counter
put(gust(5.4, 90, 620, .7) * env(5.4, .4, .6), 21.95, .55, 0, .014); put(geiger(2.3, 16), 21.95, .7, .2); put(geiger(1.3, 24), 24.15, .7, -.2); put(hit(.8), 22.83, .7); put(hit(.7), 24.18, .6); put(hit(1.), 25.87, .8); put(geiger(1.8, 20), 25.4, .6, .2)
put(geiger(1.4, 44), 27.24, .8); put(geiger(2.5, 80), 28.6, .7); put(hum(3.9, 52), 27.2, .45); put(hit(.8), 27.73, .7)
for i in range(7): put(whoosh(.24, .5, 900, 8000), 27.3 + i * .19, .35, .6 * (-1) ** i)
put(boom(.9, 140, 40, .3), 29.58, 1.); put(shatter(1.3, 40), 29.58, .55); put(hit(), 29.6, .7)
# ruin, then the street before and after
put(roar(2.8, .5, .6), 31.1, .5); put(fire(2.8), 31.15, .6, .3); put(gust(2.8, 90, 500, .6), 31.1, .5); put(hit(.9), 32.68, .7); put(hit(1.), 33.48, .8)
for i in range(5):  # birds
    L = .1; t = T(L); put(np.sin(2 * np.pi * np.cumsum(3300 + 900 * np.sin(2 * np.pi * 14 * t)) / SR) * env(L, .01, .04) * .1, 34.0 + i * .31, .5, .6 * (-1) ** i)
put(boom(2.0, 78, 26, .5), 35.74, 1.5); put(whoosh(.5, .8, 300, 5000), 35.35, .7); put(gust(1.7, 90, 520, .8) * env(1.7, .3, .4), 35.8, .6); put(bell(.7), 36.57, .3); put(hit(1.), 36.57, .6)
