# Sound cues of the Dallas 1963 explainer, run by sfx.py
END = 36.9; UNDER = 14.5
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
# bed: uneasy, low
for a, d, n, g in ((0, 3.1, (55, 82.4, 110, 130.8), .9), (2.75, 3.8, (65.4, 98, 130.8, 164.8), .7), (6.3, 2.3, (61.7, 92.5, 123.5, 146.8), .8), (8.25, 3.9, (51.9, 77.8, 103.8, 123.5), 1.), (11.95, 3.1, (55, 82.4, 110, 130.8), .95), (14.8, 2.1, (43.7, 65.4, 87.3, 103.8), .9), (16.6, 4.1, (55, 82.4, 110, 130.8), .9), (20.5, 4.7, (58.3, 87.3, 116.5, 138.6), .95), (25, 5, (49, 73.4, 98, 116.5), .85), (29.8, 3.9, (61.7, 92.5, 123.5, 146.8), .85), (33.5, 3.4, (51.9, 77.8, 103.8, 123.5), 1.)): put(pad(d, n), a, g, 0, .016)
# hook
put(cheer(1.6, 16, 3), 0, .55, .2, .014); put(hit(1.), .0, .8); put(whoosh(.5, .7, 300, 5000), .0, .5); put(riser(.95, 110, 1500), .55, .6); put(beat(), .6, .9); put(snap(), 1.42, .5)
put(rifle(), 1.5, .9, -.2); put(whoosh(.55, .85, 500, 8000), 1.5, 1.); put(boom(2., 90, 26, .7), 2.0, 1.5); put(echo(scream(.9, 620, 'f', .7, 2), .5, .5), 2.1, .16, .4); put(echo(scream(.9, 330, 'm', .7, 5), .5, .5), 2.2, .14, -.4); put(cloth(.5), 2.05, .8)
# the parade
put(cheer(3.55, 30, 5), 2.75, .5, 0, .016); put(moto(3.5), 2.75, .4, -.3); put(hit(1.), 2.8, .9); put(hit(.9), 3.9, .8); put(engine(1.6, 50), 4.75, .4, .2); put(whoosh(.5, .5, 300, 4000), 4.68, .5); put(hit(.7), 5.3, .5)
# the roof
put(gust(2., 200, 1200, 1.3), 6.3, .5); put(clank(310, .5), 6.45, .5, -.2); put(groan(1.1, 130) if 'groan' in globals() else cloth(.5), 6.7, .15); put(whoosh(1.1, .7, 200, 2600), 6.8, .6); put(bell(.8), 7.42, .3); put(hit(.8), 7.42, .6)
# the window
put(gust(1., 200, 900, 1.5), 8.25, .5); put(beat(), 8.32, 1.); put(clank(520, .25), 8.5, .5, .2)
for a in (8.82, 9.13, 9.53): put(rifle(), a, 1.15 if a < 9.4 else .8, .15)
for i in range(16): put(cloth(.09), 9.3 + i * .05, .55, .6 * (-1) ** i)
put(casing(), 8.98, .5, .3)
# firecrackers?
put(crowd(1.9, 12, 8), 10.03, .35, 0, .014); reset = [.0, .07, .13, .22, .27, .36, .42, .5, .55, .64, .71, .78]
for i, q in enumerate(reset): put(shot(.1, .2), 10.62 + q * 1.2, .16, .5 * (-1) ** i)
put(whoosh(.35, .4, 400, 5000), 10.5, .4); put(hit(.8), 10.9, .6)
# the dash
put(skid(.8), 11.97, .32, -.2); put(engine(1.5, 88), 11.97, 1.0, 0, .01); put(gust(1.5, 300, 2400, 2.4), 11.97, .6); put(siren(3.0), 12.0, .16, .3); put(hit(1.), 12.27, .7); put(echo(scream(.9, 560, 'f', .7, 7), .5, .5), 12.1, .09, .5)
put(skid(.5), 13.6, .22, .3); put(engine(.8, 60), 13.4, .5); put(hit(.7), 13.5, .5)
for i in range(6): put(tick(i % 2 == 0), 13.66 + i * .2, .5, .2 * (-1) ** i)
# 1917 - 1963
for a in (14.95, 15.95): put(echo(bell(1.4), .6, 1.) * .8, a, .28)
put(boom(1.8, 62, 30, .1), 14.9, .9); put(gust(1.8, 150, 600, .8), 14.87, .4)
# the cinema
put(hit(1.), 16.62, .8); put(feet(1.2, 5, 3), 16.6, .5, -.4); put(cloth(.5), 16.75, .9, .3); put(crunch(.4), 16.95, .15); put(crowd(1.7, 7, 4), 16.6, .35); put(hit(.9), 17.05, .7); put(clank(900, .2), 17.6, .35); put(clank(1150, .2), 17.7, .35)
# the corridor
put(hum(2.1, 100), 18.37, .3); put(feet(2.1, 4, 6), 18.37, .45)
for a, p_ in ((18.49, -.5), (18.87, .5), (19.29, -.3), (19.72, .5), (20.12, -.5)): put(flash(), a, .36, p_)
put(riser(1.2, 90, 1200), 19.2, .6); put(boom(1.2, 80, 28, .4), 19.42, .65)
# live television
put(tvhum(2.3), 20.5, .6); put(snap(), 20.52, .5); put(crowd(2.3, 8, 11), 20.5, .2); put(beat(), 20.7, .9); put(beat(), 21.3, .9); put(beat(), 21.9, 1.); put(hit(1.), 21.5, .8); put(riser(.9, 100, 1100), 21.9, .55)
put(crowd(2.2, 12, 9), 22.8, .35); put(feet(.9, 6, 2), 22.8, .5, .4); put(flash(), 22.9, .5, -.5); put(flash(), 23.3, .5, .5); put(rifle(), 23.66, 1.25, .2); put(echo(scream(.8, 260, 'm', .6, 4), .5, .5), 23.76, .2); put(flash(), 23.9, .9); put(clank(420, .25), 23.92, .5); put(boom(1.5, 70, 26, .4), 23.9, 1.); put(crowd(1., 16, 13), 23.9, .5)
# two reports
put(whoosh(.4, .4, 300, 4500), 24.95, .5); put(cloth(.3), 25.05, .8); put(hit(.7), 25.1, .5); put(thud(), 26.7, 1.3); put(boom(.8, 110, 40, .3), 26.7, .9)
put(whoosh(.4, .4, 300, 4500), 27.55, .5); put(cloth(.3), 27.65, .8); put(hit(.7), 27.7, .5); put(thud(), 28.55, 1.3); put(boom(.8, 110, 40, .3), 28.55, .9); put(riser(1., 90, 700), 28.8, .4)
# paper storm
put(gust(1.95, 400, 4200, 3.2) * env(1.95, .1, .2), 29.8, .7, 0, .014)
for i in range(14): put(cloth(.12), 29.85 + i * .13, .5, .7 * (-1) ** i)
put(hit(1.), 29.92, .7); put(hit(.8), 30.58, .5)
put(crowd(1.8, 9, 15), 31.7, .4); put(whoosh(.4, .4, 300, 4500), 31.65, .5); put(hit(.9), 32.3, .8)
# the question
for i in range(6): put(beat(), 33.62 + i * .52, .9)
put(hit(.7), 33.6, .6); put(boom(1.4, 76, 28, .3), 34.47, 1.2); put(boom(1.6, 70, 25, .5), 35.45, .9); put(hum(3.2, 55), 33.57, .4); put(bell(.8), 36.0, .25)
