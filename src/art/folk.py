# People and animals. They look to -y. Every part hangs on a bone; the game turns the bones.
# people: 0 body, 1 head, 2 left arm (+x), 3 right arm (-x), 4 left leg, 5 right leg, 6 tool in the right hand, 7 load
# animals: 0 body, 1 head, 2 tail, 3 4 front legs (+x, -x), 5 6 hind legs, 7 jaw
from kit import *
from parts import *
from models import ALL, model
from models4 import lerp_
WHITE = (1, 1, 1); FURC = hexc('e9dcc6'); DARK = hexc('2b2422')
PIV = {0: (0, 0, .62), 1: (0, 0, 1.2), 2: (.27, 0, 1.1), 3: (-.27, 0, 1.1), 4: (.12, 0, .56), 5: (-.12, 0, .56), 6: (-.36, -.06, .68), 7: (0, -.42, .86)}
B = dict(bones=True, ground=False, reach=.7, ao=.75)
def folk(name, **k):
    def deco(fn): ALL[name] = ((lambda m: (setattr(m, 'pivot', PIV), fn(m))), {**B, **k}); return fn
    return deco
def limbs(m, sleeve='coat', leg='coat2', boot=hexc('5a4030'), mitt=None, r=.105, cuff=True, bootfur=False):
    for s_, a, l in ((1, 2, 4), (-1, 3, 5)):
        with m.on(a):
            m.loft([((s_ * .245, .0, 1.13), .075, .075), ((s_ * .285, 0, 1.06), r, r * 1.02), ((s_ * .325, -.02, .9), r * .98, r), ((s_ * .355, -.045, .76), r * .92, r * .95)], 9, sleeve, WHITE)
            if cuff: m.lathe([(r * .9, -.035), (r * 1.18, -.02), (r * 1.2, .02), (r * .95, .04)], 9, s_ * .357, -.05, .745, 'fur', FURC, rx=10, ry=s_ * -10, cap=False)
            m.ball(.088, s_ * .366, -.062, .665, 2, sx=.86, sy=1.0, sz=1.12, mat='coat2' if not mitt else 'plain', col=mitt or WHITE, sharp=80); m.ball(.036, s_ * .325, -.115, .68, 1, sz=1.3, mat='coat2' if not mitt else 'plain', col=mitt or WHITE, sharp=80)
        with m.on(l):
            m.loft([((s_ * .118, 0, .60), .108, .115), ((s_ * .122, 0, .42), .1, .108), ((s_ * .125, 0, .25), .092, .1)], 9, leg, WHITE, cap=False)
            m.loft([((s_ * .125, 0, .30), .108, .115), ((s_ * .125, 0, .27), .112, .118), ((s_ * .126, -.004, .12), .098, .11), ((s_ * .127, -.02, .04), .1, .13)], 9, 'plain', boot, cap=False); m.ball(.105, s_ * .128, -.075, .045, 2, sx=.92, sy=1.5, sz=.72, mat='plain', col=boot, sharp=80, flat=-.5); m.box(.2, .32, .035, s_ * .128, -.07, -.005, 'plain', mix(boot, (0, 0, 0), .55), bev=.015, var=0)
            if bootfur: m.lathe([(.1, -.03), (.128, -.015), (.128, .02), (.1, .035)], 9, s_ * .125, 0, .3, 'fur', FURC, cap=False)
def coat(m, prof, seg=16, hem=True, collar=True, front=True, sy=.86):
    with m.on(0):
        v = lambda r, z: (r, z); p = m.lathe(prof, seg, 0, 0, 0, 'coat', WHITE, cap=False, sharp=80, var=0); p.v = [V((q.x, q.y * sy, q.z)) for q in p.v]
        if hem: r, z = prof[0]; h = m.lathe([(r * .93, -.03), (r * 1.09, -.035), (r * 1.13, .015), (r * 1.06, .06), (r * .98, .07)], seg, 0, 0, z, 'fur', FURC, cap=False, sharp=80); h.v = [V((q.x, q.y * sy, q.z)) for q in h.v]
        if front: m.tube([(0, -r * sy * 1.0 + .006, z) for r, z in prof[:-1]], [.036] * (len(prof) - 2) + [.03], 7, 'fur', FURC, sharp=80)
        if collar: c = m.lathe([(.15, -.05), (.225, -.03), (.235, .03), (.19, .08), (.13, .09)], 13, 0, 0, 1.17, 'fur', FURC, cap=False, sharp=80); c.v = [V((q.x, q.y * .9, q.z)) for q in c.v]
def belt(m, r, z, sy=.86, col=hexc('4a3226')):
    with m.on(0): b = m.lathe([(r, -.035), (r * 1.05, -.03), (r * 1.05, .03), (r, .035)], 16, 0, 0, z, 'plain', col, cap=False); b.v = [V((q.x, q.y * sy, q.z)) for q in b.v]; m.box(.11, .035, .09, 0, -r * sy * 1.06, z - .045, 'gold', BRASS, bev=.015, var=0)
