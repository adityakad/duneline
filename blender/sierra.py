"""The Tata Sierra, as shapes: an unofficial likeness of the petrol and diesel car sold in India.

Modelled from scratch. Proportions were measured from press photos and the published dimensions
(4.34 m long, 1.841 m wide, 1.715 m high, 2.73 m wheelbase). The maker's logo is left off on purpose.

Importing this file replaces the Duster's shapes in car.py with the ones below. What isn't replaced is shared: the
seats, dashboard, engine, steel wheel and brakes are simple stand-ins on every car.
"""
import numpy as np

import car
from car import GAP, SKIN_T, _alloy, _arm, _barrel, _fold, _layer, _less, _ring2, sym, table, _run, _soften
from sdf import (Curve, Table2D, box, box2, capsule, cut, fillet, polygon, rmax, rmin, rot, smoothstep)

AXLE_F, AXLE_R, WHEEL_Y, WHEEL_R = -1.365, 1.365, 0.795, 0.358

# ---------- the outer skin ----------

_BROW, _BASE, _END = (-2.000, 1.014), (-1.010, 1.142), (1.900, 1.612)
_line = [  # x, z, corner radius
    (-1.960, 0.262, .04), (-2.070, 0.300, .04), (-2.112, 0.380, .05), (-2.124, 0.480, .06), (-2.125, 0.735, .02),
    (-2.102, 0.765, .02), (-2.114, 0.835, .03), (-2.090, 0.930, .03), (-2.078, 0.972, .03), (-2.000, 1.014, .12),
    (-1.880, 1.054, .4), (-1.660, 1.098, .6), (-1.160, 1.132, 1.0), (-1.010, 1.142, .04), (-0.420, 1.532, .30), (-0.180, 1.612, .5),
    (0.300, 1.650, 1.0), (0.900, 1.656, 1.5), (1.500, 1.640, 1.0), (1.900, 1.612, .03), (1.985, 1.530, .03), (2.150, 1.198, .03),
    (2.166, 1.185, .012), (2.176, 1.070, .04), (2.184, 0.950, .10), (2.180, 0.790, .05), (2.142, 0.722, .02), (2.176, 0.655, .02),
    (2.212, 0.590, .04), (2.206, 0.440, .05), (2.020, 0.300, .06), (1.780, 0.275, .05)]
# corners at the nose and tail, one even curve over the bonnet and one over the glass and roof
_a, _b = [next(i for i, p in enumerate(_line) if p[:2] == q) for q in (_BASE, _END)]
_c = next(i for i, p in enumerate(_line) if p[:2] == _BROW)
_top = [p[:2] for p in _line]
SIDE = np.concatenate([fillet([p[:2] for p in _line[_b:]] + [p[:2] for p in _line[:_c + 1]], [0] + [p[2] for p in _line[_b + 1:]] + [p[2] for p in _line[:_c]] + [0]),
                       _run(_top[_c:_a + 1])[1:], _run(_top[_a:_b + 1])[1:-1]])
_side = Table2D(lambda u, v: polygon(u, v, SIDE), -2.7, 2.7, -0.2, 2.1, 0.0025, key=SIDE)
_soften(_side, 0.98, 1.03, 5)

_width = Curve([(0.0, 0.79), (0.28, 0.810), (0.40, 0.852), (0.56, 0.868), *map(tuple, _run(
    [(0.80, 0.876), (0.98, 0.874), (1.060, 0.866), (1.120, 0.838), (1.165, 0.808), (1.33, 0.762), (1.50, 0.708), (1.60, 0.660), (1.80, 0.56)], 0.05))], blur=0.014)


def half_width(x, z):
    w = _width(z)
    rear = smoothstep(0.62, 0.98, x + 0.30 * (z - 0.80)) * smoothstep(2.10, 1.86, x)
    front = smoothstep(-0.74, -1.00, x - 0.25 * (z - 0.80))
    band = smoothstep(1.110, 1.040, z) * smoothstep(0.36, 0.60, z)
    w = w + (0.022 * rear + 0.018 * front) * band
    # the doors lean in below the crease
    door = smoothstep(-0.88, -0.72, x) * smoothstep(0.90, 0.68, x)
    w = w - door * 0.016 * smoothstep(0.74, 0.60, z) * smoothstep(0.42, 0.50, z)
    up = smoothstep(1.08, 1.30, z)
    return w - up * (0.022 * (np.abs(x - 0.20) / 1.1) ** 2.2 * (x < 0.20) + 0.020 * smoothstep(0.60, 1.95, x))


def flank(x, ay, z):
    side = (ay - half_width(x, z)) / np.sqrt(1 + _width.slope(z) ** 2)
    high = smoothstep(1.04, 1.18, z)
    nose = -(x + 1.880) * 0.644 + (ay - 0.890) * 0.765 - high * 0.3
    tail = (x - 1.905) * 0.506 + (ay - 0.882) * 0.862 - smoothstep(1.17, 1.30, z) * 0.3
    return rmax(rmax(side, nose, 0.045), tail, 0.030)


def _bonnet_relief(x, ay):
    """A broad raised middle, stepping down softly to each wing."""
    edge = 0.440 + 0.20 * (x + 1.95)
    return 0.013 * smoothstep(edge + 0.050, edge - 0.040, ay) * smoothstep(-2.02, -1.72, x) * smoothstep(-0.98, -1.12, x)


