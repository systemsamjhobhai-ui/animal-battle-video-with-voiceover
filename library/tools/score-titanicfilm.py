# Sound cues of the Titanic film, run by sfx.py
END = 45.6; UNDER = 14.5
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
def fiddle(f, d, g=1., det=0.):
    """bowed string: band-limited saw with vibrato, soft attack and a body resonance"""
    t = T(d); v = 1 + .006 * np.sin(2 * np.pi * 5.4 * t + det * 9) * np.minimum(1, t / .25); p_ = 2 * np.pi * np.cumsum(f * (1 + det * .003) * v) / SR
    x = sum(np.sin(p_ * k) / k ** 1.25 * (1.5 if 400 < f * k < 1300 else 1.) for k in range(1, 13) if f * k < 9000); return (x * .16 + noise(d, 2200, 6000) * .008) * env(d, .09, min(.22, d / 3)) * g
N_ = {n: 440 * 2 ** ((m - 69) / 12) for n, m in (('D4', 62), ('E4', 64), ('F4', 66), ('G4', 67), ('A4', 69), ('B4', 71), ('C5', 72), ('D5', 74), ('E5', 76), ('G5', 79), ('G3', 55), ('D3', 50), ('E3', 52), ('C3', 48), ('B3', 59), ('A3', 57), ('G2', 43), ('C4', 60))}
# an own slow air in G, not one of the tunes claimed for that night
AIR = [('B4', .9), ('D5', .6), ('C5', .3), ('B4', .8), ('A4', .6), ('G4', .9), ('A4', .4), ('B4', .4), ('E5', .9), ('D5', .5), ('B4', .6), ('A4', .4), ('G4', 1.3)]; LOW = [('G3', 'D4', 'G2', 1.8), ('C4', 'E4', 'C3', 1.6), ('B3', 'D4', 'G2', 1.5), ('C4', 'E4', 'C3', 1.5), ('A3', 'D4', 'D3', 1.0), ('B3', 'D4', 'G2', 1.4)]
def air(t0, t1, g, far=0.):
    t = t0
    for n, d in AIR:
        if t >= t1: break
        d2 = min(d + .12, t1 - t + .1)
        for k in (-.6, .5): x = fiddle(N_[n], d2, 1., k); put(echo(x, far, 1.1) if far else x, t, g, k * .5, .012)
        t += d
    t = t0
    for a, b, c, d in LOW:
        if t >= t1: break
        d2 = min(d + .15, t1 - t + .1)
        for n, q, p_ in ((a, .55, -.3), (b, .45, .35), (c, .85, 0)): x = fiddle(N_[n], d2, q); put(echo(x, far, 1.1) if far else x, t, g, p_, .012)
        t += d
