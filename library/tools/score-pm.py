# Sound cues of the PM convoy explainer, run by sfx.py
END = 47.8; UNDER = 12.5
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

# bed: tense low chords with a slow pulse; brighter once the car survives
for a, d, n, g in ((0, 4.9, (73.4, 110, 146.8, 174.6), .7), (4.2, 7.6, (87.3, 130.8, 174.6, 220, 261.6), .8), (11.2, 5, (73.4, 110, 146.8, 174.6), .8), (15.5, 5.9, (69.3, 103.8, 138.6, 164.8), .85), (23.2, 5, (87.3, 130.8, 174.6, 220, 261.6), .8), (27.5, 7.8, (73.4, 110, 146.8, 220), .8), (34.8, 3.6, (82.4, 123.5, 164.8, 196), .8), (37.8, 4.1, (65.4, 98, 130.8, 155.6), .9), (41.4, 6.4, (87.3, 130.8, 174.6, 220, 261.6), .9)): put(pad(d, n), a, g, 0, .016)
for i in range(74):
    q = 4.4 + i * .58
    if not (20.9 < q < 23.4 or 15.4 < q < 17.7 or q > 47): put(kick(), q, .42)
# empty car on the range, 31 rounds
for i in range(31): put(shot(.25, .5), .0 + i * .078, .62, (-.35, .35, -.6)[i % 3])
for i in range(0, 31, 2): put(ping(1900 + 260 * (i % 7)), .04 + i * .078, .6, .3 * np.sin(i))
put(hum(1.8, 44), 2.6, .6); put(whoosh(.5, .3, 200, 1800), 2.55, .8)
for i in range(11): put(casing(2900 + 170 * (i % 5)), 2.9 + i * .125, .8, .5 * np.sin(i * 2))
# the car
put(whoosh(.9, .5, 250, 4200), 4.2, .9); put(cheer(3.3, 12, 51), 4.4, .5, 0, .014); put(hit(), 4.99, .9); put(hit(), 6.08, .8)
put(whoosh(.5, .6), 7.45, .6)
for i in range(24): put(tick(i % 2 == 0), 7.75 + 2.5 * (i / 24) ** .9, .35); put(noise(.05, 300, 2600) * np.exp(-T(.05) * 90), 7.95 + i * .1, .4, (-.6, .6)[i % 2])
put(riser(.9, 90, 320), 9.45, .5); put(hit(), 10.34, 1.); put(bell(.8), 10.36, .7)
# test
put(whoosh(.6, .5), 11.15, .6); put(gust(2.2, 150, 700, .4), 11.3, .35, 0, .018); put(hit(.6), 12.34, .8); put(clank(620, .25), 13.3, .5)
for i in range(13): put(shot(.45, .9), 13.68 + i * .1, .8, .1); put(ping(2000 + 240 * (i % 6)), 13.75 + i * .1, .5, -.3)
for i in range(9): put(casing(3300 + 200 * (i % 4)), 14.2 + i * .12, .6, .4)
# one round, slowed
t = T(.8); put(np.sin(2 * np.pi * np.cumsum(1400 - 900 * (t / .8) ** 5) / SR) * (t / .8) ** 3 * .07 + noise(.8, 1200, 7000) * (t / .8) ** 3 * .5, 15.6, .9); put(hum(2.1, 41), 15.6, .6)
put(boom(1.1, 130, 38, .3), 16.4, 1.1); put(shatter(.6, 24), 16.4, .6); put(ping(2400), 16.4, 1.1); put(clank(2100, .5), 17.15, .5)
# two metres, fifteen kilos
put(whoosh(.5, .5), 17.6, .6); put(hit(.7), 18.55, .9); put(hit(.9), 19.75, 1.)
q = 17.9
while q < 21.3: put(tick(True), q, .7); q += max(.13, .5 - (q - 17.767) * .12)
put(riser(1.5, 60, 300), 19.85, .8)
put(blast(2.6), 21.4, 2.2, .1, .008); put(boom(2.2, 62, 24, .8), 21.42, 1.9); put(rubble(2.0, 70, 200, 3500), 21.75, .9); put(shatter(.8, 20), 21.5, .5)
put(gust(1.6, 200, 1300, .6), 22.5, .5, 0, .015); t = T(1.4); put(np.sin(2 * np.pi * 3300 * t) * np.exp(-t * 2.4) * .035, 21.9, .8)
# inside: quiet
put(bell(1.0), 24.22, .8); t = T(1.3); put(sum(np.sin(2 * np.pi * f * t) * np.exp(-t * 3) for f in (523, 659, 784)) * .07, 24.22, 1.)
# the convoy
put(whoosh(.9, .5, 200, 3000), 24.75, .8); put(engine(5.1, 58), 25.05, .8, 0, .012); put(cheer(4.8, 10, 52), 25.1, .32, 0, .014); put(siren(2.6), 25.2, .45, .2); put(hit(), 26.05, .9)
for i in range(12): put(tick(i % 2 == 0), 27.7 + i / 12, .7, .5 * np.sin(i * 2))
for i in range(3): put(tick(True), 28.72 + i * .14, .9)
put(hit(), 28.55, 1.)
put(engine(5.4, 66), 29.7, .8, 0, .012); put(whoosh(.5, .5), 29.7, .6); put(zap(1.5), 30.45, .5); put(hit(), 30.55, .8)
for i in range(7): t = T(.3); put(np.sin(2 * np.pi * np.cumsum(300 + 900 * t / .3) / SR) * np.exp(-t * 9) * .2, 29.9 + i * .22, .6)
put(whoosh(.4, .5), 31.3, .6); put(siren(1.1, 700, 1400, 1.6), 31.4, .75)
put(whoosh(.5, .5), 32.05, .6); put(whoosh(.7, .5, 200, 1800), 32.4, .7, -.3); put(skid(.5), 32.5, .3); put(whoosh(.7, .5, 200, 1800), 33.25, .7, .3); put(skid(.5), 33.35, .3); put(hit(), 34.04, 1.)
# SPG
put(whoosh(.6, .5), 34.85, .7)
for i in range(18): put(feet(.3, 4, i + 60), 35.05 + i * .157, .8, .3 * np.sin(i))
put(engine(2.8, 54), 35.05, .6, 0, .012); put(cheer(2.8, 10, 53), 35.05, .3, 0, .014); put(hit(), 36.44, 1.)
# the number
put(whoosh(.8, .6, 120, 1400), 37.6, .8); put(hum(3.8, 41), 37.9, .6); put(hit(.7), 38.3, .8)
for i in range(16): put(tick(i % 2 == 0), 39.2 + i * .0715, .4)
put(boom(1.3, 120, 34, .6), 40.33, 1.5); put(thud(), 40.33, 1.)
# 2026
put(whoosh(.6, .5), 41.45, .7); put(engine(3.5, 56), 41.6, .7, 0, .012); put(hit(), 41.92, .9)
for i in range(12): put(whoosh(.22, .25, 500, 5000) + thud()[:int(.22 * SR)] * .4, 41.98 + i * .1125, .55, .5 * np.sin(i * 2.3))
put(hit(), 43.58, 1.1); put(bell(.7), 43.6, .6); put(cheer(3.4, 12, 54), 43.2, .4, 0, .014)
# the question
put(whoosh(.6, .5), 44.95, .7)
for i in range(4): put(bell(.35), 45.2 + i * .16, .35); put(thud(), 45.2 + i * .16, .6)
put(hit(), 46.35, 1.); put(boom(1.2, 85, 30, .2), 46.6, .7)