def skin(x, y, z):
    ay = np.abs(y)
    t = ay / 0.9
    front, back = smoothstep(0.30, -0.45, x), smoothstep(0.95, 1.65, x)
    high = smoothstep(1.05, 1.22, z)
    xe = x - (0.050 + 0.055 * high) * t ** 2.4 * front + (0.040 + 0.030 * high) * t ** 2.4 * back
    ze = z + smoothstep(0.98, 1.10, z) * 0.034 * t ** 2.2
    ze = ze - _bonnet_relief(x, ay)
    r = 0.026 + 0.026 * high
    return rmax(_side(xe, ze), flank(x, ay, z), r)


# ---------- regions, seen straight on ----------

# Black glass: the front doors, then everything behind the painted band. A black roof joins the two sides.
_dlo_f = table([(0.216, 1.514), (-0.200, 1.516), (-0.360, 1.508), (-0.480, 1.508), (-1.040, 1.140), (-0.846, 1.118), (0.176, 1.124)],
               [0.004, 0.4, 0.05, 0, 0, 0.006, 0.004])
_dlo_r = table([(0.396, 1.514), (0.400, 1.262), (0.528, 1.136), (1.200, 1.150), (2.300, 1.170), (2.300, 1.366), (1.790, 1.366),
                (1.715, 1.390), (1.578, 1.514)], [0.002, 0.05, 0.006, 0.5, 0, 0, 0.06, 0.08, 0.004])
_roof_mid = table([(0.394, 1.40), (0.394, 1.90), (1.508, 1.90), (1.508, 1.582), (1.710, 1.40)], [0, 0, 0, 0.01, 0])
_win_f = table([(0.146, 1.490), (-0.185, 1.490), (-0.400, 1.386), (-0.640, 1.236), (-0.750, 1.146), (0.100, 1.150)],
               [0.012, 0.20, 0.6, 0.6, 0.02, 0.012])
_win_r = table([(0.424, 1.490), (0.940, 1.490), (0.982, 1.166), (0.546, 1.160), (0.424, 1.268)], [0.015, 0.015, 0.015, 0.03, 0.06])
_win_d = table([(0.985, 1.488), (1.104, 1.486), (1.154, 1.174), (1.026, 1.170)], [0.012, 0.012, 0.012, 0.012])
_win_q = table([(1.262, 1.446), (1.520, 1.440), (1.668, 1.330), (1.655, 1.214), (1.312, 1.206)], [0.05, 0.08, 0.05, 0.05, 0.06])
_screen = table(sym([(0.585, 1.532), (0.728, 1.168)]), 0.045)
_rear_glass = table(sym([(0.470, 1.500), (0.560, 1.225)]), 0.075)
_gate = table(sym([(0.628, 1.90), (0.628, 1.520), (0.712, 1.200), (0.800, 1.130), (0.806, 0.930), (0.690, 0.722)]),
              [0, 0.05, 0.03, 0.02, 0.04, 0.03, 0.03, 0.04, 0.02, 0.03, 0.05, 0])
_roof_zone = table([(-1.10, 1.146), (-0.846, 1.120), (0.20, 1.125), (1.20, 1.149), (2.30, 1.170), (2.30, 1.95), (-1.10, 1.95)], 0)
_arch = {}
for _name, _ax, _s in (('f', AXLE_F, -1), ('r', AXLE_R, 1)):
    _outer = [(0.500, 0.10), (0.498, 0.450), (0.440, 0.625), (0.340, 0.768), (0.250, 0.828), (0.130, 0.852), (-0.200, 0.852),
              (-0.315, 0.814), (-0.405, 0.716), (-0.468, 0.600), (-0.496, 0.420), (-0.496, 0.10)]
    _inner = [(0.380, 0.00), (0.380, 0.440), (0.345, 0.600), (0.265, 0.718), (0.150, 0.772), (-0.160, 0.772), (-0.280, 0.710),
              (-0.356, 0.600), (-0.384, 0.440), (-0.384, 0.00)]
    _arch[_name] = (table([(_ax + _s * a, b) for a, b in _outer], 0.07), table([(_ax + _s * a, b) for a, b in _inner], 0.08))
# the nose: one black panel from the bonnet down to the bumper, whose top corner runs back along the bonnet to a point
_band = table([(-2.40, 0.966), (-2.080, 0.966), (-1.880, 0.976), (-1.612, 0.988), (-1.668, 0.956), (-1.742, 0.946), (-1.866, 0.866), (-1.888, 0.752), (-2.40, 0.752)],
              [0, 0.3, 0.6, 0.002, 0.02, 0.01, 0.02, 0.012, 0])
_bumper_f = table([(-0.500, 0.628), (0.500, 0.628), (0.735, 0.474), (1.20, 0.446), (1.20, 0.0), (-1.20, 0.0), (-1.20, 0.446), (-0.735, 0.474)],
                  [0.05, 0.05, 0.04, 0, 0, 0, 0, 0.04])
_mesh = table(sym([(0.520, 0.548), (0.418, 0.408)]), 0.010)
_skid_f = table(sym([(0.405, 0.396), (0.452, 0.500), (0.545, 0.500), (0.668, 0.360), (0.612, 0.306)]), 0.008)
_skid_r = table(sym([(0.330, 0.426), (0.392, 0.506), (0.640, 0.506), (0.695, 0.394), (0.600, 0.336)]), 0.012)
_recess = table(sym([(0.330, 0.582), (0.405, 0.436)]), 0.012)
_headlamp = table([(0.588, 0.778), (0.690, 0.836), (0.905, 0.848), (0.905, 0.774)], 0.006, 0.002)
_spoiler = table([(1.690, 1.634), (1.900, 1.618), (2.086, 1.590), (2.082, 1.566), (1.985, 1.520), (1.690, 1.560)],
                 [0.01, 0.10, 0.008, 0.008, 0.03, 0.01], 0.003)