def creak(d=1.4, f=70): return groan(d, f) * env(d, .2, .5)
def steamh(d): return noise(d, 1800, 9000) * env(d, .1, .3) * .5
def dynamo(d, f=92): t = T(d); return (sum(np.sin(2 * np.pi * f * k * t + k) / k ** 1.3 for k in (1, 2, 3, 4, 6)) * .12 * (.85 + .15 * np.sin(2 * np.pi * 7.5 * t)) + noise(d, 90, 600) * .2) * env(d, .12, .15)
def whistle(f=196, d=1.3): t = T(d); return np.tanh(sum(np.sin(2 * np.pi * f * m * t * (1 + .002 * np.sin(t * 9))) for m in (1, 1.26, 1.5)) * .6) * .3 * env(d, .15, .4) + noise(d, 300, 2000) * .05 * env(d, .1, .3)
for a, d, n, g in ((0, 2.1, (49, 73.4, 98, 116.5), 1.05), (1.8, 2.6, (55, 82.4, 110, 130.8), 1.), (4.1, 2.6, (51.9, 77.8, 103.8, 123.5), .9), (6.4, 2.9, (46.2, 69.3, 92.5, 110), 1.05), (9., 1.9, (49, 73.4, 98, 116.5), 1.05), (10.6, 2.1, (55, 82.4, 110, 130.8), 1.05), (12.4, 2., (51.9, 77.8, 103.8, 130.8), .85), (14.2, 2.1, (55, 82.4, 110, 138.6), .9), (16., 2., (58.3, 87.3, 116.5, 146.8), .9), (17.7, 2.9, (65.4, 98, 130.8, 164.8), .8), (26.6, 2.7, (49, 73.4, 98, 116.5), 1.), (29., 2.4, (58.3, 87.3, 116.5, 146.8), .95), (32.5, 3.1, (43.7, 65.4, 87.3, 103.8), 1.), (35.3, 2., (55, 82.4, 110, 130.8), .8), (37.05, 2.2, (49, 73.4, 98, 123.5), .7), (39., 2.2, (43.7, 65.4, 87.3, 103.8), .9)): put(pad(d, n), a, g, 0, .016)
put(water(45.2) * env(45.2, .3, .6), 0, .14, 0, .016)
# hook: groaning hull, rocket
put(boom(1.6, 78, 26, .6), .03, 1.3); put(creak(1.7, 62), .05, .6, -.2); put(whoosh(.5, .8, 500, 6000), .0, .6, .2); put(blast(1.3), .42, .6, .2); put(geiger(.9, 30), .55, .35, .3); put(hit(.9), .55, .5)
put(whoosh(.4, .5, 250, 3500), 1.7, .5); put(dynamo(2.5), 1.85, .55); put(water(2.4), 1.85, .5); put(drum(), 2.66, 1.); put(hit(1.), 2.9, .7)
# the night, the ice
put(whoosh(.5, .5, 200, 2600), 4.05, .5); put(whistle(165, 1.5), 4.25, .4, -.3)
for i in range(12): put(tick(i % 2 == 0), 4.35 + i * .18, .25, .2 * (-1) ** i)
put(engine(4.2, 44), 4.2, .5); put(hit(.7), 4.95, .5); put(riser(1.8, 60, 800), 6.5, .6); put(wind(1.9), 6.5, .5)
for q in (0, .22, .44): put(bell(.5), 6.56 + q, .3, -.4)
put(blast(1.9), 8.34, 1.3); put(crunch(1.1), 8.34, .8); put(creak(1.3, 54), 8.4, .8); put(rubble(1.2, 50), 8.42, .7); put(shatter(.9), 8.45, .28)
# flood, run
put(splash(1.4), 9.1, .7); put(noise(1.7, 200, 4200) * env(1.7, .08, .25), 9.1, .42, .3, .012); put(roar(1.7, .1, .3), 9.1, .55); put(hit(.8), 9.6, .5)
put(whoosh(.4, .5, 250, 3500), 10.6, .5); put(crowd(1.9, 14, 21), 10.7, .5, 0, .014); put(feet(1.8, 9, 3), 10.7, .6)
for i in range(6): put(drum(), 10.75 + i * .29, .55)
# engine room
put(whoosh(.6, .5, 120, 1800), 12.35, .6); put(dynamo(5.5), 12.45, .75); put(water(5.3), 12.5, .32)
for i in range(4): put(clank(210 + 40 * (i % 3), .4), 12.9 + i * .42, .2, .5 * (-1) ** i)
put(steamh(1.7), 14.3, .35, .3)
for i in range(4): put(clank(330, .25), 14.45 + i * .455, .22, .2)
put(hit(.8), 14.9, .5); put(riser(.6, 90, 900), 16.1, .4); put(clank(480, .4), 16.7, .7); put(zap(.3), 16.7, .35); put(boom(1.1, 90, 34, .3), 16.72, .9); put(dynamo(1.1, 120), 16.72, .5)
# lowering away
put(whoosh(.5, .5, 250, 3000), 17.65, .4)
for i in range(7): put(clank(150 + 20 * (i % 2), .22), 17.95 + i * .34, .16, .4)
put(creak(1.6, 110), 18.2, .3, .3); put(crowd(2.3, 6, 44), 17.9, .2, 0, .014)
# the band
air(20.45, 26.75, .62); put(water(6.2), 20.45, .15)
# last minutes
put(whoosh(.5, .5, 200, 2600), 26.55, .4); put(creak(2.2, 52), 26.9, .6, -.3); put(boom(1.6, 72, 25, .5), 27.9, .8); put(dynamo(2.15), 29.05, .75); put(water(2.1), 29.05, .5); put(zap(.25), 29.36, .25); put(hit(1.), 29.9, .6)
for i in range(8): put(tick(i % 2 == 0), 27.0 + i * .25, .25, .2 * (-1) ** i)
# dark
for q, g in ((31.22, .3), (31.38, .35), (31.5, .4)): put(zap(.12), q, g)
t_ = T(.9); put(np.sin(2 * np.pi * np.cumsum(150 * np.exp(-t_ * 2.4)) / SR) * np.exp(-t_ * 2.5) * .5, 31.5, .9); put(boom(1.4, 66, 24, .3), 31.6, 1.)
put(creak(2.4, 46), 32.6, .9); put(roar(2.9, .4, .9), 32.6, .7); put(splash(1.8), 34.0, .5); put(boom(2., 60, 22, .6), 34.3, 1.1); put(rubble(1.5, 24), 33., .35)
# remembrance
put(beat(), 35.6, .7); put(beat(), 36.4, .7); put(beat(), 37.35, .7); put(beat(), 38.2, .6); put(echo(bell(1.6), .6, 1.3), 36.0, .25); put(echo(bell(1.6), .6, 1.3), 37.7, .25); put(boom(1.8, 60, 24, .2), 39.3, .9); put(water(2.1), 39.1, .35)
air(41.0, 45.3, .5, .35); put(pad(4.7, (49, 73.4, 98, 123.5)), 40.95, .6, 0, .016)
for i in range(4): put(drum(), 43.9 + i * .28, .35 + .1 * i)
put(boom(1.2, 84, 30, .3), 44.9, .7)
