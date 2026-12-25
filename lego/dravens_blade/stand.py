"""Display stand: base and a column whose side studs grip the back of the blade. 5 bricks high = 6 studs, so every row lines up.
World: x right, y down, z away from the viewer (LDraw). Part = (name, colour, x, y, z, turn about y)."""
from solve import *; from ldraw import info
BLACK, WHITE, LBG, DBG = 0, 15, 71, 72
def stand(nt=1):
    S = []; add = lambda p, c, x, top, z, r=0, g='stand': S.append(dict(p=p, c=c, pos=(x * 20, top - info(p)['y0'] if info(p)['y1'] > 1 else top, z * 20), turn=r, g=g))
    base = 172                                                                                # top of the base plates
    for z in (-4, 4): add('92438', BLACK, 0, base + 8, z)
    for k, x in enumerate((-6, -2, 2, 6)): add('3029', BLACK, x, base, -2 if k % 2 else 2, 90); add('3031', BLACK, x, base, 6 if k % 2 else -6)
    top = base - 24; k = 0
    while top >= -620:
        side = (top + 20) % 120 == 0; low = top > -20
        if side:
            add('11211', BLACK, 0, top, .5); add('3004', BLACK, 0, top, 1.5)
        else: add('3001' if low else '3003', BLACK, 0, top, 2 if low else 1, 90 if low else 0)
        top -= 24
    add('3068b', BLACK, 0, -628, 1); add('3068b', BLACK, 0, -4 + 0 - 24 + 0 + 0, 3) if False else None
    # rim of slopes, low side out (part origin is at its bottom)
    def sl(p, x, z, d, c=BLACK): S.append(dict(p=p, c=c, pos=(x * 20, base, z * 20), turn=d, g='stand'))
    for x in range(-8, 8): sl('54200', x + .5, -7.5, 0, DBG if x % 4 == 1 else BLACK); sl('54200', x + .5, 7.5, 180, DBG if x % 4 == 1 else BLACK)
    for z in range(-7, 7): sl('54200', -7.5, z + .5, 90, DBG if z % 4 == 1 else BLACK); sl('54200', 7.5, z + .5, 270, DBG if z % 4 == 1 else BLACK)
    for x in (-7.5, 7.5):                                                                     # corner posts
        for z in (-7.5, 7.5):
            S[:] = [q for q in S if not (q['p'] == '54200' and q['pos'][0] == x * 20 and q['pos'][2] == z * 20)]
            add('3005', BLACK, x, base - 24, z); add('4589', WHITE, x, base - 48, z)
    # plinth: buttress bricks around the foot of the column, two steps high on the sides
    pl = set()
    def br(p, x, top, z, r, c=BLACK): S.append(dict(p=p, c=c, pos=(x * 20, top, z * 20), turn=r, g='stand'))
    for z in range(4): br('3040b', 1.5, base - 24, z + .5, 270); br('3040b', -1.5, base - 24, z + .5, 90)
    for x in (-.5, .5): br('3040b', x, base - 24, -.5, 0); br('3040b', x, base - 24, 4.5, 180) if False else None
    pl = {(x, z) for x in (1, 2, -2, -3) for z in range(4)} | {(x, z) for x in (-1, 0) for z in (-1, -2)}
    col = {(x, z): LBG if (x in (-6, 5) and -6 <= z <= 5) or (z in (-6, 5) and -6 <= x <= 5) else DBG for x in range(-7, 7) for z in range(-7, 7) if not (-1 <= x < 1 and 0 <= z < 4) and (x, z) not in pl}
    return S, col, base