_fin_line = fillet([(1.738, 1.600), (1.990, 1.600), (1.990, 1.540), (1.930, 1.372), (1.912, 1.366), (1.728, 1.566)],
                   [0.01, 0.01, 0.02, 0.008, 0.004, 0.01], 24)
_rail = table([(-0.120, 1.500), (-0.040, 1.632), (0.040, 1.660), (0.500, 1.686), (1.000, 1.686), (1.500, 1.664), (1.620, 1.640), (1.720, 1.500)],
              [0, 0.06, 0.08, 1.0, 1.0, 0.3, 0.05, 0], 0.003)


def glasshouse(x, y, z):
    sides = np.maximum(np.minimum(_dlo_f(x, z), _dlo_r(x, z)), 0.30 - np.abs(y))
    return np.minimum(sides, np.maximum(_roof_mid(x, z), 1.514 - z))


def side_windows(x, y, z):
    return np.minimum(np.minimum(_win_f(x, z), _win_r(x, z)), np.minimum(_win_d(x, z), _win_q(x, z)))


def windscreen(x, y, z):
    return np.maximum(_screen(y, z), np.maximum(x - 0.02, -1.010 - x))


def gate(x, y, z):
    return np.maximum(_gate(y, z), 1.740 - x)


def rear_glass(x, y, z):
    return np.maximum(_rear_glass(y, z), 1.6 - x)


def sunroof(x, y, z, x0=-0.10, x1=1.02, hw=0.430):
    return np.maximum(box2(x, y, ((x0 + x1) / 2, 0), ((x1 - x0) / 2, hw), 0.04), 1.50 - z)


def lamp_band(x, y, z):
    return _band(x, z)


def bonnet(x, y, z):
    """The lid folds over the wings, so its shut line runs along the car's sides."""
    line = np.interp(x, [-2.08, -1.62, -0.90], [0.958, 0.988, 1.011])
    return np.maximum(line - z, (x + 0.898 - 0.50 * (z - 1.011)) * 0.894)


def cowl(x, y, z):
    ay = np.abs(y)
    at = x - 0.090 * (ay / 0.9) ** 2.4
    return np.maximum(np.maximum(-1.052 - at, at + 0.90), np.maximum(ay - 0.735, 1.05 - z))


def fog_slot(x, y, z):
    """An upright slot on each front corner."""
    return np.maximum(box2(np.abs(y), z, (0.803, 0.617), (0.024, 0.060), 0.006), x + 1.70)


def nothing(x, y, z):
    return np.ones(np.broadcast(x, y, z).shape)


def tail_panel(x, y, z):
    """The dark strip across the back that holds the light."""
    ay = np.abs(y)
    return np.maximum(np.maximum(np.abs(z - 1.1000) - 0.0310 + 0.9 * np.maximum(0, ay - 0.775), ay - 0.796), 1.85 - x)


def clad_region(x, y, z):
    top = np.interp(x, [-0.87, -0.80, -0.42, 0.45, 0.87], [0.430, 0.436, 0.528, 0.528, 0.452])
    sill = np.maximum((z - top) * 0.97, np.abs(x) - 1.35)
    nose = np.maximum(_bumper_f(y, z), x + 1.62)
    tail = np.maximum((z - np.minimum(0.722, 0.520 + 1.10 * (x - 1.872))) * 0.75, 1.62 - x)
    return np.minimum(np.minimum(sill, car.arch_out(x, z)), np.minimum(nose, tail))


def cladding(x, y, z):
    arch = smoothstep(0.012, -0.030, car.arch_out(x, z))
    grow = 0.005 + 0.014 * arch * smoothstep(2.02, 1.86, np.abs(x))
    # a long dimple in the sill, under the doors
    grow = grow - 0.012 * smoothstep(0.050, 0.0, np.abs(z - 0.395)) * smoothstep(0.62, 0.40, np.abs(x))
    # the number plate's recess
    s0 = skin(x, y, z)
    grow = grow - 0.026 * smoothstep(0.010, -0.016, _recess(y, z)) * (x > 1.9) + car.arch_lip(x, z)
    s = np.maximum(s0 - grow, -car._hollow(x, y, z, SKIN_T))
    s = np.maximum(s, -car.wells(x, y, z))
    s = rmax(s, clad_region(x, y, z) + GAP, 0.006)
    return cut(s, np.maximum(_mesh(y, z), x + 1.80) - 0.002)


# ---------- nose ----------

def lamp_panel(x, y, z):
    ay = np.abs(y)
    sink = 0.003 + 0.013 * smoothstep(0.934, 0.926, z) * smoothstep(0.824, 0.842, z - 0.030 * (ay / 0.8) ** 2)
    slot = np.maximum(np.abs(z - 0.784) - 0.024, ay - 0.530)
    sink = sink + 0.030 * smoothstep(0.003, -0.003, slot)
    sink = sink + 0.018 * smoothstep(0.003, -0.003, _headlamp(ay, z) + 0.006) * (x < -1.80)
    return rmax(_layer(x, y, z, -sink, 0.062), lamp_band(x, y, z) + 0.002, 0.001)


def _ribs_z(ay):
    return 0.864 + 0.034 * (ay / 0.8) ** 2


def grille_teeth(x, y, z):
    """The ribbed strip under the name, rising towards the lamps."""
    ay = np.abs(y)
    u = np.abs(np.mod(y + 0.0125, 0.025) - 0.0125)
    d = np.maximum(np.maximum(u - 0.0100, np.abs(z - _ribs_z(ay)) - 0.0185), ay - 0.800)
    return rmax(_layer(x, y, z, -0.006, 0.026), np.maximum(d, x + 1.78), 0.002)