@folk('body1')
def _(m): coat(m, [(.335, .42), (.33, .5), (.29, .7), (.265, .85), (.262, 1.0), (.235, 1.12), (.13, 1.2)]); limbs(m); belt(m, .278, .82)                                       # long parka
@folk('body2')
def _(m):                                                             # short jacket, pack on the back
    coat(m, [(.285, .60), (.29, .66), (.275, .8), (.268, 1.0), (.235, 1.12), (.13, 1.2)], front=False); limbs(m, bootfur=True)
    with m.on(0): m.ball(.24, 0, .02, .58, 2, sz=.6, mat='coat2', col=WHITE, sharp=80); [m.box(.05, .03, .1, 0, -.25, .72 + q * .13, 'gold', BRASS, bev=.015, var=0) for q in range(3)]; m.box(.36, .2, .42, 0, .3, .72, 'cloth', hexc('8a6a44'), bev=.06, var=0, extra=0); m.box(.3, .1, .16, 0, .42, .76, 'cloth', hexc('74583a'), bev=.04, var=0, extra=0); m.lathe([(.075, -.24), (.085, -.22), (.085, .22), (.075, .24)], 8, 0, .3, 1.19, 'cloth', hexc('b8402f'), ry=90, extra=0)
    with m.on(0): [m.box(.05, .03, .36, s_ * .15, -.225, .82, 'cloth', hexc('74583a'), bev=.01, var=0, extra=0, rx=-6) for s_ in (-1, 1)]
@folk('body3')
def _(m):                                                             # long wool skirt, shawl, apron
    with m.on(0):
        p = m.lathe([(.37, .2), (.365, .26), (.31, .5), (.25, .76), (.24, .84)], 16, 0, 0, 0, 'coat2', WHITE, cap=False, sharp=80); p.v = [V((q.x, q.y * .9, q.z)) for q in p.v]; P = [[(x * (.2 + .06 * t), -.235 - .085 * t - .02 * math.cos(x * 2.4), .82 - .5 * t) for x in (-1, -.5, 0, .5, 1)] for t in (0, .33, .66, 1)]; m.sheet(P, mat='plain', col=CREAM, sharp=80, extra=0)
    coat(m, [(.262, .74), (.268, .8), (.262, 1.0), (.23, 1.12), (.13, 1.2)], hem=False, front=False); limbs(m, leg='coat2')
    with m.on(0): c = m.lathe([(.29, -.2), (.325, -.17), (.27, -.02), (.18, .08), (.12, .09)], 15, 0, 0, 1.12, 'coat2', WHITE, cap=False, sharp=80, var=0); c.v = [V((q.x, q.y * .92, q.z)) for q in c.v]; m.ball(.045, 0, -.27, 1.03, 1, mat='gold', col=BRASS)
@folk('body4')
def _(m):                                                             # keeper of the furnace: leather coat, brass
    coat(m, [(.36, .3), (.35, .4), (.3, .66), (.272, .85), (.27, 1.0), (.24, 1.12), (.13, 1.2)]); limbs(m, bootfur=True); belt(m, .29, .8)
    with m.on(0): [m.lathe([(.14, 0), (.155, .04), (.11, .1), (0, .12)], 10, s_ * .25, 0, 1.1, 'gold', BRASS, ry=s_ * 38) for s_ in (-1, 1)]; m.tube([(-.2, -.16, 1.12), (0, -.25, 1.0), (.2, -.16, 1.12)], .02, 6, 'gold', BRASS); m.lathe([(.06, 0), (.045, .03), (0, .035)], 8, 0, -.27, .98, 'fire', GLOW, rx=90, extra=.9)

# ---------- heads ----------
def face(m, eyes=True, brow=True, nose=.045, cheeks=True, mouth=True, beard=None):
    m.ball(.2, 0, -.005, 1.42, 2, sx=.97, sy=.95, sz=1.02, mat="skin", col=WHITE, sharp=80, var=0); m.loft([((0, 0, 1.17), .085, .085), ((0, 0, 1.3), .085, .09)], 8, 'skin', WHITE, cap=False)
    if eyes: [(m.ball(.03, s_ * .076, -.178, 1.44, 2, sx=.82, sy=.55, sz=1.25, mat='plain', col=(.09, .06, .06), sharp=80, var=0), m.ball(.009, s_ * .076 - .008, -.195, 1.455, 1, mat='window', col=WHITE, sharp=80, var=0, extra=0)) for s_ in (-1, 1)]
    if brow: [m.box(.066, .022, .017, s_ * .078, -.184, 1.502, 'hair', (.8, .8, .8), bev=.006, base=False, ry=s_ * 7, var=0) for s_ in (-1, 1)]
    m.ball(nose, 0, -.2, 1.395, 2, sx=.95, sy=.95, sz=.86, mat='skin', col=(1, .82, .78), sharp=80, var=0)
    if cheeks: [m.ball(.036, s_ * .118, -.155, 1.375, 1, sx=1, sy=.42, sz=.72, mat='skin', col=(1, .72, .68), sharp=80, var=0) for s_ in (-1, 1)]
    if mouth and not beard: m.tube([(-.035, -.182, 1.322), (0, -.188, 1.312), (.035, -.182, 1.322)], .008, 5, 'plain', hexc('7a3b34'))
def head(name):
    def deco(fn):
        def run(m):
            m.pivot = PIV
            with m.on(1): fn(m)
        ALL[name] = (run, B); return fn
    return deco
