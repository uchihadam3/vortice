"""Mercenário Kade: lunging through a rainy neon alley, the energy blade sweeping up in a long diagonal."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from human import *
from rig import *
from scenes import neon_alley

cv = Canvas(seed=11)
cv.key = np.array([0.6, -0.5, 0.62]); cv.key /= np.linalg.norm(cv.key)   # pink blade light from the upper right
cv.rim_col = C('#3ae8ff')
cv.rim = np.array([-0.9, -0.2])
neon_alley(cv)
PINK = '#ff3aa8'
pose = {
    'head': (262, 214), 'neck': (276, 262), 'chest': (282, 320), 'pelvis': (286, 470),
    'sh_r': (228, 292), 'el_r': (178, 214), 'wr_r': (168, 148),          # near arm raised, gripping the hilt
    'sh_l': (338, 300), 'el_l': (386, 366), 'wr_l': (420, 420),          # far arm swung back for balance
    'hip_r': (256, 470), 'kn_r': (176, 560), 'an_r': (120, 690),        # front leg lunging
    'hip_l': (318, 474), 'kn_l': (366, 590), 'an_l': (450, 700),        # back leg stretched
}
mat = {
    'coat': ('#2a2630', '#0e0c14', '#4a4458'),
    'pants': ('#1e1a24', '#08060c', '#3a3446'),
    'boot': ('#3a2418', '#140a06', '#6a4a30'),
    'shirt': ('#3a3a46', '#14141c', '#5a5a6a'),
    'skin': ('#c08058', '#7e4436', '#e0a478'),
    'glove': ('#1a1418', '#060406', '#3a3036'),
}
r = Rig(cv, pose, s=1.0, mat=mat)
# blade light spilling over everything
bx0, by0 = 168, 148
bx1, by1 = 470, -30
cv.glow((bx0 + bx1) / 2, (by0 + by1) / 2, 200, PINK, 0.35)
# far side first: back leg, far arm, coat tail flaring behind
r.leg('l', thigh=30, calf=24, part='pants', boot='boot')
tail = spline([(300, 400), (360, 420), (440, 520), (470, 640), (400, 600), (330, 560), (290, 480)], closed=True, n=8)
cv.mform(cv.mask(tail), mat['coat'], round_=40, cast=0.3)
cv.strokes(cv.mask(tail), 30, '#0e0c14', length=(20, 50), w=(1, 2), ang=(0.5, 0.9), a=0.5)
r.arm('l', upper=20, fore=17, wrist=11, part='coat')
r.hand('l', part='glove')
r.leg('r', thigh=32, calf=25, part='pants', boot='boot')
r.torso('coat', w_waist=0.82)
# open coat front with the shirt and a belt
cv.mform(cv.mask(spline([(266, 268), (300, 270), (306, 440), (276, 452), (262, 360)], closed=True, n=6)), mat['shirt'], round_=14, cast=0.3)
cv.form(cv.mask([(240, 440), (334, 444), (334, 462), (238, 458)]), '#4a3020', shadow='#1a0e08', round_=6, cast=0.4)
cv.form(cv.mask(ell(290, 452, 10, 8)), '#c0a060', round_=5, gloss=0.6, cast=0.2)
for sgn, x0 in ((-1, 262), (1, 304)):
    lap = spline([(x0, 262), (x0 + sgn * 26, 280), (x0 + sgn * 18, 360), (x0 + sgn * 4, 330)], closed=True, n=6)
    cv.mform(cv.mask(lap), mat['coat'], round_=10, cast=0.45)
# the head, turned toward the strike, then the near arm over the body
f = Figure(cv, 262, 214, s=0.56, turn=-0.45, skin='tan')
f.neck()
f.head(jaw=1.08)
f.planes()
f.eyes(iris='#d8a040', look=(-0.6, -0.3), lid=0.1, angry=0.9, brow=-0.2, brow_col='#1a1010', size=1.1)
f.nose(size=1.1)
f.mouth(smile=-0.3, open_=0.25, width=0.8)
# stubble and a scar
P = f.P
cv.strokes(f.head_m * cv.mask(ell(*P(0, 0.33), 40, 22)), 120, '#5a3828', length=(1.5, 3), w=(0.6, 0.9), a=0.35)
cv.fill(cv.line([P(0.18, -0.2), P(0.3, 0.14)], 1.4), C('#e8b0a0'), 0.8)
f.hair('spiky', '#1a1418', light='#4a4058')
# goggles pushed up on the forehead
for sgn in (-1, 1):
    gx, gy = P(sgn * 0.2, -0.3)
    cv.form(cv.mask(ell(gx, gy, 13, 10)), '#8a7050', round_=6, gloss=0.5, cast=0.4)
    cv.form(cv.mask(ell(gx, gy, 9, 7)), '#60e0ff', round_=6, gloss=1.2, cast=0.0, rim=0.0)
r.arm('r', upper=21, fore=18, wrist=11, part='coat')
# the energy blade: a hilt in the fist and a long beam of pink light
cv.form(cv.mask(capsule((150, 176), (196, 112), 7, 7)), '#3a3440', shadow='#0e0c12', light='#8a8098', round_=6, gloss=0.6, cast=0.4)
beam = capsule((186, 124), (bx1, by1), 9, 4)
cv.glow(330, 50, 160, PINK, 0.5)
cv.add(cv.line([(186, 124), (bx1, by1)], 40, 20), C(PINK), 0.35)
cv.fill(cv.mask(beam), C(PINK))
cv.fill(cv.mask(capsule((186, 124), (bx1, by1), 4, 1.5)), C('#ffe0f4'))
r.hand('r', part='glove', ang=math.atan2(by1 - by0, bx1 - bx0))
# motion: a bright arc where the blade came from, sparks, rain hitting light
arc = spline([(60, 330), (110, 200), (200, 110), (330, 50)], closed=False, n=12)
cv.add(cv.line(arc, 18, 4), C(PINK), 0.22)
cv.add(cv.line(arc, 5, 1), C('#ffd0ee'), 0.5)
cv.sparkles(50, (150, -20, 480, 200), ['#ff9ad8', '#ffffff', '#ff3aa8'], r=(0.6, 1.8), k=1.0)
cv.vignette(0.45)
cv.grade('#140a24', '#ffe0f0', k=0.15, contrast=1.1)
cv.save(sys.argv[1])
