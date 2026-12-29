"""The goalkeepers' kits: one colour from neck to sock, long sleeves, gloves, and only the club's crest and the maker's mark in front.
  keeper('b99', MATS, 'kpgreen', front, leg, no=..., )       called by each club's own file"""
from duel.ace import *
from duel import ace as ac

# ---- one colour for each club, far from its own shirts and from the other keepers: light, base, shadow, deepest
MATS.update(kpgreen=('#6fd08c', '#2b9a58', '#176238', '#0a3019'), kpgreen2=('#4aa86a', '#1d7442', '#104a29', '#072413'), kpyellow=('#ffe98a', '#f2c327', '#b58713', '#5e4408'), kpyellow2=('#f0c84c', '#cf9d14', '#93690a', '#4a3405'), kpviolet=('#b490e6', '#7a4bbd', '#4c2b80', '#251344'), kpviolet2=('#8c62c8', '#593292', '#371c60', '#1b0c32'),
            kporange=('#ffab6c', '#ee6a22', '#ab4210', '#581f06'), kporange2=('#e2854a', '#c04c12', '#82300a', '#431703'), kppink=('#ffb3d0', '#ee6aa0', '#a93c6c', '#561a36'), kppink2=('#ea86b0', '#c44a7e', '#842b52', '#431327'))
KIT = {}


def flat(art, mats):
    """the same print in other colours: {old: new}"""
    return [(P_, mats.get(c, c)) for P_, c in art]


def big(art, k=1.35, dx=0., dy=0.):
    """a badge made larger about its own middle, and moved"""
    q = np.vstack([q for P_, _ in art for q in P_]); c = (q.min(0) + q.max(0)) / 2; return [([(q - c) * k + c + [dx, dy] for q in P_], m) for P_, m in art]


class KeepBody(AceBody):
    def torso(self):
        """plain cloth; the only cut is a darker panel down each side"""
        rn.KitBody.torso(self); k = self.k; hw = .168 * self.m * self.b['chest']; dark = KIT[self.char]['dark']
        def side(t, p, q): x, z, y = self.loc(q); return (np.abs(x) > np.interp(z / k, [-.42, -.30, -.18, -.12], [.86, .86, .88, .92]) * hw) & (z < -.115 * k)
        for i in range(len(self.c.name)):
            if self.c.lab[i] == 'torso' and self.c.mat[i] == self.sp['cloth']: self.c.rule[i] = [(side, dark)] + list(self.c.rule[i] or [])
        self.deco = [d for d in self.deco if not (d['kind'] in ('shard', 'cutsh', 'poly') and self.c.lab[d['prim']] == 'torso')]

    def collar(self): rn.KitBody.collar(self); self.c.mat[self.prim['col']] = KIT[self.char]['dark']
    def arm(self, s): n0 = len(self.deco); rn.KitBody.arm(self, s); u = self.prim['ua' + s]; self.deco[n0:] = [d for d in self.deco[n0:] if not (d['kind'] == 'shard' and d['prim'] == u)]      # dark chips by the armpit look like dirt on a bright shirt

    def legs(self):
        rn.KitBody.legs(self); dark = KIT[self.char]['dark']
        for s in 'LR': i = self.prim['st' + s]; r = self.c.rule[i]; self.c.rule[i] = [r[0], (lambda t, p, q: np.abs(wrap(p - PI / 2)) < .30, dark)]

    def prints(self): k = KIT[self.char]; return (1, k['front']), (-1, k['back'](KITS[self.char]))
    def leg_prints(self): return KIT[self.char]['legs'](KITS[self.char])


def keeper(n, col, front, back, legs, glove='kitwhite', boot=None):
    """dress player n as a goalkeeper: front = the prints, back(no) = the number, legs(no) = the prints on the shorts"""
    KIT[n] = dict(front=front, back=back, legs=legs, dark=col + '2'); BODY[n] = KeepBody
    figure.SPEC[n].update(cloth=col, shorts=col, sock=col, trim=col + '2', long=1, glove=glove, **(dict(boot=boot) if boot else {}))