def slats(x, y, z):
    """Two thin blades across the opening under the ribbed strip."""
    ay = np.abs(y)
    blades = np.minimum(np.abs(z - 0.776), np.abs(z - 0.793)) - 0.0038
    posts = np.abs(np.mod(ay + 0.066, 0.132) - 0.066) - 0.0050
    d = np.maximum(np.minimum(blades, posts), np.maximum(np.abs(z - 0.784) - 0.023, ay - 0.528))
    return np.maximum(_layer(x, y, z, -0.010, 0.030), np.maximum(d, x + 1.85))


def lower_grille(x, y, z):
    """Rows of short bars, staggered like bricks."""
    ay = np.abs(y)
    back = np.maximum(_layer(x, y, z, -0.034, 0.060), np.maximum(_mesh(y, z) - 0.006, x + 1.80))
    row = np.floor((z - 0.408) / 0.0235)
    v = np.abs(np.mod(z - 0.408, 0.0235) - 0.01175) - 0.0058
    u = np.abs(np.mod(ay + 0.052 * np.mod(row, 2), 0.104) - 0.052) - 0.0400
    stems = np.maximum(np.abs(np.mod(ay + 0.026, 0.052) - 0.026) - 0.0040, 0.0)
    bars = np.maximum(np.maximum(u, v), _mesh(y, z) + 0.002)
    face = np.maximum(_layer(x, y, z, -0.006, 0.026), np.maximum(bars, x + 1.80))
    behind = np.maximum(_layer(x, y, z, -0.018, 0.022), np.maximum(np.maximum(stems - 0.0005, _mesh(y, z)), x + 1.80))
    radar = np.maximum(_layer(x, y, z, -0.004, 0.030), box2(y, z, (0, 0.480), (0.082, 0.052), 0.004))
    return np.minimum(np.minimum(back, np.maximum(radar, x + 1.80)), np.minimum(face, behind))


def bumper_frame(x, y, z):
    """The bright plate under the nose, with a horn at each end."""
    ay = np.abs(y)
    proud = 0.012 + 0.016 * smoothstep(0.40, 0.34, z) + 0.010 * smoothstep(0.030, 0.0, np.abs(ay - 0.54 - 0.9 * (0.47 - z)))
    return rmax(_layer(x, y, z, proud, 0.034), np.maximum(_skid_f(y, z), x + 1.80), 0.008)


def rear_frame(x, y, z):
    proud = 0.012 + 0.014 * smoothstep(0.45, 0.39, z)
    return rmax(_layer(x, y, z, proud, 0.024), np.maximum(_skid_r(y, z), 1.90 - x), 0.008)


def vents(x, y, z):
    """The slot's dark box, with fine ribs."""
    v = fog_slot(x, y, z)
    back = np.maximum(_layer(x, y, z, -0.024, 0.040), v - 0.008)
    ribs = np.abs(np.mod(z - 0.557, 0.0133) - 0.00665) - 0.0036
    rim = cut(v - 0.003, v + 0.005)
    return np.minimum(back, np.maximum(_layer(x, y, z, -0.008, 0.024), np.minimum(np.maximum(ribs, v), rim)))


def plate_front(x, y, z):
    return rmax(box(x, y, z, (-2.140, 0, 0.590), (0.004, 0.250, 0.056), 0.003), np.abs(y) - 0.25, 0.002)


def plate_rear(x, y, z):
    return box(x, y, z, (2.196, 0, 0.514), (0.004, 0.250, 0.056), 0.003)


# ---------- tail, sides and roof ----------

def spoiler(x, y, z):
    """A deep lip over the glass, whose painted ends run down the sides."""
    ay = np.abs(y)
    t = ay / 0.9
    out = flank(x, ay, z) - 0.005
    top = rmax(_spoiler(x + 0.055 * t ** 2.4, z + 0.034 * t ** 2.2), out, 0.012)
    ends = rmax(polygon(x + 0.010 * t ** 2.4, z, _fin_line), rmax(out, 0.612 - ay + 0.24 * (1.50 - z), 0.008), 0.008)
    return rmin(top, ends, 0.030)


def spoiler_under(x, y, z):
    return spoiler(x, y, z) - 0.0014


def _under_side(x, y, z):
    """The spoiler's faces that look down at the glass, which are black."""
    ay = np.abs(y)
    t = ay / 0.9
    u, w = x + 0.055 * t ** 2.4, z + 0.034 * t ** 2.2
    low = np.where(u > 1.985, 1.520 + (u - 1.985) * 0.474, 1.520 + (1.985 - u) * 0.136)
    return (ay < 0.612 + 0.24 * (1.50 - z) + 0.003) & (w < low + 0.004) & (z > 1.385)


def stop_lamp(x, y, z):
    t = np.abs(y) / 0.9
    return box(x + 0.055 * t ** 2.4, y, z + 0.034 * t ** 2.2, (2.0835, 0, 1.578), (0.0035, 0.140, 0.0045), 0.002)


def rails(x, y, z):
    yc = 0.592 - 0.018 * ((x - 0.8) / 0.9) ** 2
    return rmax(_rail(x, z), np.abs(np.abs(y) - yc) - 0.0150, 0.007)


_moved = {n: getattr(car, n) for n in ('fin', 'wiper', 'engine')}