def scarf(m, mat='coat2', tail=True):
    c = m.lathe([(.15, -.055), (.205, -.04), (.215, .02), (.18, .07), (.12, .08)], 13, 0, 0, 1.225, mat, WHITE, cap=False, sharp=80)
    if tail: m.box(.1, .04, .3, .1, -.2, .92, mat, (.92, .92, .92), bev=.015, rz=8, var=0)
def hairback(m, r=.212, z=1.44, low=-.4): m.ball(r, 0, .025, z, 2, sx=1.0, sy=.98, sz=1.0, mat='hair', col=WHITE, sharp=70, rough=.06, var=0)
@head('head1')
def _(m):                                                             # fur hood
    face(m); h = m.ball(.265, 0, .055, 1.44, 2, sx=.98, sy=.92, sz=1.04, mat='coat', col=WHITE, sharp=80, var=0); keep = [i for i, f in enumerate(h.f) if sum(h.v[q].y for q in f) / 3 > -.10]; h.f = [h.f[i] for i in keep]; h.uv = [h.uv[i] for i in keep]
    n = 15; pts = [(.215 * math.cos(a), -.115 + .02 * math.sin(a), 1.435 + .235 * math.sin(a)) for a in [math.tau * i / n for i in range(n)]]; m.tube(pts, .058, 7, 'fur', FURC, closed=True, sharp=80); m.ball(.09, 0, .27, 1.66, 2, sz=1.4, mat='coat', col=WHITE, sharp=80, rx=-35, var=0)
@head('head2')
def _(m):                                                             # hat with ear flaps, moustache
    face(m, mouth=False); m.loft([((.0, -.198, 1.352), .02, .024), ((.055, -.19, 1.346), .024, .026), ((.115, -.155, 1.32), .01, .012)], 6, 'hair', WHITE); m.loft([((.0, -.198, 1.352), .02, .024), ((-.055, -.19, 1.346), .024, .026), ((-.115, -.155, 1.32), .01, .012)], 6, 'hair', WHITE); hairback(m, .205, 1.41)
    m.lathe([(.214, 0), (.222, .06), (.2, .16), (.1, .215), (0, .222)], 14, 0, .01, 1.5, 'coat2', WHITE, sharp=80); m.box(.33, .06, .13, 0, -.205, 1.5, 'fur', FURC, bev=.035, rx=8, var=0); m.lathe([(.205, 0), (.245, .02), (.245, .1), (.21, .12)], 14, 0, .015, 1.485, 'fur', FURC, cap=False, sharp=80); [m.box(.05, .15, .25, s_ * .21, .01, 1.27, 'fur', FURC, bev=.022, ry=s_ * -5, var=0) for s_ in (-1, 1)]; scarf(m)
@head('head3')
def _(m):                                                             # knitted hat with a bobble
    face(m); hairback(m, .206, 1.42); m.lathe([(.205, 0), (.232, .01), (.234, .075), (.212, .085)], 14, 0, .01, 1.485, 'coat2', (.88, .88, .88), cap=False, sharp=80); m.lathe([(.214, 0), (.21, .08), (.16, .18), (.06, .24), (0, .245)], 14, 0, .015, 1.55, 'coat2', WHITE, sharp=80); m.ball(.08, 0, .02, 1.83, 2, mat='fur', col=FURC, rough=.12, freq=3, sharp=80); scarf(m)
@head('head4')
def _(m):                                                             # hair in a bun, ear muffs
    face(m); hairback(m, .214, 1.45); m.ball(.1, 0, .13, 1.66, 2, mat='hair', col=WHITE, rough=.05, sharp=80, var=0); m.loft([((-.15, -.13, 1.56), .05, .05), ((0, -.168, 1.6), .06, .05), ((.15, -.13, 1.56), .05, .05)], 7, 'hair', WHITE); m.tube([(.222 * math.cos(a), .0, 1.45 + .225 * math.sin(a)) for a in [math.pi * i / 8 for i in range(9)]], .018, 6, 'metal', IRONL); [m.ball(.075, s_ * .215, 0, 1.42, 2, sx=.62, mat='fur', col=FURC, rough=.1, freq=3, sharp=80) for s_ in (-1, 1)]; scarf(m)
@head('head5')
def _(m):                                                             # big beard, leather cap
    face(m, mouth=False, beard=1); hairback(m, .206, 1.42); m.loft([((0, -.15, 1.36), .15, .07), ((0, -.185, 1.29), .165, .09), ((0, -.19, 1.19), .135, .085), ((0, -.175, 1.08), .07, .05)], 10, 'hair', WHITE); [m.loft([((s_ * .01, -.215, 1.345), .025, .026), ((s_ * .07, -.21, 1.33), .028, .03), ((s_ * .13, -.17, 1.29), .012, .014)], 6, 'hair', (.9, .9, .9)) for s_ in (-1, 1)]
    m.lathe([(.21, 0), (.218, .05), (.19, .13), (.09, .175), (0, .18)], 14, 0, .01, 1.51, 'plain', hexc('6b4530'), sharp=80); m.box(.26, .14, .03, 0, -.225, 1.515, 'plain', hexc('5a3826'), bev=.014, rx=-10, var=0); m.ball(.045, 0, -.19, 1.6, 1, sy=.5, mat='gold', col=BRASS)
