"""Club kits: Bayern (red, 6), Manchester City (sky blue, 9) and Dortmund (yellow and black, 9), redrawn in this style: no sponsor, no maker's mark.
A badge is traced from the owner's own drawing in .mm/badges/NAME.png (left out of the repository); without the file the shirt simply has no badge.
  figure(name, club) -> Fig;  python -m duel.clubkits sheet"""
from duel.national import *
from duel import national as nat, arena as ar_, likeness
import os, sys, functools, time, cv2

MATS.update(byred=('#f4574c', '#d0192c', '#7e1030', '#440a1c'), bydeep=('#d93a3c', '#b31227', '#6a0d2a', '#3a0818'), mcsky=('#c3e8fb', '#7cc0ea', '#4a82b4', '#274a72'), mcnavy=('#40578f', '#1c2c5b', '#111b3c', '#080d20'),
            dyel=('#fff27a', '#ffdd12', '#c08d14', '#5c420c'), dblk=('#4a4a5a', '#1d1d25', '#101016', '#08080c'), gauze=('#ffffff', '#fbf9ff', '#cfcadf', '#8d88a4'))
CLUB = dict(bayern=dict(cloth='byred', shorts='byred', trim='kitwhite', sock='byred', snug=.82, num='kitwhite', leg='kitwhite', side='kitwhite', badge='bayern', collar='kitwhite', cuff=[(.93, 1.0005, 'kitwhite')], rings=((.05, .10, 'kitwhite'),)),
            city=dict(cloth='mcsky', shorts='kitwhite', trim='mcnavy', sock='mcsky', snug=.78, num='mcnavy', leg='mcnavy', side='mcsky', badge='man_city', collar='mcnavy', cuff=[(.93, 1.0005, 'mcnavy')], rings=((.05, .09, 'mcnavy'), (.09, .13, 'kitwhite'))),
            bvb=dict(cloth='dyel', shorts='dblk', trim='dblk', sock='dyel', snug=.78, num='dblk', leg='dyel', side='dyel', badge=None, collar='dblk', cuff=[(.86, 1.0005, 'dblk')], rings=((.05, .11, 'dblk'), (.17, .23, 'dblk'))))
SHIRT_NAME = dict(haaland='HAALAND', kimmich='KIMMICH')


@functools.lru_cache(8)
def badge(n):
    """a picture -> polygons by colour, in thousandths of a body, v up, 84 across"""
    p = f'.mm/badges/{n}.png'
    if not n or not os.path.exists(p): return []
    a = cv2.resize(cv2.imread(p, -1), (720, 720), interpolation=cv2.INTER_AREA); al = a[..., 3] > 127; px_ = a[al][:, :3].astype(np.float32); cv2.setRNGSeed(3); _r, lab, cen = cv2.kmeans(px_, 6, None, (3, 30, .5), 2, cv2.KMEANS_PP_CENTERS); L = np.full(al.shape, -1); L[al] = lab[:, 0]; y, x = np.nonzero(al); c0 = np.array([(x.min() + x.max()) / 2, (y.min() + y.max()) / 2]); k = 84. / max(np.ptp(x), np.ptp(y)); out_ = []
    def polys(m): cs, _ = cv2.findContours(m.astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); return [(cv2.approxPolyDP(c, .9, True)[:, 0] - c0) * [k, -k] for c in cs if cv2.contourArea(c) > 14]
    for i in [-1] + sorted(range(6), key=lambda i: -(L == i).sum()):
        m = al if i < 0 else cv2.dilate(cv2.medianBlur((L == i).astype(np.uint8), 3), np.ones((3, 3), np.uint8)); q = polys(m); b, g, r = cen[i] if i >= 0 else (14, 13, 13); nm = f'bdg_{n}_{i}'; h = lambda s: '#%02x%02x%02x' % tuple(int(np.clip(v * s, 0, 255)) for v in (r, g, b)); MATS[nm] = (h(1.08), h(1.), h(.66), h(.4)); q and out_.append((q, nm))
    return out_


class ClubBody(nat.NatBody):
    def torso(self):
        rn.KitBody.torso(self); self.deco = [d for d in self.deco if not (d['kind'] in ('shard', 'cutsh', 'poly') and self.c.lab[d['prim']] in ('torso', 'collar'))]
        if self.sp['club'] == 'bvb':                                                           # black shoulders
            def yoke(t, p, q): x, z, y = self.loc(q); return z / self.k > .232 - .34 * np.maximum(np.abs(x) / self.k - .055, 0)
            for i in range(len(self.c.name)):
                if self.c.lab[i] == 'torso' and self.c.mat[i] == self.sp['cloth']: self.c.rule[i] = [(yoke, 'dblk')] + list(self.c.rule[i] or [])
    def collar(self): rn.KitBody.collar(self); self.c.mat[self.prim['col']] = CLUB[self.sp['club']]['collar']
    def arm(self, s):
        rn.KitBody.arm(self, s); i = self.prim['sl' + s]; self.c.rule[i] = [(lambda t, p, q: t > 1.0005, 'inside')] + [((lambda t, p, q, a=a, b=b: (t > a) & (t <= b)), m) for a, b, m in CLUB[self.sp['club']]['cuff']]
    def legs(self):
        rn.KitBody.legs(self); K = CLUB[self.sp['club']]
        for s in 'LR':
            i = self.prim['st' + s]; self.c.rule[i] = self.c.rule[i][:-1] + [(lambda t, p, q: np.abs(wrap(p - PI / 2)) < .15, K['side'])]
            if self.sp.get('bandage') and s == 'R':                                            # wrapped round the knee
                n = self.c.name; th, sn = self.prim['thR'], self.prim['snR']; self.c.rule[th] = [(lambda t, p, q: t > .70, 'gauze')] + list(self.c.rule[th] or []); self.c.rule[sn] = [(lambda t, p, q: t < .17, 'gauze')] + list(self.c.rule[sn] or [])
                for j, q in enumerate(n):
                    if q == 'kneeR': self.c.mat[j] = 'gauze'
                self.deco = [d for d in self.deco if d.get('prim') not in (th, sn)]
                for t0 in (.76, .84, .92): self.line(th, [t0, t0 + .035, t0], [-1.2, 0, 1.2], .9, pri=0)
                for t0 in (.05, .11): self.line(sn, [t0, t0 - .03, t0], [-1.2, 0, 1.2], .9, pri=0)
            self.c.rule[self.prim['sk' + s]] = [((lambda t, p, q, a=a, b=b: (t > a) & (t < b)), m) for a, b, m in K['rings']]


