# Sound cues of the Butler rally explainer, run by sfx.py
END = 40.5; UNDER = 12.5
#---
def shot(far=.5, d=1.3):
    """rifle report: a dry crack, a short thump, then the field answering"""
    t = T(.22); x = noise(.22, 700, 9000) * np.exp(-t * 70) * 3.2 + np.sin(2 * np.pi * np.cumsum(70 + 160 * np.exp(-t * 60)) / SR) * np.exp(-t * 24) * 1.1 + noise(.22, 120, 1400) * np.exp(-t * 30) * 1.4
    return echo(np.tanh(x), far, d) * 1.1
def cheer(d, n, sd=0):
    """happy crowd: voices, a broad roar and hand claps"""
    r = np.random.default_rng(sd + 7); x = crowd(d, n, sd) + noise(d, 350, 2400) * .16 * (.8 + .2 * np.sin(T(d) * 5)) * env(d, .2, .3)
    for _ in range(int(d * 42)): L = .03; y = noise(L, 900, 5200) * np.exp(-T(L) * 150) * r.uniform(.15, .6); i = int(r.uniform(0, d - L) * SR); x[i:i + len(y)] += y
    return x
def chant(beats, sd=0):
    """U - S - A from a few dozen throats"""
    out_ = np.zeros(int((beats * 1.25 + .6) * SR))
    for b in range(beats):
        for k, f in enumerate((1., 1., 1.12)):
            for m in range(7): r = np.random.default_rng(sd * 99 + b * 30 + k * 7 + m); y = scream(.27 if k < 2 else .4, r.uniform(165, 330) * f, 'm', .92, m + k) * r.uniform(.4, .8); i = int((b * 1.25 + k * .32 + r.uniform(0, .05)) * SR); out_[i:i + len(y)] += y
    return echo(out_, .75)[:len(out_)] * .5
def pad(d, notes, soft=1.):
    """slow warm chord, the quiet bed under the story"""
    t = T(d); x = sum(np.sin(2 * np.pi * f * t * (1 + k) + p) / (1 + k) ** 1.6 * (.75 + .25 * np.sin(t * (.5 + .13 * i) + i)) for i, f in enumerate(notes) for k, p in ((0, 0), (1, .5), (2, 1.1), (3, .2))); return x * .11 * env(d, min(.8, d / 3), min(.8, d / 3)) * soft
def beat(): t = T(.42); h = lambda q, g: np.where(t > q, np.sin(2 * np.pi * np.cumsum(52 + 50 * np.exp(-np.maximum(0, t - q) * 35)) / SR) * np.exp(-np.maximum(0, t - q) * 20) * g, 0); return h(0, 1.) + h(.17, .7)
def bug(d): t = T(d); return np.sin(2 * np.pi * 4300 * t) * (np.sin(2 * np.pi * 19 * t) > .2) * .03 * env(d, .3, .3)
def radio(d, sd=0): r = np.random.default_rng(sd); x = scream(d, 190, 'm', .9, sd) * (.3 + .7 * (np.sin(T(d) * 31 + 2 * np.sin(T(d) * 7)) > -.2)); return band(x, 900, 2600) * 1.6 + noise(d, 1500, 4000) * .07

