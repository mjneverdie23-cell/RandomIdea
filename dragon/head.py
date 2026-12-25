# Part of make.py: head, jaw, horns, teeth, eyes. The head is built looking along -x with its jaw joint near (0, 0, 0), then set on the neck.
HY, HP, G_ = 33, -9, 22                                                  # turned to the left, tilted down, jaw open (degrees)
hs = np.arange(-42, 13, 3)
KT = [6.0, 6.5, 7.6, 8.4, 7.9, 7.5, 7.7, 8.6, 10.3, 12.2, 13.4, 13.7, 13.2, 12.2, 10.8]
KB = [-2.4, -2.6, -3.0, -1.9, -1.0, -1.2, -1.9, -2.1, -1.5, -.7, .1, .8, 1.0, .6, -.4]
KW = [4.4, 4.7, 5.3, 5.7, 5.5, 5.4, 5.8, 6.6, 7.7, 8.8, 9.7, 10.2, 10.2, 9.7, 8.7]
JT = [-3.9, -4.0, -4.1, -3.4, -2.6, -2.7, -3.2, -3.4, -2.9, -2.4, -2.2, -1.8, -.6, 1.4, 3.2]
JB = [-7.6, -8.2, -8.9, -8.8, -8.2, -8.0, -8.4, -9.1, -10.0, -10.9, -11.6, -11.9, -11.4, -10.0, -7.6]
JW = [3.9, 4.2, 4.7, 5.0, 4.9, 4.9, 5.2, 5.9, 6.9, 8.0, 9.0, 9.8, 10.1, 9.7, 8.5]
ya, pa = np.radians(HY), np.radians(HP); HM = np.array([[np.cos(ya), -np.sin(ya), 0], [np.sin(ya), np.cos(ya), 0], [0, 0, 1]]) @ np.array([[np.cos(pa), 0, np.sin(pa)], [0, 1, 0], [-np.sin(pa), 0, np.cos(pa)]])
HJ = at(S0 + 6.5) - HM @ np.array([3.0, 0, .6]); inh = lambda p: (np.asarray(p) - HJ) @ HM
n0, n1 = inh(at(S0 + 3)), inh(at(S0 + 17)); r0, r1 = [.5 * float(gr[0](q) + gr[1](q)) for q in (S0 + 3, S0 + 17)]; sq = r0 / float(gr[2](S0 + 3))
q_ = np.linspace(S0, S0 + 30, 200); nk = np.array([inh(at(a)) for a in q_])                    # the neck seen from the head: the last rings run into it
for a in hs[len(KT):]: j = np.abs(nk[:, 0] - a).argmin(); r = .5 * float(gr[0](q_[j]) + gr[1](q_[j])); KT.append(nk[j, 2] + .72 * r); KB.append(nk[j, 2] - .72 * r); KW.append(.62 * r); JT.append(6.); JB.append(0.); JW.append(6.)
kt = lambda n, v: table(n, np.interp(np.arange(hs[0], hs[-1] + .1, .5), hs, v), 3, np.arange(hs[0], hs[-1] + .1, .5))[0]
EX, EZ, ER = -14.2, 8.7, 1.75
W('skull', f'''# Head tables along x: snout (XL) to neck. KT, KB, KW = top, lip line and half width of the upper head; JT, JB, JW = the lower jaw, shut.
{kt('KT', KT)}{kt('KB', KB)}{kt('KW', KW)}{kt('JT', JT)}{kt('JB', JB)}{kt('JW', JW)}HY = {HY}
HP = {HP}
G = {G_}
JX = {f4(HJ[0])}
JY = {f4(HJ[1])}
JZ = {f4(HJ[2])}
def seat(m) = m | rot(0, HP, 0) | rot(0, 0, HY) | move(JX, JY, JZ)
XL = -37.5
XT = -31
TP = 2.5
C0 = 2.2
C1 = -6
VT = .34
VB = .04
PW = 2.4
PD = 1.6
PJ = 1.4
GX = 1
GZ = 0
TX = -30
TH = .9
JE = 6
RIM = .30
# brow, boss behind the eye, cheek bone down to the joint, two ridges along the nose, swollen nostrils
def lumps(x, ay, z) = smin(smin(cap(x, ay, z, -21.5, 3.6, 8.6, -13.5, 7.0, 11.6, .9, 1.7), cap(x, ay, z, -13.5, 7.0, 11.6, -5.5, 8.6, 12.2, 1.7, 2.7), .8), smin(smin(cap(x, ay, z, -19, 6.0, 4.0, -9, 9.0, 5.2, 1.1, 2.1), cap(x, ay, z, -9, 9.0, 5.2, 0, 9.4, 3.2, 2.1, 2.7), 1), smin(cap(x, ay, z, -32, 2.6, 7.7, -21, 2.6, 8.0, .8, .9), cap(x, ay, z, -34.6, 3.3, 6.2, -32.8, 3.6, 6.6, 2.3, 1.9), 1), .5), .5)
def eye(x, z, u=(x - {EX}) * .96 + (z - {EZ}) * .28, v=(z - {EZ}) * .96 - (x - {EX}) * .28) = sqrt(u * u / 3.0 + v * v / 1.45)
def nostril(x, z, u=(x + 34.6) * .80 - (z - 6.4) * .60, v=(z - 6.4) * .80 + (x + 34.6) * .60) = sqrt(u * u / 1.5 + v * v / .42)
# the neck where it leaves the head, so that both share one skin
def nape(x, y, z) = cap(x, y, z, {f4(n0)}, {f4(n1)}, {f4(r0, r1, sq)})
# scales of the head: small on the snout, large on the crown and the cheeks, a row of plates along both lips
def rough(x, y, z, T, B, ay=abs(y), k=max(ss(-19, -9, x), ss(T - 2.6, T - .6, z) * ss(-35, -30, x))) = lerp(.22 * tiles(x, y, z, 1.35, .9, 0, -.3), .50 * tiles(x, y, z, 2.5, .95, 0, .2), k) + .05 * scales(x, y, z, .8) - .9 * gs((x + 24) / 4) * gs((z - 4.4) / 1.9) * ss(3, 4.6, ay) + .42 * gs((z - B - 1.3) / 1.0) * ss(XL + 2, XL + 4, x) * ss(-5, -10, x) * (pow(abs(sin(1.45 * x)), .5) - .62)
# ---- shared head shape: T, B, W = top, bottom, half width of the ring at x
def tip(x, t=clamp((XT - x) / (XT - XL), 0, 1)) = sqrt(max(0, 1 - pow(t, TP)))
def hoval(y, z, T, B, W, vt, vb, c=.5 * (B + T), v=max(z - c, 0) / (T - c), w=max(c - z, 0) / (c - B)) = pow(pow(abs(y) / W * (1 + vt * v * v / (v + .2) + vb * w * w / (w + .2)), PW) + pow(v + w, PW), 1 / PW)
def blob(y, z, T, B, W, vt, vb, c=.5 * (B + T), q=max(hoval(y, z, T, B, W, vt, vb), .05), r=sqrt(y * y + (z - c) * (z - c))) = r * (1 - 1 / q)
def head(x, y, z, T, B, W) = smin(smin(blob(y, z, T, B, W, VT, VB), lumps(x, abs(y), z), 1.8), nape(x, y, z), 5)
def top(x, e=tip(x)) = C0 + (spl(KT, 3, x) - C0) * e
def low(x, e=tip(x)) = C0 + (spl(KB, 3, x) - C0) * e
def wide(x, e=tip(x)) = spl(KW, 3, x) * (.03 + .97 * e)
def jtop(x, e=tip(x - .8)) = C1 + (spl(JT, 3, x) - C1) * e
def jlow(x, e=tip(x - .8)) = C1 + (spl(JB, 3, x) - C1) * e
def jwide(x, e=tip(x - .8)) = spl(JW, 3, x) * (.03 + .97 * e)
# height of the lip edge where the teeth stand, 0.7 of the way out
def lipz(x, B, T, c=.5 * (B + T)) = c + (B - c) * pow(1 - pow(.71, PW), 1 / PW)
# the lower jaw is built shut, then turned open by G degrees round the joint (GX, GZ)
def gape(m) = m | move(-GX, 0, -GZ) | rot(0, -G, 0) | move(GX, 0, GZ)
# where a point of the head ends up in the world; the same for the lower jaw
def world(x, y, z, a=HP * pi / 180, b=HY * pi / 180, X=cos(a) * x + sin(a) * z) = (cos(b) * X - sin(b) * y + JX, sin(b) * X + cos(b) * y + JY, cos(a) * z - sin(a) * x + JZ)
def jworld(x, y, z, g=-G * pi / 180) = world(GX + cos(g) * (x - GX) + sin(g) * (z - GZ), y, GZ - sin(g) * (x - GX) + cos(g) * (z - GZ))
''')
W('14_head', '''# with: skull
# Upper head: rings across x, rays from the middle line. Socket, nostril, lips, ridged palate, scales. The rear end runs into the neck.
XE = 12
def face(x, y, z, T, B, W, E=eye(x, z), N=nostril(x, z), side=ss(.8, 1.8, abs(y)), pal=ss(.60, .40, abs(y) / W) * ss(B + 2.4, B + 1.1, z) * ss(-3, -8, x)) = side * (-1.0 * ss(1.25, .7, E) + .34 * gs((E - 1.42) / .26) - .20 * gs((E - 1.76) / .16) + .20 * gs((E - 2.1) / .2) - 1.5 * ss(1, .4, N) + RIM * gs((N - 1.3) / .3)) - (PD + .16 * sin(4 * x)) * pal + (1 - pal) * ss(1.3, 1.8, E) * ss(1.15, 1.6, N) * lerp(.35, 1, ss(XL + 1, XL + 6, x)) * rough(x, y, z, T, B)
def hit(x, c, ca, sa, T, B, W, R, r) = clamp(r - .85 * head(x, r * ca, c + r * sa, T, B, W), .1, R)
def hit3(x, c, ca, sa, T, B, W, R, r) = hit(x, c, ca, sa, T, B, W, R, hit(x, c, ca, sa, T, B, W, R, hit(x, c, ca, sa, T, B, W, R, r)))
def spot(x, c, ca, sa, T, B, W, r, y=r * ca, z=c + r * sa, f=head(x, y, z, T, B, W), nx=head(x + .15, y, z, top(x + .15), low(x + .15), wide(x + .15)) - f, ny=head(x, y + .15, z, T, B, W) - f, nz=head(x, y, z + .15, T, B, W) - f, m=max(.02, sqrt(nx * nx + ny * ny + nz * nz)), d=(face(x, y, z, T, B, W) * min(1, r / 2.5) - 1.0 * ss(XE - 2.4, XE, x)) / m) = (x + d * nx * ss(XE - .3, XE - 3, x), y + d * ny, z + d * nz)
def ringat(x, c, ca, sa, T, B, W) = spot(x, c, ca, sa, T, B, W, hit3(x, c, ca, sa, T, B, W, 24, hit3(x, c, ca, sa, T, B, W, 24, hit3(x, c, ca, sa, T, B, W, 24, 2))))
def ring(x, M, T=top(x), B=low(x), W=wide(x)) = [ringat(x, .5 * (B + T), cos(2 * pi * j / M), sin(2 * pi * j / M), T, B, W) for j in range(M)]
head_skin = seat(sheet([ring(XL + .002 + (XE - XL) * i / round(270 * Q) * (.4 + .6 * i / round(270 * Q)), round(400 * Q)) for i in range(round(270 * Q))], t=0, closed=true)) | mat("skin", color=(.32, .10, .07), roughness=.6)
''')
W('15_jaw', '''# with: skull
# Lower jaw, built shut and then opened; trough for the tongue between the tooth rows.
def jface(x, y, z, T, B, W, pal=ss(.62, .42, abs(y) / W) * ss(T - 2.4, T - 1.1, z) * ss(-4, -9, x)) = -PJ * pal + (1 - pal) * (lerp(.24 * tiles(x, y, z, 1.4, .9, 0, .3), .46 * tiles(x, y, z, 2.4, .9, 0, .3), ss(-20, -10, x)) + .05 * scales(x, y, z, .8) + .40 * gs((z - T + 1.2) / .95) * ss(XL + 2.5, XL + 4.5, x) * ss(-6, -11, x) * (pow(abs(sin(1.45 * x + 1)), .5) - .62))
def jhit(x, c, ca, sa, T, B, W, r) = clamp(r - .85 * blob(r * ca, c + r * sa, T, B, W, .05, .34), .1, 24)
def jhit3(x, c, ca, sa, T, B, W, r) = jhit(x, c, ca, sa, T, B, W, jhit(x, c, ca, sa, T, B, W, jhit(x, c, ca, sa, T, B, W, r)))
def jf(x, y, z) = blob(y, z, jtop(x), jlow(x), jwide(x), .05, .34)
def jspot(x, c, ca, sa, T, B, W, r, y=r * ca, z=c + r * sa, f=jf(x, y, z), nx=jf(x + .15, y, z) - f, ny=jf(x, y + .15, z) - f, nz=jf(x, y, z + .15) - f, m=max(.02, sqrt(nx * nx + ny * ny + nz * nz)), d=jface(x, y, z, T, B, W) * min(1, r / 2.5) / m) = (x + d * nx * ss(JE - 1, JE - 3.5, x), y + d * ny * ss(JE, JE - 2, x), z + d * nz * ss(JE, JE - 2, x))
def jring(x, M, T=jtop(x), B=jlow(x), W=jwide(x), c=.5 * (jtop(x) + jlow(x))) = [jspot(x, c, cos(2 * pi * j / M), sin(2 * pi * j / M), T, B, W, jhit3(x, c, cos(2 * pi * j / M), sin(2 * pi * j / M), T, B, W, jhit3(x, c, cos(2 * pi * j / M), sin(2 * pi * j / M), T, B, W, 2))) for j in range(M)]
jaw_skin = seat(gape(sheet([jring(XL + .802 + (JE - XL) * i / round(210 * Q) * (.4 + .6 * i / round(210 * Q)), round(330 * Q)) for i in range(round(210 * Q))], t=0, closed=true))) | mat("skin", color=(.32, .10, .07), roughness=.6)
''')
# horns: base, length and direction in the head's own space (jaw = 1: turned with the jaw); mirrored left and right
H = [((-5.5, 5.4, 11.0), (1.5, 8.2, 18.5), (17, 13.5, 21.5), (34, 12.5, 31), 3.1, 5, 0), ((-1.5, 7.8, 8.2), (5, 11.5, 12), (13.5, 15.5, 11.5), (22, 16.5, 15.5), 2.1, 4, 0),
     ((-.5, 9.0, 3.4), (4, 12.5, 4), (9, 14.8, 2), (15, 15, 2.8), 1.55, 3, 0), ((-3.5, 8.6, -3.6), (1, 12.2, -4.2), (5, 13.6, -6.4), (10.5, 13.4, -6.4), 1.35, 3, 1), ((-9, 7.6, -7.4), (-5.5, 10.2, -8.6), (-2.5, 11, -10.6), (1.5, 10.6, -11), 1.1, 2, 1),
     ((-15, 5.4, -7.4), (-12.5, 7.4, -8.8), (-10, 7.9, -10.4), (-7.2, 7.5, -10.8), .85, 2, 1), ((-33.6, 1.8, -7.6), (-33.2, 2.4, -9.6), (-31.8, 2.6, -11.4), (-29.6, 2.5, -12.6), .95, 2, 1), ((-28.8, 2.4, -7.2), (-28.4, 2.9, -8.8), (-27.2, 3.0, -10), (-25.6, 2.9, -10.8), .75, 2, 1),
     ((-19.6, 4.4, 9.2), (-19, 5, 10.8), (-17.8, 5.4, 11.7), (-16, 5.6, 12.3), .8, 2, 0), ((-16, 5.9, 10.8), (-15.2, 6.8, 12.8), (-13.6, 7.4, 14), (-11.4, 7.7, 14.8), .95, 2, 0), ((-11.6, 7.4, 12), (-10.4, 8.8, 14.2), (-8.2, 9.8, 15.6), (-5, 10.4, 16.6), 1.15, 2, 0)]