@head('head6')
def _(m):                                                             # headband and long braids
    face(m); hairback(m, .216, 1.45); m.loft([((-.15, -.13, 1.55), .05, .05), ((0, -.165, 1.6), .062, .05), ((.15, -.13, 1.55), .05, .05)], 7, 'hair', WHITE); m.lathe([(.205, 0), (.228, .01), (.228, .06), (.21, .07)], 14, 0, .01, 1.5, 'coat2', WHITE, cap=False, sharp=80)
    for s_ in (-1, 1): m.loft([((s_ * .18, .0, 1.36), .05, .05), ((s_ * .2, -.05, 1.26), .055, .055), ((s_ * .2, -.13, 1.15), .042, .042), ((s_ * .195, -.18, 1.06), .05, .05), ((s_ * .19, -.21, .97), .035, .035), ((s_ * .185, -.22, .9), .04, .04)], 7, 'hair', WHITE); m.ball(.03, s_ * .187, -.217, .935, 1, mat='coat2', col=WHITE)
    scarf(m, tail=False)
@head('head7')
def _(m):                                                             # child: cap with little ears
    face(m, nose=.036); hairback(m, .2, 1.42); m.lathe([(.206, -.02), (.236, 0), (.228, .1), (.17, .2), (.07, .25), (0, .255)], 14, 0, .015, 1.49, 'coat2', WHITE, sharp=80); [m.ball(.075, s_ * .15, .02, 1.7, 2, sy=.6, mat='coat2', col=(.9, .9, .9), sharp=80, var=0) for s_ in (-1, 1)]; [m.ball(.042, s_ * .15, -.022, 1.7, 1, sy=.4, mat='plain', col=hexc('e7a6a0'), sharp=80, var=0) for s_ in (-1, 1)]; scarf(m)
@head('head8')
def _(m):                                                             # old: white brows, soft hood shawl
    face(m); hairback(m, .205, 1.42); h = m.ball(.235, 0, .035, 1.45, 2, sx=1.0, sy=.95, sz=1.02, mat='coat2', col=WHITE, sharp=80, var=0); keep = [i for i, f in enumerate(h.f) if sum(h.v[q].y for q in f) / 3 > -.12 - .1 * max(0, sum(h.v[q].z for q in f) / 3 - 1.5)]; h.f = [h.f[i] for i in keep]; h.uv = [h.uv[i] for i in keep]; scarf(m)
@head('head9')
def _(m):                                                             # raider: bone mask, dark hood
    m.ball(.2, 0, -.005, 1.42, 2, mat='plain', col=(.05, .05, .07), sharp=80, var=0); m.ball(.185, 0, -.04, 1.41, 2, sx=.9, sy=.95, sz=1.1, mat='plain', col=hexc('d9d2c0'), sharp=80, var=0); [m.ball(.036, s_ * .07, -.2, 1.45, 1, sx=1.2, sy=.5, mat='window', col=hexc('8fd8ff'), sharp=80, var=0, extra=1) for s_ in (-1, 1)]; [m.tube([(s_ * .1, -.1, 1.58), (s_ * .24, -.12, 1.72), (s_ * .25, -.2, 1.88)], [.04, .03, .008], 6, 'plain', CREAM) for s_ in (-1, 1)]
    h = m.ball(.265, 0, .055, 1.44, 2, sx=.98, sy=.92, sz=1.04, mat='coat', col=WHITE, sharp=80, var=0); keep = [i for i, f in enumerate(h.f) if sum(h.v[q].y for q in f) / 3 > -.08]; h.f = [h.f[i] for i in keep]; h.uv = [h.uv[i] for i in keep]; n = 15; m.tube([(.215 * math.cos(a), -.095, 1.435 + .235 * math.sin(a)) for a in [math.tau * i / n for i in range(n)]], .058, 7, 'fur', hexc('6b6f7a'), closed=True, sharp=80)

# ---------- tools (bone 6: pivot in the right hand, handle points to the front) and loads (bone 7) ----------
def tool(name, bone=6):
    def deco(fn):
        def run(m):
            m.pivot = PIV
            with m.on(bone), m.at(*PIV[bone]): fn(m)
        ALL[name] = (run, B); return fn
    return deco
