# Sound cues of the Kakori Bhanot film, run by sfx.py
END = 40.6; UNDER = 14.5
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
def ak(far=.35): return shot(far, .8) * .8
def cabin(d): return (noise(d, 60, 420) * .5 + noise(d, 420, 1800) * .1) * env(d, .2, .25)
def gasp(d, n, sd=0): return crowd(d, n, sd) * env(d, .05, .3)
def jet(d, f=900): t = T(d); return (np.sin(2 * np.pi * f * t) * .05 + np.sin(2 * np.pi * f * 1.51 * t) * .03 + noise(d, 120, 1500) * .3) * env(d, .3, .4)
def chime(f=659.3): t = T(1.3); return (np.sin(2 * np.pi * f * t) + .4 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 3.2) * .3
def sparkle(d=1.4): t = T(d); return sum(np.sin(2 * np.pi * f * t) * np.exp(-np.maximum(0, t - q) * 4) * (t > q) for q, f in ((0, 1568), (.07, 1976), (.14, 2349), (.22, 3136))) * .12
def chuff(a, b, r0, r1, g, pan=0.):
    """exhaust beats of a steam engine, the rate sliding from r0 to r1 a second"""
    t = a; k = 0
    while t < b: put(noise(.2, 120, 1900) * np.exp(-T(.2) * 15) * (1.3 if k % 4 == 0 else .9), t, g, pan, .004); t += 1 / (r0 + (r1 - r0) * (t - a) / (b - a)); k += 1
def squeal(d, f=1900): t = T(d); return (sum(np.sin(2 * np.pi * np.cumsum(f * m * (1 - .12 * t / d + .006 * np.sin(t * 47))) / SR) * q for m, q in ((1, .5), (1.52, .3), (2.13, .2))) * .28 + noise(d, 1500, 7000) * .35) * env(d, .06, d * .45)
def clank(f=900): t = T(.5); return sum(np.sin(2 * np.pi * f * m * t) * np.exp(-t * q) for m, q in ((1, 14), (2.3, 20), (3.7, 30))) * .25 + noise(.5, 700, 6000) * np.exp(-t * 50) * .8
def coins(d, n):
    o = T(d) * 0
    for _ in range(n):
        c = clank(rng.uniform(3200, 5600))[:int(.16 * SR)] * env(.16, .001, .06) * rng.uniform(.2, .6); j = int(rng.uniform(0, max(.01, d - .17)) * SR); o[j:j + len(c)] += c[:len(o[j:j + len(c)])]
    return o
def crickets(d): t = T(d); return np.sin(2 * np.pi * 4300 * t) * (np.sin(2 * np.pi * 27 * t) > .2) * (np.sin(2 * np.pi * 1.7 * t) > -.2) * .05 * env(d, .3, .3)
def bell(f=520): t = T(2.2); return sum(np.sin(2 * np.pi * f * m * t) * np.exp(-t * q) * g for m, q, g in ((1, 1.6, .5), (2.01, 2.4, .3), (2.74, 3.2, .25), (4.1, 5, .1))) * .5
# music bed: low strings, one chord a phrase, brighter at the end
for a, d, n, g in ((0, 3.9, (49, 73.4, 98, 116.5), 1.1), (3.6, 3.1, (55, 82.4, 110, 130.8), .9), (6.4, 3.6, (46.2, 69.3, 92.5, 110), .95), (9.8, 2.1, (49, 73.4, 98, 116.5), 1.05), (11.6, 1.2, (51.9, 77.8, 110), .7), (14., 2.9, (55, 82.4, 110, 130.8), 1.), (16.7, 2.7, (61.7, 92.5, 123.5, 146.8), 1.05), (19.2, 3.6, (49, 73.4, 98, 116.5), 1.), (22.7, 3.1, (46.2, 69.3, 92.5, 110), .95), (25.6, 3.4, (51.9, 77.8, 103.8, 123.5), 1.05), (28.8, 2.9, (43.7, 65.4, 87.3, 103.8), 1.05), (31.5, 3.4, (46.2, 69.3, 92.5, 110), .9), (34.7, 1.6, (55, 82.4, 110), .8), (36.1, 1.2, (73.4, 110, 146.8, 185), 1.1), (37.0, 3.6, (73.4, 110, 146.8, 185, 220), 1.15)): put(pad(d, n), a, .55 * g, 0, .013)
for a in (0, 3.7, 6.45, 9.85, 14.05, 15.5, 16.7, 18., 25.6, 28.85, 34.75, 37.05): put(drum(), a, .5)
# hook: whistle, pounding engine, brakes
put(whistle(262, .95), 0, .55, -.1, .01); chuff(0, .6, 9, 7, .6); put(squeal(1.15), .5, .5, .1, .008); put(steamh(.9), .62, .5, .2); put(hit(1.), .6, .5)
put(creak(.5, 95), 1.75, .5, 0); put(thud(), 1.84, .8); put(coins(1.9, 70), 1.9, .75, 0, .01); put(sparkle(), 2.0, .6)
chuff(3.7, 6.45, 4.2, 5, .45, .1); put(steamh(2.2), 3.9, .2, .3); put(whistle(233, 1.1), 4.85, .25, .3, .01)
chuff(6.45, 8.5, 4.6, 5, .36, -.35); put(bell(), 6.55, .34, .3); put(bell(), 7.15, .28, .3); put(whistle(233, .8), 7.75, .22, -.3, .01)
def rails(a, b, g):
    while a < b:
        for q, z in ((0, 1.), (.13, .8)): put(clank(260) * .5, a + q, g * z, 0)
        a += .56