M_ = [((-30.8, 0, 7.6), (-30.8, 0, 10.4), (-29, 0, 12.2), (-26, 0, 13.4), 1.35, 3, 0), ((-25.6, 0, 7), (-25.4, 0, 8.6), (-24.2, 0, 9.8), (-22.6, 0, 10.4), .8, 2, 0), ((-20.6, 0, 8.2), (-20.3, 0, 9.8), (-19, 0, 11), (-17.2, 0, 11.8), .85, 2, 0), ((-14.8, 0, 11.6), (-14.4, 0, 13.6), (-13, 0, 15), (-10.8, 0, 16), .95, 2, 0), ((-9, 0, 13), (-8.4, 0, 15.4), (-6.6, 0, 17.2), (-3.8, 0, 18.4), 1.1, 2, 0), ((-3, 0, 12.2), (-2.2, 0, 15), (0, 0, 17.4), (3.2, 0, 19), 1.2, 2, 0)]
txt = '''# with: skull beam
# Horns and spikes of the head: rods along curves, with growth rings, seated on the head or on the open jaw.
def hr(u, r, k) = r * pow(max(0, 1 - .99 * u), .80) * (1 + .055 * ss(.95, .45, u) * sin(2 * pi * k * 4.2 * pow(u, .82)) + .02 * sin(2 * pi * k * 13 * u)) + .035
def hornpt(u, a, r, k, x0, y0, z0, x1, y1, z1, x2, y2, z2, x3, y3, z3) = rod(u, cos(a), sin(a), x0, y0, z0, x1, y1, z1, x2, y2, z2, x3, y3, z3, .12, .97, .2, hr(u, r, k) * (1 + .03 * sin(7 * a + 9 * u)))
def horn(s, r, k, x0, y0, z0, x1, y1, z1, x2, y2, z2, x3, y3, z3, N=round((14 + 30 * k) * Q), M=round((18 + 12 * r) * Q)) = sheet([[hornpt(i / (N - 1), 2 * pi * j / M, r, k, x0, s * y0, z0, x1, s * y1, z1, x2, s * y2, z2, x3, s * y3, z3) for j in range(M)] for i in range(N)], t=0, closed=true) | mat("horn", color=(.3, .24, .18), roughness=.4)
'''
k = 0
for lst, sides_ in ((H, (-1, 1)), (M_, (1,))):
    for a in lst:
        for s_ in sides_: k += 1; txt += f'horn_{k} = seat({"gape(" if a[6] else ""}horn({s_}, {a[4]}, {a[5]}, {f4(a[0], a[1], a[2], a[3])}){")" if a[6] else ""})\n'