def mirror(x, y, z):
    """A squared-off pod, cut flat behind."""
    u, v = rot(x + 0.625, y - 0.975, -10)
    c = 0.070 - 0.012 * smoothstep(-0.02, 0.11, v)
    w = z - 1.180
    r = (np.abs((u - 0.010) / 0.084) ** 4.0 + np.abs(v / 0.112) ** 4.0 + np.abs(w / c) ** 4.0) ** 0.25
    line = np.maximum(np.abs(z - 1.196) - 0.0022, -(r - 1) * 0.066 - 0.004)
    return cut(rmax((r - 1) * 0.066, u - 0.050, 0.008), line)


def mirror_lower(x, y, z):
    return car.plain_mirror_lower(x + 0.025, y - 0.015, z - 0.004)


def mirror_glass(x, y, z):
    return car.plain_mirror_glass(x + 0.025, y - 0.015, z - 0.002)


def fin(x, y, z):
    return _moved['fin'](x - 0.150, y, z - 0.050)


def wiper(x, y, z, y0):
    return _moved['wiper'](x + 0.022, y, z - 0.004, y0)


def engine(x, y, z):
    return _moved['engine'](x + 0.035, y, z)


# ---------- wheels ----------

_bar = table([(0.224, 0.112), (0.236, 0.046), (0.126, -0.020), (0.056, -0.010)], [0.004, 0.004, 0.008, 0.002], 0.001)
_wedge = table([(0.238, -0.040), (0.212, -0.116), (0.152, -0.026)], 0.003, 0.001)
_hole = table([(0.140, -0.012), (0.224, -0.030), (0.224, 0.020), (0.176, 0.014)], 0.006, 0.001)


def _swirl(x, z, rim):
    """Shapes of the five-spoke wheel, scaled to its rim."""
    k = rim / 0.248
    u, v = _fold(-x / k, z / k, 5, -np.pi / 2)  # from outside the car, x runs right to left
    groove = np.abs((v - 0.079) * 0.843 - (u - 0.226) * 0.538) - 0.0048
    groove = np.maximum(groove, np.maximum(0.112 - u, u - 0.218))
    return k * np.minimum(cut(_bar(u, v), groove), _wedge(u, v)), k * np.minimum(_bar(u, v), _wedge(u, v))


def _swirl_body(x, y, z, rim):
    k = rim / 0.248
    a, b = _fold(-x / k, z / k, 5, -np.radians(52))
    solid = np.minimum(_swirl(x, z, rim)[1] - 0.005, -k * _hole(a, b))
    return _alloy(x, y, z, rim, solid, dish=0.018, hub_r=0.040, bevel=0.004)


def _facets(x, y, z, flat, rim, dish=0.018, proud=0.0075):
    rho = np.hypot(x, z)
    face = 0.090 - dish * np.exp(-((rho - 0.03) / 0.10) ** 2)
    return np.maximum(np.maximum(flat, rho - rim + 0.004), np.maximum(y - face - proud, face - 0.001 - y))


def wheel_alloy18(x, y, z):
    return _swirl_body(x, y, z, 0.236)


def wheel_alloy19(x, y, z):
    return _swirl_body(x, y, z, 0.248)


def wheel_facets18(x, y, z):
    return _facets(x, y, z, _swirl(x, z, 0.236)[0], 0.236)


def wheel_facets19(x, y, z):
    return _facets(x, y, z, _swirl(x, z, 0.248)[0], 0.248)


def _blocks(x, z):
    """Four bright bars, and four brackets that open towards the rim."""
    u, v = _fold(-x, z, 4, -np.radians(78))
    bar = box2(u, v, (0.158, 0), (0.066, 0.0135), 0.002)
    a, b = _fold(-x, z, 4, -np.radians(123))
    arms = np.minimum(_arm(a, b, (0.150, 0.0), (0.156, 0.030), 0.0105, 0.0110), _arm(a, b, (0.156, 0.030), (0.202, 0.108), 0.0110, 0.0120))
    stub = box2(a, b, (0.205, 0), (0.018, 0.0040), 0.001)
    return np.minimum(np.minimum(bar, arms), stub), a, b


def wheel_alloy17(x, y, z):
    flat, a, b = _blocks(x, z)
    solid = np.minimum(np.minimum(flat - 0.005, np.hypot(x, z) - 0.092), np.maximum(np.abs(b) - 0.032, np.maximum(-a, a - 0.150)))
    pocket = np.maximum(box2(a, b, (0.112, 0), (0.017, 0.017), 0.004), 0.080 - y)
    return np.maximum(_alloy(x, y, z, 0.222, solid, dish=0.018, hub_r=0.040, bevel=0.004), -pocket)


def wheel_facets17(x, y, z):
    return _facets(x, y, z, _blocks(x, z)[0], 0.222)


def wheel_cover17(x, y, z):
    """A plain full cover over a steel wheel. The real cover's pattern isn't in our sources."""
    rho = np.hypot(x, z)
    face = 0.086 + 0.012 * np.exp(-(rho / 0.12) ** 2)
    disc = np.maximum(np.abs(y - face) - 0.0055, rho - 0.219)
    u, v = _fold(x, z, 10, np.pi / 2)
    disc = cut(disc, np.maximum(np.abs(u - 0.176) - 0.018, np.abs(v) - 0.017), 0.004)
    disc = np.maximum(disc, -np.maximum(np.abs(rho - 0.036) - 0.0014, face + 0.001 - y))
    return rmin(_barrel(rho, y, 0.222), disc, 0.006)


def tyre19(x, y, z):
    return car.tyre(x, y, z, 0.248)


# ---------- panels cut out of the skin ----------

def frame_area(x, y, z):
    return _less(glasshouse(x, y, z) - 0.004, side_windows(x, y, z) - 0.001, sunroof(x, y, z) - GAP, gate(x, y, z) - GAP, windscreen(x, y, z) - GAP)