rails(8.5, 12.5, .16); put(noise(4.9, 50, 420) * env(4.9, .2, .3), 8.5, .26, 0, .01); put(creak(1.1, 88), 8.9, .14, .3)
put(steamh(.9), 9.9, .2); put(crack(), 10.4, .3, -.2); put(whoosh(.4), 10.15, .25)
put(beat(), 11.7, .7); put(beat(), 12.3, .6); put(clank(1500), 12.0, .1)
put(clank(1250), 13.35, .55); put(clank(700), 13.42, .4); put(squeal(.85, 2100), 13.42, .42, 0, .01); put(hit(1.), 13.5, .5); put(gasp(.7, 6, 3), 13.5, .3, .2)
for a in (14.05, 15.5, 16.7): put(whoosh(.35), a - .18, .35)
put(steamh(.9), 14.2, .14, -.4); put(crack(), 14.45, .3, .2); put(thud(), 15.62, .4); put(crack(), 16.9, .25)
steps(18., 19.2, .13, .34); put(cheer(1.2, 8, 4), 18.05, .34, 0, .012); put(steamh(1.1), 18., .14, -.4)
put(thud(), 19.25, .5); put(crack(), 19.5, .3, .3); put(creak(.9, 80), 19.6, .2)
for a in (21.04, 21.56, 22.06): put(clank(430), a, .9); put(hit(1.), a, .6); put(ping(2100), a, .5)
put(creak(.35, 110), 22.07, .4); put(coins(.9, 46), 22.14, .8, 0, .01); put(sparkle(), 22.2, .6)
put(coins(1.1, 14), 22.75, .55, 0, .01); put(birds(1.8, 6), 23.8, .3, .3); put(coins(1.3, 9), 24.2, .55, .1); put(wind(1.8), 23.8, .2)
put(whoosh(.35), 25.8, .25); put(hit(1.), 26.24, .5); put(thud(), 26.24, .7); put(cloth(.7), 26.3, .5); put(clank(1900), 26.25, .2, .3)
put(squeal(.5, 900) * .6, 27.5, .3, .3); put(clank(380), 28.06, 1.); put(hit(1.), 28.06, .6); put(clank(600), 28.15, .5); put(gasp(.7, 5, 6), 28.1, .25)
put(bell(330), 28.9, .6, 0, .012); put(wind(2.8), 28.85, .25); put(bell(247), 30.3, .7, 0, .012); put(creak(1.2, 60), 30.3, .2); put(fire(1.3), 30.2, .1)
put(crickets(5.5), 31.55, .7, 0, .01); steps(31.6, 32.8, .5, .22)
steps(32.85, 34.75, .25, .36); put(cheer(1.9, 5, 9), 32.9, .2, .25, .012); put(whoosh(.5), 32.7, .3); put(whistle(900, .35) * .5, 33.4, .16, .4); put(whistle(900, .3) * .5, 34.5, .16, .4)
put(beat(), 34.85, .6); put(beat(), 35.5, .7); put(whoosh(.5), 35.85, .4); put(hit(1.3), 36.2, .8); put(sparkle(), 36.25, .5)
put(steamh(1.3), 37.1, .14, -.4); put(cloth(1.5), 37.2, .2); put(drum(), 37.75, .5); put(drum(), 39.4, .7); put(cheer(1.1, 12, 12), 39.45, .45, 0, .014); put(hit(1.), 39.42, .5)
