# Part of make.py: the ruined courtyard. Paving, fallen blocks, a broken wall, a knight's sword and shield, ferns.
FEET = [(leg[k]['F'][0] - 6, leg[k]['F'][1] * leg[k]['S'], 15) for k in ('hl', 'hr', 'fr')]
W('20_floor', f'''# Worn paving: an oval slab, rings across x, flat underneath. Courses run along x; every stone has its own height, tilt and cracks.
CX = 13
CY = -20
def rim(x) = 86 * sqrt(max(.0004, 1 - pow(abs(x) / 130, 2.4)))
def press(x, y, fx, fy, r, d=sqrt((x - fx) * (x - fx) + (y - fy) * (y - fy)) / r) = ss(1.5, 1.0, d)
# stones lie level and at height 0 where the dragon stands and where its tail rests
def level(x, y) = min(1, {' + '.join(f'press(x, y, {f4(*f)})' for f in FEET)})
def stone(x, y, r, k, u, v, e=min(min(u, 1 - u) * 27, min(v, 1 - v) * 16) + .45 * sin(.33 * x + .6 * y + 2 * sin(.21 * x)) + .08 * scales(x, y, 0, 2.6), n=k + 57 * r, l=level(x, y)) = lerp(1.9 * (rand(n, 2) - .72) + 1.6 * (rand(n, 3) - .5) * (u - .5) + 1.3 * (rand(n, 5) - .5) * (v - .5), -.12, l) - 2.0 * ss(1.5, .2, e) - .30 * ss(2.6, .9, e) + lerp(1, .35, l) * (.26 * scales(x, y, 3 * r, 4.5) + .22 * scales(x, y, 0, 1.6) + .10 * scales(x, y, 0, .8) - .8 * ss(.72, .86, rand(n, 7)) * gs((u - .5 + .12 * sin(.6 * y + n) + .05 * sin(1.9 * y)) * 27 / .45))
def course(x, y, r, a=(x + 1.2 * sin(.13 * x + 2 * r)) / 27 + rand(r, 1) + .5 * r, v=(y + .9 * sin(.07 * x)) / 16 - r) = stone(x, y, r, floor(a), a - floor(a), v)
def paving(x, y) = course(x, y, floor((y + .9 * sin(.07 * x)) / 16))
def fpt(x, E, y, d, s, e) = (s * (abs(y) + 1.8 * sin(min(d, .08) / .08 * pi / 2)) + CY, (paving(x + CX, y + CY) * e - 1.6 * (1 - e)) - (7.4 * d / .08 + .5 * scales(x, 3 * s, 90 * d, 4) * ss(0, .02, d)))
def fat(x, E, t, y=clamp(t, -1, 1) * E, d=max(0, abs(t) - 1), s=t / max(.001, abs(t))) = fpt(x, E, y, d, s, ss(1, .965, abs(y) / E))
def fring(x, M, E=rim(x)) = (x + CX, [fat(x, E, -1.08 + 2.16 * j / (M - 1)) for j in range(M)])
floor_slab = loft([fring(-129.9 + 259.8 * i / (round(540 * Q) - 1), round(370 * Q)) for i in range(round(540 * Q))]) | rot(90, 0, 0) | rot(0, 0, 90) | mat("paving", color=(.24, .22, .20), roughness=.9)
''')
random.seed(11); wall = []                                               # masonry: x, y, z, half length, half depth, half height, turn, tilt, kind
hts = lambda q: 5.6 if q > 96 else 4.6 if q > 84 else 3.4 if q > 72 else 2.3 if q > 60 else 1.2
for c in range(6):
    q = 46 + (c % 2) * 7.5
    while q < 112:
        l = random.uniform(13, 17)
        if c + 1 <= hts(q + l / 2) + .4 and q + l < 114: wall.append((q + l / 2, 45 - .26 * (q + l / 2 - 50) + random.uniform(-.4, .4), 4.0 + 8 * c, l / 2 - .25, 6.2 + random.uniform(-.4, .4), 3.95, -14.6 + random.uniform(-1, 1), random.uniform(-.8, .8), random.randrange(4)))
        q += l