@tool('axe')
def _(m): m.tube([(0, .16, 0), (0, -.3, .0), (0, -.56, .02)], .021, 6, 'wood', WOODL); m.box(.045, .11, .1, 0, -.5, -.04, 'metal', IRON, bev=.01); m.put([(-.02, -.56, -.03), (.02, -.56, -.03), (0, -.62, -.2), (0, -.4, -.2), (-.02, -.44, -.03), (.02, -.44, -.03)], [(0, 1, 2), (0, 2, 3, 4), (5, 3, 2, 1), (4, 3, 5)], None, 'metal', STEEL)
@tool('pick')
def _(m): m.tube([(0, .16, 0), (0, -.56, 0)], .021, 6, 'wood', WOODL); m.tube([(0, -.42, -.33), (0, -.53, -.17), (0, -.56, 0), (0, -.53, .17), (0, -.42, .33)], [.006, .03, .036, .03, .006], 6, 'metal', STEEL)
@tool('hammer')
def _(m): m.tube([(0, .12, 0), (0, -.36, 0)], .02, 6, 'wood', WOODL); m.box(.09, .1, .22, 0, -.38, -.11, 'metal', IRONL, bev=.018)
@tool('spear')
def _(m): m.tube([(0, 0, -.75), (0, 0, 1.05)], .02, 6, 'wood', WOODL); m.lathe([(.01, 0), (.055, .1), (0, .32)], 4, 0, 0, 1.03, 'metal', STEEL, sharp=20); m.lathe([(.03, 0), (.035, .02), (.03, .1)], 6, 0, 0, .95, 'plain', RED)
@tool('torch')
def _(m): m.tube([(0, .1, -.1), (0, -.22, .32)], [.018, .026], 6, 'wood', WOODD); m.ball(.055, 0, -.24, .35, 1, mat='fire', col=GLOW, sharp=60, extra=1)
@tool('ladle')
def _(m): m.tube([(0, .05, 0), (0, -.45, -.1)], .015, 5, 'wood', WOODL); m.ball(.055, 0, -.47, -.12, 1, sz=.7, mat='metal', col=IRONL, sharp=80)
@tool('shovel')
def _(m): m.tube([(0, .2, .05), (0, -.55, -.12)], .019, 6, 'wood', WOODL); m.box(.2, .26, .025, 0, -.68, -.17, 'metal', STEEL, bev=.01, rx=12)
@tool('lamp')
def _(m): m.tube([(0, 0, 0), (0, -.02, -.08)], .012, 5, 'metal', IRON); m.lathe([(.05, 0), (.1, -.05), (.1, -.07)][::-1], 6, 0, -.02, -.07, 'metal', IRON); m.lathe([(.07, 0), (.08, .06), (.07, .13)], 6, 0, -.02, -.27, 'window', GLOW, cap=False, extra=1); m.lathe([(.09, 0), (.095, .03), (.07, .035)], 6, 0, -.02, -.3, 'metal', IRON)
@tool('load_log', 7)
def _(m): m.log((-.62, 0, .06), (.62, 0, .06), .13, 9, col=WOOD)
@tool('load_sack', 7)
def _(m): sack(m, 0, 0, -.2, .25, snow=False)
@tool('load_coal', 7)
def _(m): m.lathe([(.15, -.16), (.2, .1), (.21, .12), (.18, .12)], 10, mat='wood', col=WOODD, cap=False); [m.ball(.075, *pol(a, .09), .1, 1, mat='coal', col=hexc('23252e'), rough=.4, sharp=20) for a, i in ring(5)]; m.ball(.08, 0, 0, .15, 1, mat='coal', col=hexc('23252e'), rough=.4, sharp=20)
@tool('load_iron', 7)
def _(m): m.lathe([(.15, -.16), (.2, .1), (.21, .12), (.18, .12)], 10, mat='wood', col=WOODD, cap=False); [m.ball(.08, *pol(a, .09), .1, 1, mat='stone', col=mix(hexc('a5653f'), hexc('6d7f97'), i / 5), rough=.4, sharp=20) for a, i in ring(5)]
@tool('load_food', 7)
def _(m): m.lathe([(.16, -.14), (.23, .06), (.24, .08), (.2, .08)], 11, mat='straw', col=hexc('c08a52'), cap=False); [m.ball(.075, *pol(a, .1), .08, 1, mat='plain', col=(hexc('d59a4c'), hexc('b8402f'), hexc('8fae4d'))[i % 3], sharp=80) for a, i in ring(6)]
@tool('load_crate', 7)
def _(m): m.crate(0, 0, -.16, .42, snow=False)
@tool('load_gift', 7)
def _(m): m.box(.34, .34, .3, 0, 0, -.12, 'plain', RED, bev=.03); m.box(.07, .36, .31, 0, 0, -.12, 'gold', BRASS, bev=.005); m.box(.36, .07, .31, 0, 0, -.12, 'gold', BRASS, bev=.005)

# ---------- animals ----------
APIV = {0: (0, 0, .52), 1: (0, -.36, .74), 2: (0, .42, .66), 3: (.12, -.27, .5), 4: (-.12, -.27, .5), 5: (.12, .3, .5), 6: (-.12, .3, .5), 7: (0, -.6, .74)}
def beast(name, piv=APIV, **k):
    def deco(fn): ALL[name] = ((lambda m: (setattr(m, 'pivot', piv), fn(m))), {**B, **k}); return fn
    return deco
