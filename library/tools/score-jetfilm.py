# Sound cues of the ejection seat explainer, run by sfx.py
END = 50.367; UNDER = 14.5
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
# bed: tense, opens up with the parachute
for a, d, n, g in ((0, 5.4, (55, 82.4, 110, 130.8), .9), (5.1, 4.6, (58.3, 87.3, 116.5, 138.6), .95), (9.4, 4.2, (49, 73.4, 98, 116.5), .9), (13.3, 5., (65.4, 98, 130.8, 155.6), .9), (18., 6., (55, 82.4, 103.8, 130.8), .95), (23.7, 6.5, (51.9, 77.8, 103.8, 123.5), .85), (29.95, 2.4, (55, 82.4, 110, 130.8), .9), (32.1, 6.7, (65.4, 98, 130.8, 164.8), .9), (38.6, 4.8, (73.4, 110, 146.8, 185), .8), (43.1, 4.5, (55, 82.4, 110, 130.8), .9), (47.4, 2.97, (49, 73.4, 98, 116.5), 1.)): put(pad(d, n), a, g, 0, .016)
# out of the jet
put(boom(1.4, 90, 30, .6), 0, 1.2); put(shatter(1.1, 60), 0, .5, .3); put(rocket(1.95, .01, .15), 0, 1.0, .1, .01); put(gust(3.5, 250, 2200, 2.2) * env(3.5, .03, .2), 0, .6, -.2, .01); put(hit(1.), .24, .6); put(rocket(1.7, .05, .35), 1.87, .75, -.15, .01); put(whoosh(.5, .3, 300, 6000), 1.82, .7); put(hit(1.), 2.12, .9)
put(jetn(1.5), 3.6, .8, .2, .012); put(fire(1.5), 3.6, .7, -.3); t = T(1.5); put(np.sin(2 * np.pi * np.cumsum(620 - 170 * t) / SR) * env(1.5, .1, .2) * .07, 3.6, .8); put(hit(), 3.72, .7)
# cockpit
put(jetn(4.35), 5.07, .45, 0, .01); put(alarm(2.9), 5.07, .55, .2); put(rumble(1.5) if 'rumble' in globals() else noise(1.5, 30, 160), 5.1, .4)
for i in range(4): put(beat(), 5.2 + i * .7, .8)
put(hit(.7), 6.73, .6); put(hit(.9), 7.35, .7); put(riser(1.0, 90, 900), 7.0, .5); put(bell(.8), 8.22, .35); put(hit(1.), 8.22, .8); put(beat(), 8.5, 1.); put(beat(), 9.0, 1.); put(cloth(.5), 8.75, .6)
# the pull, the glass
put(clank(300, .5), 9.47, .7); put(snap(), 9.5, .7); put(hit(1.), 9.48, .9); put(riser(1.1, 120, 1500), 10.2, .55); put(jetn(1.), 10.37, .4)
put(boom(1.6, 120, 34, .6), 11.34, 1.5); put(shatter(1.7, 120), 11.34, .8, .2); put(shatter(1.4, 90), 11.9, .6, -.4); put(shatter(1.2, 60), 12.2, .45, .5); put(gust(1.9, 200, 1900, 2) * env(1.9, .05, .2), 11.4, .7)
# rocket
put(clank(190, .6), 13.3, .5, .2); put(whoosh(1.1, .7, 120, 1600), 13.3, .5); put(hit(.7), 13.64, .5); put(boom(1.5, 80, 26, .6), 14.47, 1.5); put(rocket(3.5, .02, 1.1), 14.47, 1.15, 0, .01); put(gust(2.6, 300, 2600, 2.5) * env(2.6, .1, .5), 15.5, .7, .2); put(whoosh(.7, .25, 300, 6500), 15.5, .7); put(hit(.9), 16.43, .6); put(hit(.9), 16.98, .6)
# g force
put(boom(1.4, 70, 28, .4), 18.0, 1.3); put(rocket(2.05, .03, .1), 17.97, .5); put(noise(2.0, 30, 130) * env(2., .05, .1), 18.0, .8); put(echo(scream(1.5, 320, 'm', .6, 3), .4, .4), 18.15, .14); put(hit(1.), 18.17, .8)
for i in range(12): put(ping(1500 + i * 90), 20.55 + i * .095, .2)
put(riser(1.2, 90, 1000), 20.5, .6); put(hit(1.), 21.7, 1.); put(clank(140, .9), 21.72, .7); put(clank(210, .5), 22.0, .25, .5); put(bell(.7), 22.55, .25)
# spine, height
put(hum(1.9, 52), 23.7, .5); put(whoosh(.5, .4, 200, 3000), 23.65, .6); put(snap(), 24.72, .5); put(boom(.9, 110, 40, .2), 24.72, .9)
for i in range(3): put(snap(), 24.8 + i * .09, .25, (-.4, .3, 0)[i])
put(hit(.6), 25.92, .5); put(hit(.7), 27.66, .5); put(boing(.5) if 'boing' in globals() else ping(700), 28.6, .5); put(clank(330, .3), 28.6, .3); put(bell(.5), 29.15, .2)
# falling: ticking clock, then the canopy
put(gust(2.4, 250, 2400, 3) * env(2.4, .1, .15), 29.95, .8, 0, .01); put(cloth(.5), 30.05, .8)
for i in range(8): put(ping(2300 if i % 2 else 1900), 30.0 + i * .22, .4)
put(bell(.9), 31.72, .35); put(clank(240, .5), 31.22, .5); put(cloth(.5), 32.25, 1.3); put(boom(1.2, 100, 36, .5), 32.72, 1.4); put(whoosh(.7, .5, 150, 3000), 32.25, .9); put(gust(1.3, 120, 700, 1) * env(1.3, .2, .4), 32.8, .5)
# sea
put(water(5.5), 33.9, .8, 0, .014); put(splash(), 34.33, 1.3); put(hit(.8), 34.33, .6)
put(noise(1.0, 900, 7000) * env(1.0, .03, .5), 36.4, .7, .1); put(boom(.7, 130, 60, .2), 36.45, .8); put(pop_(.2) if 'pop_' in globals() else snap(), 36.9, .4); put(splash(.9), 36.5, .5); put(hit(.8), 37.5, .6); put(bell(.7), 37.77, .3)
# the club
put(pad(4.4, (146.8, 185, 220, 293.7), .5), 38.63, .5); put(hit(.7), 38.93, .5); put(whoosh(.5, .4, 300, 4000), 40.5, .5); put(bell(.8), 41.15, .35); put(hit(1.), 41.15, .7); put(bell(.6), 42.03, .25)
for i in range(4): put(kick(), 43.2 + i * .51, .3, .1 * (-1) ** i)
put(hum(2.2, 100), 43.13, .25); put(snap(), 43.33, .25); put(whoosh(1.3, .6, 120, 1400), 43.7, .6); put(hit(.8), 43.93, .6)
put(jetn(.6), 45.33, .8, .3); put(boom(2.2, 75, 24, .8), 45.85, 1.5); put(splash(1.6), 45.95, .7, -.3); put(roar(1.5, .1, .4), 45.9, .7, -.2); put(hit(.9), 45.55, .5)
# the question
put(jetn(2.9), 47.47, .35); put(alarm(2.7), 47.5, .4, .2)
for i in range(5): put(beat(), 47.55 + i * .55, .9)
put(hit(.8), 47.57, .6); put(hit(1.), 49.42, .8); put(ping(1900), 49.82, .4, -.4); put(ping(1500), 49.97, .4, .4)