class _ClubDraw(nat._NatDraw):
    def decals(s):
        B = s.B
        if not isinstance(B, ClubBody): return super().decals()
        super(rn._KitDraw, s).decals(); sk = B.sk; k = B.k; K = CLUB[B.sp['club']]; no = WHO[B.char]['no']
        if s.ink_only or s.px < 60: return
        den = lambda P_: figure.resample2(np.vstack([P_, P_[:1]]), 5.); flip = nat.flip; w = 29 if len(no) > 1 else 17; W2 = 104 if len(no) > 1 else 60; t = SHIRT_NAME.get(B.char, ''); L = min(118, 15.5 * len(t)); facing = sk.Rc[:, 1] @ unit(s.cam.eye - sk.chest)
        if B.sp['club'] == 'bayern' and s.px > 90 and abs(facing) > .14:                        # tone-on-tone stripes in the red cloth
            sd = 1 if facing > 0 else -1
            for x in np.arange(-.15, .16, .042): z = np.linspace(-.44, .20, 40); s.on_([s.cam.project(B.at(np.r_[np.full(40, x), np.full(40, x + .017)] * k, np.r_[z, z[::-1]] * k, sd))[0]], (K['cloth'],), 'bydeep')
        on = lambda P_, x, z, q=1.: [np.asarray(p) * q + [x, z] for p in P_]
        for side, art in ((1, [(on(P_, 66, 58, .92), c) for P_, c in (badge(K['badge']) if s.px > 110 else badge(K['badge'])[:3])] + [(flip(nat._text(no, -w, w, -36, 36), 0, -40), K['num'])]), (-1, ([(flip(nat._text(t, -L, L, -16, 16), 0, 138), K['num'])] if t else []) + [(flip(nat._text(no, -W2, W2, -92, 92), 0, 8), K['num'])])):
            if facing * side < .14: continue
            for polys, col in art: s.on_([s.cam.project(B.at(-q[:, 0] * .001 * k * side, q[:, 1] * .001 * k, side))[0] for q in (map(den, polys) if len(polys[0]) < 30 else polys)], (K['cloth'], 'dblk') if B.sp['club'] == 'bvb' and side < 0 else (K['cloth'],), col)
        leg, sg = 'L', -1; polys = flip(nat._text(no, -14, 14, -26, 26), 0, 0); hip, kn = sk.hip[leg], sk.kn[leg]; ta = unit(kn - hip); e1 = unit(sk.e1l[leg] - ta * (sk.e1l[leg] @ ta)); rt = unit(np.cross(e1, -ta)); lm = B.m * B.b['limb']; o = hip + ta * np.linalg.norm(kn - hip) * .50; r = .104 * lm
        rt = rt if rt @ sk.Rp[:, 0] > 0 else -rt; n = unit(e1 + rt * sg * .30)
        if n @ unit(s.cam.eye - o) < .2 or not s.vis((o + n * r)[None], B.prim['st' + leg], .06)[1][0]: return
        P_ = []
        for q in map(den, polys): x = -q[:, 0] * .001 * k + sg * .030 * k; P_.append(s.cam.project(o + rt * x[:, None] - ta * (q[:, 1] * .001 * k)[:, None] + e1 * (np.sqrt(np.maximum(r * r - x * x, 0)))[:, None])[0])
        s.on_(P_, (B.sp['shorts'],), K['leg'])


_B1 = figure.Body
figure.Body = lambda char, *a, **k: (ClubBody if len(a) > 3 and (a[3] or {}).get('club') else _B1)(char, *a, **k); figure._Draw = _ClubDraw


@functools.lru_cache(16)
def club_spec(n, club): return dict({q: CLUB[club][q] for q in ('cloth', 'shorts', 'trim', 'sock', 'snug')}, club=club, stripe=None, over=1, long=0)
def dressed(n, club, **k): return rn.Fig(n, spec=dict(club_spec(n, club), **k), seed=ar_.SEED.get(n, 11))
for _k in CLUB.values(): badge(_k['badge'])                                                    # their colours have to be known before anything is drawn