def dog(m, back, side, belly, mask, eye, tail=1, hs=1.06, lt=1.18, scarfc=None, wild=False, ears=None):
    def tint(p, n, c):                                                # dark back, light belly
        t = max(0, min(1, (n.z + .15) * 1.6)); return mix(belly, mix(side, back, max(0, min(1, (n.z - .25) * 2.2))), t)
    with m.on(0): m.loft([((0, -.37, .67), .13, .16), ((0, -.26, .61), .195, .225), ((0, -.05, .58), .195, .21), ((0, .15, .58), .175, .185), ((0, .3, .6), .18, .18), ((0, .42, .62), .11, .12)], 14, 'fur', side, vc=tint); m.ball(.15, 0, -.35, .57, 2, sx=.95, sy=.8, sz=1.15, mat='fur', col=belly, rough=.05, freq=3, sharp=80)
    for b, x, y in ((3, .12, -.27), (4, -.12, -.27), (5, .12, .3), (6, -.12, .3)):
        with m.on(b):
            if b < 5: m.loft([((x, y, .56), .085, .115), ((x, y, .4), .066 * lt, .08 * lt), ((x, y - .0, .2), .05 * lt, .055 * lt), ((x, y - .01, .07), .05 * lt, .055 * lt)], 9, 'fur', side, vc=lambda p, n, c: mix(belly, side, max(0, min(1, (p.z - .3) * 5))))
            else: m.loft([((x, y, .58), .09, .145), ((x, y + .02, .42), .074 * lt, .108 * lt), ((x, y + .06, .25), .05 * lt, .058 * lt), ((x, y + .045, .07), .048 * lt, .053 * lt)], 9, 'fur', side, vc=lambda p, n, c: mix(belly, side, max(0, min(1, (p.z - .32) * 5))))
            m.ball(.066 * lt, x, y - .04 + (.05 if b > 4 else 0), .042, 2, sx=.95, sy=1.25, sz=.68, mat='fur', col=belly, sharp=80)
    with m.on(1): m.loft([((0, -.3, .66), .135, .15), ((0, -.38, .78), .13, .14)], 11, 'fur', side, vc=tint, cap=False)
    if scarfc:
        with m.on(1): m.lathe([(.125, -.05), (.18, -.025), (.18, .035), (.13, .055)], 13, 0, -.325, .7, 'plain', scarfc, rx=38, cap=False, sharp=80, extra=0); m.box(.1, .03, .2, .1, -.45, .5, 'plain', mix(scarfc, (0, 0, 0), .1), bev=.012, var=0, extra=0, rz=14); m.ball(.038, 0, -.49, .62, 1, mat='gold', col=BRASS)
    with m.on(1), m.at(0, -.42 * (1 - hs), .84 * (1 - hs), k=hs):
        hd = lambda p, n, c: mix(mask, back, max(0, min(1, (p.z - .86) * 9 + (abs(p.x) - .055) * 5)))
        m.ball(.165, 0, -.44, .86, 3, sx=.98, sy=.95, sz=.9, mat='fur', col=back, sharp=80, vc=hd); m.loft([((0, -.52, .82), .092, .08), ((0, -.6, .8), .068, .06), ((0, -.68, .795), .05, .046)], 10, 'fur', mask); m.ball(.034, 0, -.715, .815, 2, sx=1.15, sz=.8, mat='plain', col=(.05, .045, .05), sharp=80)
        for s_ in (-1, 1):
            e = m.lathe([(.062, 0), (.046, .07), (.016, .145), (0, .16)], 7, s_ * .092, -.4, .965, 'fur', (ears or [back, back])[0 if s_ > 0 else 1], ry=s_ * 14, sharp=80); e.v = [V((q.x, (q.y + .4) * .55 - .4, q.z)) for q in e.v]; m.ball(.03, s_ * .098, -.43, 1.02, 1, sx=.8, sy=.35, sz=1.5, mat='plain', col=hexc('d9a39a'), sharp=80)
            m.ball(.026 if wild else .034, s_ * .072, -.572, .885, 2, sx=.85, sy=.6, sz=1.1, mat='window' if wild else 'plain', col=eye, sharp=80, extra=1 if wild else 0); (m.ball(.021, s_ * .071, -.585, .884, 2, sx=.85, sy=.6, sz=1.1, mat='plain', col=(.03, .03, .05), sharp=80), m.ball(.0095, s_ * .07 - .009, -.599, .898, 1, mat='window', col=WHITE, sharp=80, extra=0)) if not wild else None; m.ball(.022, s_ * .068, -.55, .945, 1, sy=.6, sz=.7, mat='fur', col=mask, sharp=80)
    with m.on(7), m.at(0, -.42 * (1 - hs), .84 * (1 - hs), k=hs): m.loft([((0, -.54, .765), .06, .026), ((0, -.62, .755), .045, .022), ((0, -.675, .755), .03, .018)], 8, 'fur', mask); m.box(.05, .12, .012, 0, -.62, .77, 'plain', hexc('e07a7a'), bev=.004, var=0)
    with m.on(2):
        T = [((0, .38, .66), .05, .05), ((0, .5, .7), .075, .075), ((0, .59, .8), .095, .095), ((0, .6, .93), .105, .105), ((0, .52, 1.03), .1, .1), ((0, .41, 1.04), .085, .085), ((0, .34, .97), .06, .06), ((0, .335, .9), .028, .028)] if tail else [((0, .4, .66), .05, .05), ((0, .55, .58), .08, .08), ((0, .68, .45), .088, .088), ((0, .76, .32), .06, .06), ((0, .79, .24), .02, .02)]; m.loft(T, 9, 'fur', back, vc=lambda p, n, c: mix(back, belly, max(0, min(1, (p.y - .5) * 0 + (.8 if n.y < -.2 or n.z < -.3 else 0)))))