W('16_horns', txt)
random.seed(4); up = [(-36.4, .62), (-35.0, .95), (-33.0, 1.32), (-30.8, .92), (-28.9, .66), (-27.1, .78), (-25.3, .95), (-23.5, 1.02), (-21.7, .88), (-20.0, .76), (-18.4, .66), (-16.9, .56), (-15.5, .48)]; dn = [(-35.6, .6), (-34.2, .92), (-32.0, .8), (-30.0, 1.12), (-28.0, .72), (-26.2, .7), (-24.4, .78), (-22.6, .72), (-20.9, .64), (-19.3, .56), (-17.8, .5)]
TU, TL = [[(round(a + random.uniform(-.15, .15), 2), sd, round(b * random.uniform(.9, 1.1), 3)) for sd in (-1, 1) for a, b in l] for l in (up, dn)]
W('17_teeth', f'''# with: skull digits
# x along the jaw, side, size. Each tooth stands on the inner edge of the lip and leans slightly outwards.
TU = {TU}
TL = {TL}
_up = spike(4.6, .82, -.20, .8, round(26 * Q), round(26 * Q)) | rot(180, 0, 0) | mat("tooth", color=(.7, .62, .45), roughness=.3)
_dn = spike(4.6, .82, -.20, .8, round(26 * Q), round(26 * Q)) | mat("tooth", color=(.7, .62, .45), roughness=.3)
teeth_up = inst(_up, at=[world(x, s * .74 * wide(x), lipz(x, low(x), top(x)) + .85 + 1.5 * ss(-32.5, -36, x)) for (x, s, k) in TU], rot=[(-8 * s, HP, HY) for (x, s, k) in TU], scale=[(k, k, k) for (x, s, k) in TU])
teeth_low = inst(_dn, at=[jworld(x, s * .74 * jwide(x), lipz(x, jtop(x), jlow(x)) - .8) for (x, s, k) in TL], rot=[(-7 * s, HP - G, HY) for (x, s, k) in TL], scale=[(k, k, k) for (x, s, k) in TL])
''')
import preview; L_ = preview.load(['lib.sculta', 'skull.sculta']); y_ = np.linspace(0, 14, 1401); EY = float(y_[np.argmax(L_['head'](EX, y_, EZ, L_['top'](EX), L_['low'](EX), L_['wide'](EX)) > 0)]); EC = EY + .30 - ER; print('eye surface', EY)
open('skull.sculta', 'a').write(f'# middle and radius of the eye, for paint.py\nEYE = [{f4(EX, EC, EZ, ER)}]\n')
W('13_mouth', f'''# with: skull beam
# Eyes, tongue with its forked tip, and the soft skin in the corners of the mouth. gx, gz = a point of the shut jaw after it has opened.
eye_left = seat(icosphere({ER}, 5) | move({EX}, {-EC:.3f}, {EZ})) | mat("eye", color=(.6, .35, .05), roughness=.05)
eye_right = seat(icosphere({ER}, 5) | move({EX}, {EC:.3f}, {EZ})) | mat("eye", color=(.6, .35, .05), roughness=.05)
def gx(x, z, g=-G * pi / 180) = GX + cos(g) * (x - GX) + sin(g) * (z - GZ)
def gz(x, z, g=-G * pi / 180) = GZ - sin(g) * (x - GX) + cos(g) * (z - GZ)
def web(u, v, s, a=lerp(-1, -11.5, pow(u, .5)), b=lerp(0, -13, pow(u, 1.2)), w=4 * v * (1 - v)) = (lerp(a, gx(b, jtop(b) - 2.2), v) + 4.2 * u * w, s * (lerp(.80 * wide(a), lerp(.84, .80, u) * jwide(b), v) - .8 * u * w + .22 * min(1, 2.5 * u) * sin(12 * u + 1.2 * sin(4 * v)) * w), lerp(low(a) + 2.8, gz(b, jtop(b) - 2.2), v))
def side(s) = seat(sheet([[web(i / 30, j / 24, s) for j in range(25)] for i in range(31)], t=.6)) | mat("cheek", color=(.30, .09, .07), roughness=.4)
cheek_left = side(-1)
cheek_right = side(1)
def tonguept(u, a, w=(.52 * jwide(lerp(-5, TX, u)) * (1 - .52 * ss(.55, 1, u))) * sqrt(min(1, (1.004 - u) / .05)), h=(1.25 - .55 * u) * sqrt(min(1, (1.004 - u) / .05)), x=lerp(-5, TX, u)) = (x, w * cos(a), jtop(x) - .6 * PJ + 2.8 * sin(pi * u) * u + 1.9 * u * u + h * sin(a) - .45 * h * gs(w * cos(a) / .6) * max(0, sin(a)) + .05 * sin(5 * x + 3 * cos(a)))
def fork(s, N=round(40 * Q), M=round(26 * Q), z=jtop(TX) + 1.05) = sheet([[rod(i / (N - 1), cos(2 * pi * j / M), sin(2 * pi * j / M), TX + 2, s * .7, z - .1, TX - 1, s * .8, z + .5, TX - 3.6, s * 1.5, z + 1.6, TX - 6.6, s * 2.6, z + 1.5, 0, 1, .1, .82 * pow(max(0, 1 - .98 * i / (N - 1)), .6) + .03) for j in range(M)] for i in range(N)], t=0, closed=true)
def lay(m) = seat(gape(m)) | mat("mouth", color=(.45, .15, .13), roughness=.3)
tongue = lay(sheet([[tonguept(i / (round(80 * Q) - 1), 2 * pi * j / round(80 * Q)) for j in range(round(80 * Q))] for i in range(round(80 * Q))], t=0, closed=true))
fork_left = lay(fork(-1))
fork_right = lay(fork(1))
''')