# the bed: a low minor chord, a heartbeat while the danger builds, quiet for Corey, open question at the end
put(pad(5.7, (73.4, 110, 146.8, 174.6)), 0, .75, 0, .015); put(pad(6.2, (87.3, 130.8, 174.6, 220)), 5.4, .5, 0, .015); put(pad(5.4, (73.4, 110, 146.8, 174.6)), 11.4, .85, 0, .015)
put(pad(4.6, (69.3, 103.8, 138.6, 174.6)), 18.2, .8, 0, .015); put(pad(4.1, (73.4, 110, 146.8, 220)), 22.6, .7, 0, .015); put(pad(4.1, (98, 146.8, 196, 246.9, 293.7)), 26.6, .85, 0, .018); put(pad(5.9, (73.4, 110, 146.8, 174.6)), 30.3, .8, 0, .015); put(pad(4.6, (65.4, 98, 130.8, 155.6, 196)), 35.9, .9, 0, .018)
for q in (11.7, 12.5, 13.3, 14.1, 14.8, 15.35, 15.8, 16.15): put(beat(), q, .8)
for q in (30.9, 31.9, 36.1, 37.1, 38.2, 39.2): put(beat(), q, .6)
# people see him
put(crowd(1.9, 13, 21), 0, .8); ahh(.05, 560, .8, -.5, .55, 'f', .3, 31); ahh(.9, 300, .7, .5, .5, 'm', .3, 32); put(whoosh(.6, .7), .45, .9); put(boom(.9, 110, 40, .3), .98, .7)
put(crowd(1.3, 16, 22), 1.85, 1.0); ahh(1.9, 290, .9, 0, .7, 'm', .15, 33); ahh(2.3, 620, .8, -.5, .5, 'f', .25, 34); put(whoosh(.4, .5), 2.95, .6)
put(bug(2.3), 3.1, .9); put(radio(.6, 2), 3.5, .5, .3); put(radio(.5, 3), 4.5, .4, .3); put(rubble(1.8, 14, 300, 1600), 3.2, .35, -.3)
# the rally
put(whoosh(1.1, .35, 200, 2400), 5.45, .7); put(cheer(2.5, 20, 23), 5.5, .75, 0, .013); put(boom(.8, 100, 42, .2), 5.6, .55); put(chant(2, 4), 7.75, .75, 0, .012); put(cheer(2.7, 16, 24), 7.75, .5, 0, .013)
put(whoosh(.8, .6, 250, 4200), 10.4, .8); put(riser(.6, 90, 300), 10.45, .6); put(boom(.7, 110, 44, .25), 11.03, .7)
# the roof, the warning, the clock
for i in range(7): put(rubble(.22, 5, 200, 1300) + noise(.22, 900, 4200) * env(.22, .08, .1) * .22, 11.72 + i * .27, .7, -.2 + .1 * (i % 3))
put(clank(520, .25), 12.35, .25); put(bug(1.9), 11.65, .8); ahh(13.7, 560, .7, -.4, .5, 'f', .25, 35); ahh(14.0, 260, .8, .4, .5, 'm', .25, 36); put(crowd(1.5, 7, 25), 13.6, .5)
for i in range(16): put(tick(i % 2 == 0), 15.15 + 1.35 * (i / 16) ** .9, .55)
put(cheer(1.4, 9, 26), 15.13, .35, 0, .013); put(riser(1.38, 70, 260), 15.15, .6)
# shots, panic
for q, f in ((16.647, .35), (16.867, .4), (17.087, .45), (17.42, .7), (17.75, .75)): put(shot(f), q, 1.15 if f < .5 else .8, -.2)
put(crowd(1.5, 24, 27), 17.3, 1.1, 0, .012); ahh(17.45, 680, .9, -.5, .6, 'f', .3, 37); ahh(17.7, 320, .7, .5, .5, 'm', .35, 38); put(feet(1.1, 6, 9), 17.5, .5)
# slow motion
put(hum(2.4, 44) * env(2.4, .15, .3), 18.43, .7); t = T(.95); put(np.sin(2 * np.pi * np.cumsum(1500 - 900 * (t / .95) ** 6) / SR) * (t / .95) ** 3 * .05 + noise(.95, 1800, 7000) * (t / .95) ** 4 * .55, 18.45, .9, -.5); t = T(.9); put((noise(.9, 1500, 8000) * np.exp(-t * 7) + np.sin(2 * np.pi * np.cumsum(700 * np.exp(-t * 1.8)) / SR) * np.exp(-t * 3) * .07), 19.38, .9, .4); t = T(1.5); put(np.sin(2 * np.pi * 3100 * t) * np.exp(-t * 1.6) * .03, 19.45, .8); put(beat(), 19.9, .9); put(beat(), 20.5, .9)
# cover
put(feet(1.5, 9, 10), 20.95, .9); put(thud(), 21.35, .8); put(thud(), 21.7, .7, .3); put(crowd(1.8, 15, 28), 20.9, .55); ahh(21.05, 230, .5, -.3, .7, 'm', .2, 39); ahh(21.65, 250, .5, .3, .7, 'm', .2, 40)
# counter-sniper
for i in range(8): put(tick(i % 2 == 0), 22.7 + i * .12, .5)
put(bell(.3), 23.66, .2); put(clank(900, .2), 24.15, .35); put(shot(.35, 1.7), 24.653, 1.3); put(rubble(.9, 24, 500, 3500), 25.05, .5); put(clank(430, .4), 25.12, .5, .2); put(clank(310, .5), 25.6, .5, -.1); put(noise(.8, 500, 3000) * env(.8, .05, .2), 25.05, .25)
put(cheer(1.0, 22, 29), 25.85, 1.0, 0, .013); put(boom(1.2, 90, 38, .2), 25.9, .6)
# Corey: wind and one soft bell
t = T(3.2); put(sum(np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, k in ((392, 1.1), (784, 1.9), (1176, 3)) ) * .07, 26.85, .9, 0, .01); put(gust(3.7, 150, 600, .3) * env(3.7, .8, .8), 26.7, .25, 0, .019)
# the room, the board, the question
put(hum(2.4, 49) * env(2.4, .3, .3), 30.4, .5); put(boom(.9, 90, 36, .15), 31.2, .8)
for i in range(16): put(noise(.05, 700, 4200) * np.exp(-T(.05) * 110) * 1.4, 32.85 + i * .09 + .02 * (i % 3), .4, .5 * np.sin(i * 2.1))
for i in range(14): put(tick(False), 33.65 + i * .065, .3)
put(boom(.8, 100, 42, .2), 34.56, .7); put(whoosh(1.0, .6, 200, 2200), 35.6, .5); put(hum(2.1, 41) * env(2.1, .3, .4), 35.97, .6)
for i in range(6): put(whoosh(.3, .5, 600, 4200), 36.25 + i * .17, .22, .6 - i * .24)
put(gust(2.4, 180, 900, .5) * env(2.4, .4, .7), 38.1, .5, 0, .019); put(boom(1.6, 85, 30, .2), 39.05, .9); put(rubble(1.6, 12, 900, 5000), 38.3, .2)