@beast('ash')
def _(m): dog(m, hexc('4d5564'), hexc('8d97a6'), hexc('f5f1ea'), hexc('fbf8f2'), hexc('3f97dc'), 1, hs=1.24, lt=1.3, scarfc=hexc('e2622c'), ears=[hexc('e08a3c'), hexc('454d5c')])
@beast('husky2')
def _(m): dog(m, hexc('6a4a36'), hexc('a57c5c'), hexc('f3e9da'), hexc('f8f0e4'), hexc('5a3a1c'), 1, hs=1.18, lt=1.25)
@beast('wolf')
def _(m): dog(m, hexc('3a3f4d'), hexc('666d7d'), hexc('9aa1ae'), hexc('8d94a2'), hexc('ffc23c'), 0, wild=True)
@beast('palewolf')
def _(m): dog(m, hexc('c9d8ea'), hexc('e6eef8'), hexc('ffffff'), hexc('f6fbff'), hexc('6ff0ff'), 0, wild=True)
BPIV = {0: (0, 0, .95), 1: (0, -.85, 1.15), 2: (0, .85, 1.1), 3: (.26, -.55, .85), 4: (-.26, -.55, .85), 5: (.27, .55, .85), 6: (-.27, .55, .85), 7: (0, -1.25, 1.1)}
@beast('bear', BPIV)
def _(m):
    C, D_ = hexc('efeae0'), hexc('cfc8ba'); t = lambda p, n, c: mix(D_, C, max(0, min(1, n.z * .8 + .6)))
    with m.on(0): m.loft([((0, -.85, 1.12), .26, .28), ((0, -.6, 1.08), .39, .42), ((0, -.2, 1.05), .44, .46), ((0, .3, 1.08), .47, .48), ((0, .7, 1.05), .4, .42), ((0, .92, 1.0), .22, .26)], 14, 'fur', C, vc=t)
    for b, x, y in ((3, .26, -.55), (4, -.26, -.55), (5, .27, .55), (6, -.27, .55)):
        with m.on(b): m.loft([((x, y, .98), .17, .24), ((x, y, .6), .15, .18), ((x, y, .2), .13, .145), ((x, y - .02, .08), .14, .16)], 10, 'fur', C, vc=t); m.ball(.15, x, y - .09, .07, 2, sx=.95, sy=1.25, sz=.55, mat='fur', col=C, sharp=80); [m.lathe([(.022, 0), (0, .07)], 4, x + q * .07, y - .25, .05, 'plain', DARK, rx=90) for q in (-1, 0, 1)]
    with m.on(1): m.ball(.27, 0, -1.02, 1.24, 3, sx=.95, sy=.95, sz=.88, mat='fur', col=C, sharp=80, vc=t); m.loft([((0, -1.18, 1.18), .15, .13), ((0, -1.34, 1.13), .11, .1), ((0, -1.42, 1.12), .08, .075)], 10, 'fur', C); m.ball(.05, 0, -1.47, 1.15, 2, sx=1.2, sz=.8, mat='plain', col=(.05, .045, .05), sharp=80); [m.ball(.085, s_ * .19, -.95, 1.45, 2, sy=.6, mat='fur', col=D_, sharp=80) for s_ in (-1, 1)]; [m.ball(.03, s_ * .1, -1.245, 1.29, 2, mat='plain', col=(.05, .045, .05), sharp=80) for s_ in (-1, 1)]; m.loft([((0, -.75, 1.12), .24, .25), ((0, -.95, 1.18), .22, .22)], 11, 'fur', C, cap=False)
    with m.on(2): m.ball(.09, 0, .95, 1.08, 2, mat='fur', col=C, sharp=80)
    with m.on(7): m.loft([((0, -1.2, 1.06), .1, .04), ((0, -1.38, 1.04), .07, .035)], 8, 'fur', D_)
DPIV = {0: (0, 0, 1.0), 1: (0, -.42, 1.12), 2: (0, .5, 1.1), 3: (.11, -.33, .9), 4: (-.11, -.33, .9), 5: (.12, .36, .92), 6: (-.12, .36, .92), 7: (0, -.8, 1.5)}
@beast('deer', DPIV)
def _(m):
    C, L_ = hexc('8d6a4c'), hexc('e4d8c6'); t = lambda p, n, c: mix(L_, C, max(0, min(1, n.z * 1.6 + .75)))
    with m.on(0): m.loft([((0, -.45, 1.1), .12, .15), ((0, -.32, 1.02), .17, .22), ((0, 0, 1.0), .18, .21), ((0, .3, 1.03), .17, .19), ((0, .5, 1.06), .09, .1)], 12, 'fur', C, vc=t)
    for b, x, y in ((3, .11, -.33), (4, -.11, -.33), (5, .12, .36), (6, -.12, .36)):
        with m.on(b): m.loft([((x, y, 1.0), .07, .12), ((x, y, .74), .05, .07), ((x, y + (.05 if b > 4 else 0), .46), .032, .036), ((x, y + (.03 if b > 4 else 0), .1), .028, .03)], 8, 'fur', C); m.lathe([(.032, 0), (.042, .02), (.03, .1)], 7, x, y - .005 + (.03 if b > 4 else 0), 0, 'plain', DARK)
    with m.on(1):
        m.loft([((0, -.4, 1.08), .11, .15), ((0, -.54, 1.3), .085, .11), ((0, -.62, 1.5), .075, .085)], 10, 'fur', C, vc=lambda p, n, c: mix(L_, C, max(0, min(1, n.y * 2 + .9))), cap=False); m.loft([((0, -.56, 1.56), .08, .09), ((0, -.68, 1.55), .088, .085), ((0, -.82, 1.5), .055, .055), ((0, -.92, 1.47), .042, .042)], 10, 'fur', C); m.ball(.03, 0, -.955, 1.485, 1, mat='plain', col=DARK, sharp=80); [m.ball(.02, s_ * .078, -.72, 1.585, 1, mat='plain', col=(.05, .04, .04), sharp=80) for s_ in (-1, 1)]; [m.loft([((s_ * .08, -.58, 1.62), .02, .03), ((s_ * .17, -.55, 1.67), .02, .05), ((s_ * .25, -.53, 1.69), .008, .012)], 6, 'fur', C) for s_ in (-1, 1)]
        for s_ in (-1, 1):
            m.tube([(s_ * .05, -.6, 1.63), (s_ * .16, -.52, 1.84), (s_ * .27, -.5, 2.08), (s_ * .22, -.58, 2.32)], [.024, .022, .018, .006], 5, 'plain', CREAM)
            for a, b in (((s_ * .11, -.56, 1.75), (s_ * .1, -.74, 1.86)), ((s_ * .22, -.51, 1.96), (s_ * .38, -.6, 2.08)), ((s_ * .26, -.52, 2.12), (s_ * .38, -.5, 2.28))): m.tube([a, b], [.016, .005], 5, 'plain', CREAM)
    with m.on(2): m.ball(.06, 0, .55, 1.08, 1, sz=1.4, mat='fur', col=L_, sharp=80)
