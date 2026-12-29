"""Who is who: the name and position of every player of the five clubs, as given by the owner, and the lettering of the name on the shirt.
  NAMES['u19'] -> ('Tanaka', 'Forward')        find('ubers', 'Tanaka') -> 'u19'
To change a name or a position, change it here: shirts, sheets and the film helper all read this list."""
import functools
import numpy as np

_T = lambda pre, txt: {pre + k: (n, p) for k, n, p in (q.strip().split(' ', 2) for q in txt.strip().splitlines())}
TEAM = dict(
    munchen=_T('b', """00 Neru Right-back
        01 Bachman Goalkeeper
        02 Mensah Centre-back
        03 Sachs Left-back
        04 Ndiaye Right-back
        05 Grim Left winger
        06 Birkenstock Centre-back
        07 Ali Defensive midfielder
        08 Ness Attacking midfielder
        09 Noa Striker
        10 Kaiser Striker
        11 Isagi Forward / right midfielder
        13 Gesner Forward / midfielder
        15 Yukimiya Left-back / left winger
        16 Kurona Right-back
        20 Schneider Midfielder
        22 Raichi Defensive midfielder
        23 Hiori Right-back / attacking midfielder
        50 Kunigami Striker / defensive midfielder
        69 Kiyora Left-back
        76 Igarashi Full-back
        99 Gagamaru Goalkeeper"""),
    pxg=_T('p', """01 Renoir Goalkeeper
        03 Gabon Centre-back
        04 Michelin Centre-back
        06 Charles Attacking midfielder
        08 Chapa Centre-back
        09 Rin Striker
        10 Loki Striker
        20 Tokimitsu Defensive midfielder
        27 Karasu Defensive midfielder
        29 Zantetsu Right wing-back
        33 Cho Left winger
        59 Endoji Forward
        77 Nanase Left wing-back
        98 Yuzu Forward
        99 Shidou Striker"""),
    city=_T('c', """01 Rook Goalkeeper
        02 Damon Centre-back
        03 Busby Centre-back
        04 Young Centre-back
        05 Driver Defensive midfielder
        06 Swift Right wing-back
        07 Chris Striker
        08 Arthur Left wing-back
        09 Agi Centre-forward
        11 Nagi Forward / right winger
        14 Reo Central midfielder
        17 Hiiragi Forward
        20 Niou Centre-back
        30 Wanima Forward
        36 Nishioka Forward
        44 Chigiri Left winger
        51 Saramadara Forward
        72 Tsunzaki Forward"""),
    ubers=_T('u', """01 Canali Goalkeeper
        02 Lorenzo Centre-back
        04 Abdi Left wing-back
        05 Drago Defensive midfielder
        06 Rico Right wing-back
        08 Peron Defensive midfielder
        10 Snuffy Striker / defensive midfielder
        13 Barou Striker
        17 Aryu Centre-back
        18 Sendou Attacking midfielder / forward
        19 Tanaka Forward
        21 Ishikari Forward
        23 Aiku Centre-back
        25 Niko Defensive midfielder
        50 Fukaku Goalkeeper
        55 Shiguma Forward"""),
    barcha=_T('f', """01 Moro Goalkeeper
        02 Ruiz Centre-back
        03 Urzaiz Centre-back
        04 Gomez Central midfielder
        05 So Left-back
        06 Espesso Defensive midfielder
        07 Bos Right-back
        08 Bachira Centre-forward
        09 Lara Left winger
        10 Picasso Central midfielder
        13 Otoya Right winger
        16 Darai Left-back
        19 Bunny Forward
        20 Sokura Forward
        22 Hayate Defensive midfielder
        31 Himizu Forward
        32 Haiji Forward
        33 Wakatsuki Defensive midfielder
        35 Kitsunezato Right winger
        87 Lavinho Striker"""))
ALIAS = dict(b11='ace', b23='m23', b50='m50', p99='m9', c11='m11')                              # five players have their own files and code names
for _t in TEAM.values():
    for _k in [k for k in _t if k in ALIAS]: _t[ALIAS[_k]] = _t.pop(_k)
NAMES = {k: v for t in TEAM.values() for k, v in t.items()}
KEEPERS = {k for k, v in NAMES.items() if v[1] == 'Goalkeeper'}


def find(team, name):
    """the code name of a player by the name on the shirt; None if there is no such player"""
    return next((k for k, (n, _) in TEAM[team].items() if n.lower() == str(name).strip().lower()), None)


# ---- the back of a shirt: the name above, the number below it, in the kit's own lettering colour and rim
CAP, HALF, TOP_, BOX = 62., 192., 256., (350., 586.)                                            # height of the letters, half the longest line, its top; top and foot of the number (units of one shirt pixel, middle x = 548)
FIT = dict(b=(158., 14.), p=(172., 16.), ace=(158., 14.), m23=(158., 14.), m50=(132., 16.), m9=(172., 16.))      # kits whose shoulder seams come close: half the longest line, how much lower everything sits (by player, or by the club's letter)
LOW = dict(u17=52.)                                                                              # long hair on the back: lower still
@functools.lru_cache(None)
def _name(t, rim, HALF=HALF):
    from PIL import ImageFont
    from duel.nine import _mask, _outer
    from duel.snow import _f
    font = _f('ExtraBold'); f = ImageFont.truetype(font, 240); s = ' '.join([t]).upper(); w = lambda q: f.getbbox(q)[2] - f.getbbox(q)[0]; h = f.getbbox('H')[3] - f.getbbox('H')[1]
    k = CAP / h; half = w(s) * k * 1.06 / 2
    if half > HALF: sq = max(HALF / half, .74); half *= sq; k *= min(1., HALF / half); half = min(half, HALF)      # a long name: narrower letters first, then smaller ones
    b = f.getbbox(s); y0 = TOP_ + CAP / 2 - h * k / 2; box = (548 - half, 548 + half, y0 + (b[1] - f.getbbox('H')[1]) * k, y0 + (b[3] - f.getbbox('H')[1]) * k)
    return _mask(s, *box, 0, font), _outer(_mask(s, *box, 5., font)) if rim else None


def back(char, art):
    """the kit's own number, moved down to make room, with the name over it"""
    if char not in NAMES: return art
    y = np.concatenate([q[:, 1] for P_, _ in art[-1:] for q in P_]); y0, y1 = y.min(), y.max(); k = min(1., (BOX[1] - BOX[0]) / (y1 - y0)); half, dy = FIT.get(char, FIT.get(char[0] if char not in ALIAS.values() else '', (HALF, 0.))); half, dy = (HALF, 0.) if char in KEEPERS else (half, dy); dy = LOW.get(char, dy)
    mv = lambda q: np.c_[548 + (q[:, 0] - 548) * k, BOX[0] + dy + (q[:, 1] - y0) * k]; dn = lambda P_: [q + [0, dy] for q in P_]
    let, rim = _name(NAMES[char][0], len(art) > 1, half); return ([(dn(rim), art[0][1])] if rim else []) + [(dn(let), art[-1][1])] + [([mv(q) for q in P_], c) for P_, c in art]