fallen = [(-54, -19, 5, 20, 13, 5, 9, 0, 0), (-98, -47, 3.6, 8.5, 6.4, 4.4, 35, 14, 1), (-64, -70, 3.4, 9, 6, 4.2, -28, -9, 2), (-92, 8, 3.2, 8, 6, 4, 62, 7, 3), (34, 52, 3.6, 8, 6, 4.2, 24, 12, 2), (18, 47, 3.2, 6.5, 5.6, 3.8, -40, -10, 1), (122, 7, 3.4, 8, 6, 4, 70, 9, 0), (2, 40, 2.4, 4.4, 3.6, 2.8, 15, 20, 3), (30, -88, 3, 7, 5.5, 3.8, 12, -12, 1), (-20, -86, 2.2, 4.2, 3.6, 2.6, -35, 15, 0)]
rub = [(random.uniform(-100, 130), random.uniform(-92, 52), random.uniform(.7, 2.1)) for _ in range(400)]; clear = lambda a, b: ((a - 13) / 130) ** 2 + ((b + 20) / 86) ** 2 < .80 and not any((a - f[0]) ** 2 + (b - f[1]) ** 2 < 24 ** 2 for f in FEET) and min(np.hypot(P[:, 0] - a, P[:, 1] - b)[P[:, 2] < 40]) > 9 and np.hypot(a + 54, b + 19) > 24
rub = [r for r in rub if clear(*r[:2])][:90]; blocks = wall + fallen + [(a, b, .55 * c - .3, c * 1.2, c, c * .8, random.uniform(0, 360), random.uniform(-25, 25), random.randrange(4)) for a, b, c in rub]
W('21_masonry', '''# Hewn blocks: a box in millimetres (half sizes A, B, C) with rounded, chipped edges and tooled faces. Rings run from the middle of the
# top outwards, down the sides and back under it. Placed as a broken wall, fallen stones and rubble.
def side(t, f=t - floor(t)) = clamp(2 - abs(8 * f - 4), -1, 1)
def bout(x, y, z, A, B, C, R, n, ix=clamp(x, R - A, A - R), iy=clamp(y, R - B, B - R), iz=clamp(z, R - C, C - R), dx=x - ix, dy=y - iy, dz=z - iz, l=max(.0001, sqrt(dx * dx + dy * dy + dz * dz)), g=clamp(l / R - 1, 0, .7), d=max(.25 * R, R + .30 * scales(x + 40 * n, y, z, 3.4) + .20 * scales(x, y + 30 * n, z, 1.4) + .08 * scales(x, y + 30 * n, z, .7) - g * (.4 + 1.1 * ss(.0, .45, scales(x + 17 * n, y, z, 5.5))))) = (ix + d * dx / l, iy + d * dy / l, iz + d * dz / l)
def bpt(u, t, A, B, C, R, n, e=u * (2 * B + 2 * C), k=clamp(min(e, 2 * B + 2 * C - e) / B, .03, 1), z=clamp(C + B - e, -C, C)) = bout(k * A * side(t + .125), k * B * side(t - .125), z, A, B, C, R, n)
def block(n, A, B, C, R, s, N=round((2 * B + 2 * C) / s * Q), M=round(4 * (A + B) / s * Q)) = sheet([[bpt(i / (N - 1), (j + .5) / M, A, B, C, R, n) for j in range(M)] for i in range(N)], t=0, closed=true) | mat("stone", color=(.32, .29, .25), roughness=.85)
_b0 = block(0, 20, 13, 5, .8, .6)
_b1 = block(1, 7.5, 6.2, 3.95, .7, .62)
_b2 = block(2, 7.5, 6.2, 3.95, .8, .62)
_b3 = block(3, 7.5, 6.2, 3.95, .6, .62)
_b4 = block(4, 1.2, 1, .8, .22, .16)
_b5 = block(5, 1.25, .9, .7, .28, .16)
''' + ''.join(f"stones_{n} = inst(_b{n}, at={lst(b[:3] for b in L_)}, rot={lst((b[7], b[7] * .6, b[6]) for b in L_)}, scale={lst(np.array(b[3:6]) / z_ for b in L_)})\n" for n, L_, z_ in ((0, fallen[:1], (20, 13, 5)), *[(q + 1, [b for b in wall + fallen[1:] if b[8] % 3 == q], (7.5, 6.2, 3.95)) for q in range(3)], *[(q + 4, [b for b in blocks[len(wall) + len(fallen):] if b[8] % 2 == q], ((1.2, 1, .8), (1.25, .9, .7))[q]) for q in range(2)])))
W('22_arms', '''# What is left of the knight: a sword driven between the stones and a shield against a fallen block.
def bladept(a, w, t) = (w * cos(a), t * sin(a) * (1 - .45 * gs(cos(a) / .24)))
def blade(z, w, t) = (z, [bladept(2 * pi * j / 40, w, t) for j in range(40)])
def plant(m) = m | rot(9, -13, 24) | move(-86, -31, -3)
sword = plant(loft([blade(38 * i / 40, 1.15 + .75 * i / 40, .34 + .10 * i / 40) for i in range(41)])) | mat("steel", color=(.55, .56, .58), roughness=.3, metallic=1)
def guardpt(u, a, q=2 * u - 1, r=(.82 + .55 * pow(abs(q), 3)) * sqrt(max(.01, 1 - pow(abs(q), 14)))) = (8 * q, .85 * r * sin(a), 38 + r * cos(a) - .9 * q * q)
guard = plant(sheet([[guardpt(i / 60, 2 * pi * j / 24) for j in range(24)] for i in range(61)], t=0, closed=true)) | mat("brass", color=(.55, .40, .18), roughness=.35, metallic=1)
def gripr(z) = 1.0 + .10 * abs(sin(3.6 * z)) - .02 * z
grip = plant(loft([(38 + 9.4 * i / 90, [(1.15 * gripr(9.4 * i / 90) * cos(2 * pi * j / 28), .95 * gripr(9.4 * i / 90) * sin(2 * pi * j / 28)) for j in range(28)]) for i in range(91)])) | mat("leather", color=(.12, .06, .03), roughness=.6)
pommel = plant(icosphere(1.75, 4) | scale(1, .72, 1) | move(0, 0, 48.6)) | mat("brass", color=(.55, .40, .18), roughness=.35, metallic=1)
# heater shield: v = 0 top edge .. 1 point; bowed; the cross and the rim are thin plates on top of it
def half(v) = 9.6 * pow(max(0, 1 - pow(max(0, (v - .22) / .78), 1.75)), .75) + .02
def shieldpt(u, v, h) = (u * half(v), -(h + 2.6 * (1 - pow(u * half(v) / 9.6, 2)) + .9 * sin(pi * v)) + .05 * scales(u * half(v), 0, 24 * v, 1.8), 24 * (1 - v))
def lean(m) = m | rot(-31, 5, 9) | move(-47, -41.5, .6)
shield = lean(sheet([[shieldpt(-1 + 2 * j / 48, .965 * i / 60, 0) for j in range(49)] for i in range(61)], t=.9)) | mat("cream", color=(.75, .70, .58), roughness=.5)
cross_v = lean(sheet([[shieldpt((-1.6 + 3.2 * j / 12) / half(.02 + .86 * i / 60), .02 + .86 * i / 60, .45) for j in range(13)] for i in range(61)], t=.5)) | mat("red", color=(.42, .03, .02), roughness=.45)
cross_h = lean(sheet([[shieldpt(.97 * (-1 + 2 * j / 48), .27 + .135 * i / 12, .46) for j in range(49)] for i in range(13)], t=.5)) | mat("red", color=(.42, .03, .02), roughness=.45)
def edgept(t, a, s=t / max(.0001, abs(t)), v=.998 * abs(t), r=.55) = (s * half(v) + r * cos(a), -(2.6 * (1 - pow(half(v) / 9.6, 2)) + .9 * sin(pi * v)) + 1.1 * r * sin(a), 24 * (1 - v))
rim_top = lean(sheet([[(9.62 * (-1 + 2 * i / 48), -2.6 * (1 - pow(-1 + 2 * i / 48, 2)) + .62 * sin(2 * pi * j / 14), 24 + .55 * cos(2 * pi * j / 14)) for j in range(14)] for i in range(49)], t=0, closed=true)) | mat("steel", color=(.55, .56, .58), roughness=.3, metallic=1)
rim_left = lean(sheet([[edgept(-.0001 - i / 70, 2 * pi * j / 14) for j in range(14)] for i in range(70)], t=0, closed=true)) | mat("steel", color=(.55, .56, .58), roughness=.3, metallic=1)
rim_right = lean(sheet([[edgept(.0001 + i / 70, 2 * pi * j / 14) for j in range(14)] for i in range(70)], t=0, closed=true)) | mat("steel", color=(.55, .56, .58), roughness=.3, metallic=1)
''')
CL_ = [(88, 24, .55, 9), (58, 53, .5, 7), (-98, -8, .55, 8), (112, -52, .5, 7), (-40, -80, .5, 7), (-76, 24, .42, 6), (84, -90, .42, 6), (30, 44, .4, 6)]; FA = []
for a, b, c, m in CL_: FA += [(a, b, c, len(FA) + i) for i in range(m)]
W('23_ferns', '''# Ferns in the joints: one toothed frond, placed many times.
def frond(n, L, W) = sheet([[leaf(i / (n - 1), c, L, W, i % 3) for (c, k) in [(-1, 0), (-.55, 0), (-.12, 0), (0, 0), (.12, 0), (.55, 0), (1, 0)]] for i in range(n)], t=.12)
def leaf(s, c, L, W, m, w=W * pow(max(0, sin(pi * pow(s, .62))), .8) * (1 - .86 * max(0, 1 - m)) + .22 * (1 - s) + .05, a=abs(c)) = (L * (.86 * s + .10 * a * w / W * (1 - s)), c * w, L * (.80 * s - .92 * s * s * s) - 1.1 * a * a * w / W + .10 * m)
_frond = frond(55, 30, 4.4) | mat("fern", color=(.13, .22, .05), roughness=.6, double_sided=true)
# place, size and running number of every frond
''' + f'FA = {FA}\n' + 'ferns = inst(_frond, at=[(x, y, -.6) for (x, y, s, i) in FA], rot=[(14 * rand(i, 1) - 7, -8 - 38 * rand(i, 2), i * 137.5) for (x, y, s, i) in FA], scale=[(s * (.8 + .4 * rand(i, 3)), s * (.85 + .3 * rand(i, 4)), s * (.8 + .4 * rand(i, 5))) for (x, y, s, i) in FA])\n')