OPIV = {0: (0, 0, .2), 1: (0, -.02, .42), 2: (.13, 0, .36), 3: (-.13, 0, .36)}
@beast('owl', OPIV)
def _(m):
    W_, G_ = hexc('f7f5ef'), hexc('9aa0a8'); sp = lambda p, n, c: mix(W_, G_, .55 if nz(p.x * 22, p.y * 22, p.z * 22) > .28 else 0)
    with m.on(0): m.loft([((0, .02, .04), .07, .07), ((0, 0, .16), .13, .13), ((0, 0, .3), .135, .135), ((0, 0, .42), .1, .1)], 11, 'fur', W_, vc=sp); m.box(.12, .2, .03, 0, .13, .05, 'fur', W_, bev=.01, rx=-35); [m.ball(.028, s_ * .05, -.04, .02, 1, sz=.6, mat='plain', col=hexc('d9a441')) for s_ in (-1, 1)]
    with m.on(1): m.ball(.13, 0, -.01, .5, 2, sx=1.05, sz=.92, mat='fur', col=W_, sharp=80, vc=sp); [m.ball(.036, s_ * .05, -.105, .52, 2, sy=.5, mat='plain', col=hexc('ffc23c'), sharp=80) for s_ in (-1, 1)]; [m.ball(.019, s_ * .05, -.122, .52, 1, sy=.5, mat='plain', col=(.03, .03, .03), sharp=80) for s_ in (-1, 1)]; m.lathe([(.018, 0), (0, .05)], 5, 0, -.13, .49, 'plain', DARK, rx=150)
    for b, s_ in ((2, 1), (3, -1)):
        with m.on(b): m.sheet([[(s_ * (.13 + .55 * u), -.09 + .22 * u * u * .6 + (.3 - .12 * u) * v, .36 + .02 * math.sin(v * 3)) for v in (0, .5, 1)][::s_] for u in (0, .33, .66, 1)], mat='fur', col=W_, sharp=80, vc=sp)
HPIV = {0: (0, 0, .16), 1: (0, -.13, .22), 2: (0, .17, .18), 3: (.05, -.1, .13), 4: (-.05, -.1, .13), 5: (.06, .1, .14), 6: (-.06, .1, .14), 7: (0, -.2, .25)}
@beast('hare', HPIV)
def _(m):
    W_ = hexc('f8f8fb')
    with m.on(0): m.loft([((0, -.14, .19), .06, .065), ((0, -.04, .17), .085, .09), ((0, .09, .18), .1, .11), ((0, .18, .17), .05, .055)], 10, 'fur', W_)
    with m.on(1): m.ball(.075, 0, -.2, .28, 2, sy=1.15, mat='fur', col=W_, sharp=80); [m.loft([((s_ * .03, -.17, .33), .02, .012), ((s_ * .045, -.14, .43), .026, .012), ((s_ * .05, -.11, .52), .01, .008)], 6, 'fur', W_, vc=lambda p, n, c: mix(W_, DARK, 1 if p.z > .49 else 0)) for s_ in (-1, 1)]; [m.ball(.014, s_ * .058, -.235, .295, 1, mat='plain', col=(.05, .03, .03), sharp=80) for s_ in (-1, 1)]; m.ball(.011, 0, -.287, .275, 1, mat='plain', col=hexc('d08a8a'))
    with m.on(2): m.ball(.035, 0, .2, .2, 1, mat='fur', col=W_, sharp=80)
    for b, x, y in ((3, .05, -.1), (4, -.05, -.1), (5, .06, .1), (6, -.06, .1)):
        with m.on(b): m.loft([((x, y, .15), .028 if b < 5 else .045, .03 if b < 5 else .06), ((x, y - .01, .04), .02, .022)], 7, 'fur', W_); m.ball(.026, x, y - .025, .018, 1, sy=1.6 if b < 5 else 2.4, sz=.65, mat='fur', col=W_, sharp=80)