def _rear_surround(x, y, z):
    """All black from the top of the lamps' ledge to the spoiler."""
    return np.maximum(1.192 - z, 1.5 - x)


def gate_band_area(x, y, z):
    return tail_panel(x, y, z) + 0.0005


def light_bar_area(x, y, z):
    """One thin line across the car, doubled near the corners."""
    ay = np.abs(y)
    main = np.maximum(np.abs(z - 1.1060) - 0.0070, ay - 0.778)
    second = np.maximum(np.maximum(np.abs(z - 1.0850) - 0.0045, np.abs(ay - 0.655) - 0.120), 0.003 - np.abs(np.mod(ay, 0.08) - 0.04))
    return np.maximum(np.minimum(main, second), 1.85 - x)


def drl_area(x, y, z):
    """The strip of light under the bonnet, doubled where the lamps are."""
    ay = np.abs(y)
    zc = 0.9455 + 0.075 * np.maximum(0, x + 2.030)
    main = np.abs(z - zc) - 0.0055
    second = np.maximum(np.abs(z - zc + 0.0165) - 0.0036, 0.600 - ay)
    return np.maximum(np.minimum(main, second), x + 1.760)


def cells_area(x, y, z):
    """Two lit units in each headlamp."""
    u, d = np.abs(y) - 0.4 * (z - 0.808), 9.0
    for a, b in ((0.664, 0.724), (0.738, 0.798)):
        d = np.minimum(d, box2(u, z, ((a + b) / 2, 0.808), ((b - a) / 2, 0.0185), 0.006))
    return np.maximum(d, x + 1.80)


def lamp_cover_area(x, y, z):
    return np.maximum(np.maximum(_headlamp(np.abs(y), z), x + 1.60), lamp_band(x, y, z) + 0.002)


def fog_lamp_area(x, y, z):
    ay = np.abs(y)
    d = np.minimum(box2(ay, z, (0.803, 0.640), (0.0125, 0.0155), 0.005), box2(ay, z, (0.803, 0.598), (0.0125, 0.0155), 0.005))
    return np.maximum(d, x + 1.60)


LETTERS = {'S': car.LETTERS['S'], 'I': [(.5, 0, .5, 1)], 'E': [(1, 1, 0, 1), (0, .5, 1, .5), (0, 0, 1, 0)],
           'R': [(0, 0, 0, 1), (0, 1, 1, 1), (1, 1, 1, .5), (1, .5, .3, .5), (.5, .5, 1, 0)], 'A': [(0, 0, .5, 1), (.5, 1, 1, 0)]}


