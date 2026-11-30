"""Capitão Doran: veteran harbour captain at sunset, an amber energy shield at his side."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from human import *
from scenes import harbour

cv = Canvas(seed=7)
cv.rim_col = C('#ffae5a')
harbour(cv)
f = Figure(cv, 262, 318, s=1.22, turn=-0.2, skin='warm')
# body: navy coat with gold trim
coat = f.torso('#24365e', coat_dark='#121a34', coat_light='#3c5a8e', width=0.98, collar=False)
P = f.P
shirt = spline([P(-0.22, 0.6), P(0.22, 0.6), P(0.3, 1.3), P(0.0, 1.9), P(-0.3, 1.3)], closed=True, n=8)
cv.form(cv.mask(shirt), '#eae4dc', shadow='#9a90a8', round_=20, cast=0.2)
tie = spline([P(-0.05, 0.66), P(0.05, 0.66), P(0.09, 1.2), P(0.0, 1.45), P(-0.09, 1.2)], closed=True, n=6)
cv.form(cv.mask(tie), '#a8222e', shadow='#5a0e1c', round_=10, cast=0.35)
for sgn in (-1, 1):
    lap = [P(sgn * 0.22, 0.6), P(sgn * 0.5, 0.78), P(sgn * 0.44, 1.2), P(sgn * 0.3, 1.9), P(sgn * 0.12, 1.4)]
    cv.form(cv.mask(spline(lap, closed=True, n=8)), '#2a3e6a', shadow='#121a34', light='#4a6aa0', round_=16, cast=0.45, cast_off=(-sgn * 3, 3))
    cv.fill(cv.line(spline([P(sgn * 0.5, 0.79), P(sgn * 0.44, 1.2), P(sgn * 0.31, 1.88)], closed=False, n=8), 2.6, 2.0), C('#e8b850'), 0.9)
    # epaulette with fringe
    ex, ey = P(sgn * 1.0, 0.95)
    ep = cv.mask(ell(ex, ey, 42, 15, rot=sgn * 0.34))
    cv.form(ep, '#e2b04a', shadow='#8a5a1a', light='#fff0a8', round_=10, gloss=0.4, cast=0.5)
    rr = sgn * 0.34
    for k in range(9):
        t = math.pi * (0.12 + 0.76 * k / 8)
        x = ex + 42 * math.cos(t) * math.cos(rr) - 15 * math.sin(t) * math.sin(rr)
        yb = ey + 42 * math.cos(t) * math.sin(rr) + 15 * math.sin(t) * math.cos(rr) - 3
        cv.form(cv.line([(x, yb), (x, yb + 20)], 5.0, 4.0), '#d8a640', shadow='#7a4a12', light='#ffe890', round_=3, line_w=0.8, cast=0.2, rim=0.3)
# medals and buttons
for k in range(3):
    cv.form(cv.mask(ell(*P(-0.62 + k * 0.1, 1.12), 6, 9)), ['#e0c040', '#4a9ad8', '#d84a4a'][k], round_=5, gloss=0.4, cast=0.3)
for k in range(3):
    cv.form(cv.mask(ell(*P(0.36, 1.25 + k * 0.22), 6.5, 6.5)), '#e8c050', shadow='#8a5a1a', light='#fff4b0', round_=5, gloss=0.6, cast=0.4)
f.neck()
f.shirt_collar()
f.head(jaw=1.05)
f.planes()
f.eyes(iris='#4a86c0', look=(0.25, 0.05), lid=0.25, brow=-0.2, lash='#2a160e', brow_col='#d8d2ca', angry=0.3, size=1.12)
f.nose(size=1.1)
f.beard('#dcd6d0', light='#ffffff')
f.mouth(smile=0.1, lip='#b06a6a', width=0.8)
# wrinkles of an old sailor: crow's feet and forehead lines
for sgn in (-1, 1):
    for k in range(2):
        cv.fill(cv.line(spline([P(sgn * 0.37, -0.01 + k * 0.05), P(sgn * 0.44, 0.0 + k * 0.07)], closed=False, n=3), 1.1, 0.6), C(f.skin[1]), 0.5)
for k in range(2):
    cv.fill(cv.line(spline([P(-0.2, -0.25 - k * 0.05), P(0.0, -0.27 - k * 0.05), P(0.2, -0.25 - k * 0.05)], closed=False, n=6), 1.0, 0.7), C(f.skin[1]), 0.35)
# captain's cap
cap = spline([P(-0.56, -0.24), P(-0.6, -0.48), P(-0.4, -0.72), P(0.0, -0.8), P(0.42, -0.72), P(0.62, -0.48), P(0.56, -0.24)], closed=True, n=10)
cv.form(cv.mask(cap), '#1e2c50', shadow='#0c1228', light='#34507e', round_=28, cast=0.5, cast_off=(3, 8))
band = spline([P(-0.56, -0.26), P(0.56, -0.26), P(0.57, -0.38), P(-0.57, -0.38)], closed=True, n=4)
cv.form(cv.mask(band), '#14182a', shadow='#06080e', round_=6, cast=0.0)
cv.fill(cv.line([P(-0.56, -0.32), P(0.56, -0.32)], 2.0), C('#e8b850'), 0.9)
visor = spline([P(-0.55, -0.24), P(0.0, -0.3), P(0.56, -0.24), P(0.5, -0.12), P(0.0, -0.1), P(-0.5, -0.12)], closed=True, n=8)
cv.form(cv.mask(visor), '#0c0e18', shadow='#000000', light='#3a4060', round_=8, gloss=0.6, cast=0.6, cast_off=(2, 8))
bx, by = P(0.0, -0.5)
cv.form(cv.mask(ell(bx, by, 18, 15)), '#e8c050', shadow='#8a5a1a', light='#fff4b0', round_=8, gloss=0.5, cast=0.4)
cv.fill(cv.mask(ell(bx, by, 8, 7)), C('#1e2c50'), 0.9)
# the amber shield, held low at his side, throwing light on the coat
sx, sy = 104, 590
cv.glow(sx, sy, 140, '#ffa040', 0.55)
cv.form(cv.mask(ell(sx, sy, 92, 92)), '#d8902c', shadow='#7a3a10', light='#ffe08a', round_=40, gloss=0.5, cast=0.6, cast_off=(8, 10))
for r, a in ((70, 0.8), (52, 0.7)):
    ring = cv.mask(ell(sx, sy, r, r)) - cv.mask(ell(sx, sy, r - 5, r - 5))
    cv.fill(np.clip(ring, 0, 1), C('#fff0b0'), a)
cv.glow(sx, sy, 50, '#ffe6a0', 0.9)
cv.form(cv.mask(ell(sx, sy, 22, 22)), '#fff6d0', shadow='#ffb040', round_=12, cast=0.0, line=False)
cv.sparkles(40, (20, 440, 240, 700), ['#ffd080', '#ffe6b0', '#ffffff'], r=(0.6, 1.8))
cv.vignette(0.4)
cv.grade('#24143a', '#fff0d8', k=0.18)
cv.save(sys.argv[1])