def _name(u, z, centre_z, width, height, letter, stroke):
    """The model name in plain, widely spaced strokes."""
    word, d = 'SIERRA', 1e9
    pitch = (width - letter) / (len(word) - 1)
    for i, ch in enumerate(word):
        ox, oz = -width / 2 + i * pitch, centre_z - height / 2
        for a, b, c, e in LETTERS[ch]:
            ax, az, bx, bz = ox + a * letter, oz + b * height, ox + c * letter, oz + e * height
            dx, dz = bx - ax, bz - az
            t = np.clip(((u - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz), 0, 1)
            d = np.minimum(d, np.hypot(u - ax - t * dx, z - az - t * dz) - stroke / 2)
    return d


def name_front_area(x, y, z):
    return np.maximum(_name(-y, z, 0.9080, 0.780, 0.0220, 0.034, 0.0062), x + 1.85)


def name_rear_area(x, y, z):
    return np.maximum(_name(y, z, 0.850, 0.690, 0.0220, 0.034, 0.0058), 1.9 - x)


def badge_area(x, y, z):
    """The small name on each front door, reading left to right on both sides."""
    return np.maximum(_name(-(x + 0.635) * np.sign(y), z, 0.612, 0.270, 0.0130, 0.020, 0.0044), 0.5 - np.abs(y))


def reflector_area(x, y, z):
    return np.maximum(box2(np.abs(y), z, (0.520, 0.590), (0.125, 0.0095), 0.003), 1.9 - x)


HANDLES = ((-0.098, 0.968), (0.940, 0.994))


def _handle(x, y, z, grow):
    d = 1e9
    for cx, cz in HANDLES:
        d = np.minimum(d, box2(x, z - 0.02 * (x - cx), (cx, cz), (0.097 + grow, 0.0145 + grow), 0.012 + grow))
    return np.maximum(d, 0.5 - np.abs(y))


def handle_area(x, y, z):
    return _handle(x, y, z, 0)


def cup_area(x, y, z):
    return _handle(x, y, z, 0.0045)


SEAMS = [
    ('side', [(-0.846, 1.116), (-0.898, 1.011), (-0.912, 0.900), (-0.912, 0.660), (-0.880, 0.520), (-0.866, 0.310)], 'both'),
    ('side', [(0.172, 1.122), (0.150, 1.010), (0.140, 0.850), (0.130, 0.310)], 'both'),
    ('side', [(1.180, 1.148), (1.200, 1.050), (1.200, 0.856)], 'both'),
    ('side', [(1.120, 1.512), (1.180, 1.152)], 'both'),
    ('side', [(-0.190, 1.519), (0.300, 1.519), (1.560, 1.519)], 'both'),
    ('side', [(1.490, 0.856), (1.490, 0.995), (1.500, 1.015), (1.520, 1.022), (1.755, 1.026), (1.777, 1.015), (1.786, 0.995),
              (1.780, 0.890), (1.718, 0.802)], 'left'),
    ('side', [(-1.728, 0.942), (-1.622, 0.832)], 'both'),
]

HUB_Z = WHEEL_R
_shared = dict(vars(car))
vars(car).update({k: v for k, v in list(globals().items()) if not k.startswith('__') and k not in ('car', 'np') and v is not _shared.get(k)})
car.under_band = car.frame_out = car.tail_lamp_zone = car.spoiler_zone = nothing
car.vent = fog_slot


# ---------- what to mesh: see parts.py and assemble.py ----------

def recipes(parts, panels, look):
    """Turn the Duster's lists into this car's."""
    C = car
    for n in ('under_spoiler', 'rear_tread', 'bumper_ribs', 'mudflaps', 'door_grips', 'handles', 'rear_wiper', 'motor', 'battery', 'cable', 'wheel_facets18'):
        parts.pop(n)
    for n in ('spoiler', 'fins', 'lamp_trim', 'grip_pocket', 'under_panel', 'fog_back', 'gate_recess', 'tail_white', 'tail_housing', 'tail_lamps', 'name_front'):
        panels.pop(n)
    for n, (f, *rest) in list(parts.items()):
        if hasattr(C, n):
            parts[n] = (getattr(C, n), *rest)
    NOSE = ((-2.18, 0, 0.72), (-1.55, 0.94, 1.02))
    TAIL = ((1.68, 0, 0.66), (2.24, 0.94, 1.70))
    deep = lambda d: (lambda x, y, z: skin(x, y, z) > -d)

    def part(name, shape, area, step, mirrored, keep, material, budget):
        parts[name] = (shape, area, step, mirrored, keep)
        look[name] = (material, budget)

    def sheet(name, up, outline, area, step, edge, material, budget, mirrored=True):
        panels[name] = (up, outline, area, step, mirrored, edge)
        look[name] = (material, budget)

    part('cladding', cladding, ((-2.20, 0, 0.20), (2.26, 0.98, 0.90)), 0.0100, True, None, 'gloss', 17000)
    part('lamp_panel', lamp_panel, NOSE, 0.0052, True, deep(0.054), 'gloss', 9000)
    part('grille_teeth', grille_teeth, ((-2.18, 0, 0.83), (-1.74, 0.82, 0.93)), 0.0038, True, deep(0.024), 'steel_black', 9000)
    part('slats', slats, ((-2.18, 0, 0.75), (-1.90, 0.55, 0.82)), 0.0036, True, deep(0.036), 'plastic', 4000)
    part('lower_grille', lower_grille, ((-2.20, 0, 0.39), (-1.90, 0.55, 0.56)), 0.0042, True, deep(0.044), 'plastic', 13000)
    part('bumper_frame', bumper_frame, ((-2.20, 0, 0.28), (-1.86, 0.70, 0.52)), 0.0062, True, deep(0.028), 'silver', 4200)
    part('rear_frame', rear_frame, ((1.96, 0, 0.31), (2.28, 0.72, 0.53)), 0.0062, True, deep(0.014), 'silver', 4000)
    part('vents', vents, ((-2.16, 0.74, 0.54), (-1.86, 0.86, 0.70)), 0.0036, True, deep(0.034), 'gloss', 3600)
    part('plate_front', plate_front, ((-2.17, -0.27, 0.52), (-2.12, 0.27, 0.66)), 0.0060, False, None, 'plate', 200)
    part('plate_rear', plate_rear, ((2.17, -0.27, 0.44), (2.22, 0.27, 0.59)), 0.0060, False, None, 'plate', 200)
    part('spoiler', spoiler, ((1.64, 0, 1.33), (2.12, 0.80, 1.67)), 0.0054, True, deep(0.010), 'paint', 9000)
    part('spoiler_under', spoiler_under, ((1.64, 0, 1.33), (2.12, 0.80, 1.67)), 0.0054, True, _under_side, 'gloss', 3000)
    part('stop_lamp', stop_lamp, ((2.06, -0.16, 1.56), (2.10, 0.16, 1.59)), 0.0025, False, None, 'red', 200)
    part('rails', rails, ((-0.16, 0.52, 1.48), (1.76, 0.63, 1.71)), 0.0066, True, deep(0.014), 'plastic', 2800)
    part('mirror', mirror, ((-0.76, 0.82, 1.08), (-0.50, 1.12, 1.28)), 0.0048, False, None, 'gloss', 2400)
    part('fin', fin, ((1.45, -0.04, 1.62), (1.78, 0.04, 1.74)), 0.0060, False, None, 'gloss', 600)
    look['well_liner'] = ('lining', 1600)
    parts['well_liner'] = (car.well_liner, ((-1.84, 0.42, 0.02), (1.84, 0.94, 0.82)), 0.0120, True, None)
    parts.pop('liner', None)
    parts['engine'] = (engine, ((-1.84, -0.70, 0.30), (-1.14, 0.70, 0.96)), *parts['engine'][2:])
    parts['fin'] = (fin, *parts['fin'][1:])
    T = WHEEL_R + 0.012
    part('tyre19', tyre19, ((-T, -0.125, -T), (T, 0.125, T)), 0.0070, False, None, 'rubber', 7000)
    R, F = ((-0.262, -0.11, -0.262), (0.262, 0.115, 0.262)), ((-0.262, 0.055, -0.262), (0.262, 0.115, 0.262))
    for size, body, bright in ((17, wheel_alloy17, wheel_facets17), (18, wheel_alloy18, wheel_facets18), (19, wheel_alloy19, wheel_facets19)):
        part(f'wheel_alloy{size}', body, R, 0.0044, False, None, 'steel_black', 11000)
        part(f'wheel_facets{size}', bright, F, 0.0032, False, None, 'alloy', 3400)
    part('wheel_cover17', wheel_cover17, R, 0.0052, False, None, 'alloy', 8000)

    sheet('drl', 0.0012, drl_area, NOSE, 0.0046, 0.004, 'lamp', 3000)
    sheet('lamp_cells', -0.013, cells_area, NOSE, 0.0055, 0.008, 'cells', 900)
    sheet('lamp_cover', -0.001, lamp_cover_area, NOSE, 0.0080, 0, 'lens', 1000)
    sheet('name_front', -0.004, name_front_area, ((-2.16, -0.42, 0.89), (-1.94, 0.42, 0.93)), 0.0030, 0.012, 'silver', 2600, False)
    sheet('name_rear', 0.004, name_rear_area, ((2.05, -0.37, 0.83), (2.22, 0.37, 0.87)), 0.0030, 0.005, 'silver', 2600, False)
    sheet('door_badge', 0.0030, badge_area, ((-0.79, -0.94, 0.60), (-0.48, 0.94, 0.625)), 0.0024, 0.003, 'silver', 2600, False)
    sheet('fog_lamps', -0.004, fog_lamp_area, ((-2.16, 0.76, 0.55), (-1.86, 0.85, 0.69)), 0.0050, 0.010, 'fog', 700)
    sheet('gate_band', -0.004, gate_band_area, ((1.90, 0, 1.05), (2.22, 0.86, 1.15)), 0.0080, 0.010, 'gloss', 1400)
    sheet('light_bar', 0.001, light_bar_area, ((1.90, 0, 1.07), (2.22, 0.84, 1.13)), 0.0046, 0.005, 'red', 2200)
    sheet('gate_rim', -0.003, C.gate_rim_area, ((1.70, 0, 1.17), (2.20, 0.76, 1.68)), 0.0090, 0.008, 'gloss', 1800)
    sheet('gate_glass', -0.006, C.rear_glass_area, ((1.70, 0, 1.18), (2.20, 0.62, 1.54)), 0.012, 0, 'glass', 700)
    sheet('reflectors', 0.008, reflector_area, ((1.95, 0.38, 0.57), (2.28, 0.67, 0.61)), 0.0060, 0.006, 'red', 300)
    sheet('handles', 0.0030, handle_area, ((-0.22, 0.80, 0.94), (1.06, 0.95, 1.02)), 0.0056, 0.003, 'paint', 700)
    sheet('handle_cups', 0.0014, cup_area, ((-0.22, 0.80, 0.93), (1.06, 0.95, 1.03)), 0.0056, 0, 'gloss', 600)
    sheet('glass_side', -0.008, C.side_glass_area, ((-0.80, 0.45, 1.10), (1.72, 0.92, 1.54)), 0.012, 0, 'glass', 2200)
    sheet('frame_black', -0.003, frame_area, ((-1.10, 0, 1.08), (2.16, 0.92, 1.70)), 0.0090, 0.008, 'gloss', 12000)
    sheet('glass_front', -0.004, C.front_glass_area, ((-1.14, 0, 1.10), (0.06, 0.82, 1.62)), 0.012, 0, 'glass', 1400)
    sheet('cowl', -0.006, C.cowl_area, ((-1.10, 0, 1.06), (-0.70, 0.82, 1.24)), 0.0080, 0, 'plastic', 700)
    sheet('bonnet', 0, C.bonnet_area, ((-2.18, 0, 0.93), (-0.80, 0.96, 1.24)), 0.0066, 0.007, 'paint', 11000)
    sheet('roof_paint', 0, C.roof_area, ((-1.14, 0, 1.08), (2.14, 0.92, 1.70)), 0.0090, 0.007, 'roof', 9000)
    sheet('sunroof_front', -0.001, sunroof_a, ((-0.14, 0, 1.52), (0.44, 0.48, 1.70)), 0.012, 0.014, 'gloss', 1200)
    sheet('sunroof_rear', -0.001, sunroof_b, ((0.36, 0, 1.52), (1.08, 0.48, 1.70)), 0.012, 0.014, 'gloss', 1200)
    for n, step in (('gate_paint', 0.0085), ('gate_inner', 0.018)):
        up, area, _, _, m, e = panels[n]
        panels[n] = (up, area, TAIL, step, m, e)
    up, area, _, step, m, e = panels['body_paint']
    panels['body_paint'] = (up, area, ((-2.18, 0, 0.22), (2.24, 0.96, 1.26)), step, m, e)


def sunroof_a(x, y, z):
    return np.maximum(sunroof(x, y, z), x - 0.3920) + 0.0015


def sunroof_b(x, y, z):
    return np.maximum(sunroof(x, y, z), 0.3920 - x) + 0.0015


# the number plate is on the bumper, so it stays put when the tailgate opens
GATE = ('gate_paint', 'gate_inner', 'gate_rim', 'gate_band', 'gate_glass', 'light_bar', 'name_rear', 'spoiler', 'spoiler_under', 'stop_lamp')
WHEELS = ('tyre17', 'tyre18', 'tyre19', 'wheel_steel17', 'wheel_cover17', 'wheel_alloy17', 'wheel_facets17', 'wheel_alloy18', 'wheel_facets18',
          'wheel_alloy19', 'wheel_facets19', 'brake', 'caliper')
SHOWN = ('tyre19', 'wheel_alloy19', 'wheel_facets19')
HIDDEN = ('engine',)
PIVOTS = {
    'tailgate': (1.735, 0.0, 1.590),
    'mirror_r': (-0.650, 0.872, 1.130), 'mirror_l': (-0.650, -0.872, 1.130),
    'wiper_a_pivot': (-1.007, -0.56, 1.174), 'wiper_b_pivot': (-1.007, 0.02, 1.174),
}
