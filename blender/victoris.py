"""The Maruti Victoris, as shapes: an unofficial likeness of the car sold in India.

Modelled from scratch. Proportions were measured from press photos and Maruti Suzuki's published
dimensions (4.36 m long, 1.795 m wide, 2.60 m wheelbase, 0.90 m front overhang). The maker's logo is left off on purpose.

Importing this file replaces the Duster's shapes in car.py with the ones below. What isn't replaced is shared: the
seats, dashboard, engine, tyres and brakes are simple stand-ins on both cars.
"""
import numpy as np

import car
from car import GAP, LINER_T, SKIN_T, _alloy, _barrel, _fold, _layer, _less, _ring2, sym, table, _run, _soften
from sdf import (Curve, Table2D, box, box2, capsule, cut, fillet, polygon, rmax, rmin, rot, smoothstep)

AXLE_F, AXLE_R, WHEEL_Y, WHEEL_R = -1.300, 1.300, 0.780, 0.346

# ---------- the outer skin ----------

_BROW, _BASE, _END = (-2.081, 0.956), (-1.029, 1.110), (1.640, 1.485)
_line = [  # x, z, corner radius
    (-2.000, 0.255, .04), (-2.105, 0.275, .05), (-2.125, 0.354, .04), (-2.171, 0.485, .06), (-2.189, 0.560, .03), (-2.186, 0.606, .02),
    (-2.158, 0.640, .03), (-2.160, 0.676, .03), (-2.186, 0.714, .03), (-2.158, 0.786, .04), (-2.166, 0.872, .03), (-2.131, 0.910, .03), (-2.081, 0.956, .05),
    (-2.030, 0.985, 0), (-1.930, 1.012, 0), (-1.829, 1.026, 0), (-1.729, 1.041, 0), (-1.628, 1.053, 0), (-1.527, 1.063, 0), (-1.397, 1.074, 0), (-1.200, 1.088, 0),
    (-1.029, 1.110, 0), (-0.836, 1.245, 0), (-0.681, 1.345, 0), (-0.526, 1.438, 0), (-0.425, 1.493, 0), (-0.320, 1.535, 0), (-0.200, 1.563, 0), (0.000, 1.584, 0),
    (0.325, 1.592, 0), (0.557, 1.588, 0), (0.867, 1.575, 0), (1.145, 1.557, 0), (1.400, 1.527, 0), (1.640, 1.485, .03),
    (2.040, 1.160, .03), (2.110, 1.146, .02), (2.132, 1.080, .04), (2.143, 0.949, .10), (2.122, 0.802, .06), (2.136, 0.708, .04), (2.128, 0.640, .02), (2.156, 0.618, .02),
    (2.156, 0.493, .06), (2.120, 0.370, .06), (1.800, 0.290, .05)]
# corners at the nose and tail, one even curve over the bonnet and one over the glass and roof
_a, _b = [next(i for i, p in enumerate(_line) if p[:2] == q) for q in (_BASE, _END)]
_c = next(i for i, p in enumerate(_line) if p[:2] == _BROW)
_top = [p[:2] for p in _line]
SIDE = np.concatenate([fillet([p[:2] for p in _line[_b:]] + [p[:2] for p in _line[:_c + 1]], [0] + [p[2] for p in _line[_b + 1:]] + [p[2] for p in _line[:_c]] + [0]),
                       _run(_top[_c:_a + 1])[1:], _run(_top[_a:_b + 1])[1:-1]])
_side = Table2D(lambda u, v: polygon(u, v, SIDE), -2.7, 2.7, -0.2, 2.1, 0.0025, key=SIDE)
_soften(_side, 0.98, 1.03, 5)

# From here on, measured from 40 points matched between a side, a front and a rear photo, good to about 5 mm.
_width = Curve([(0.0, 0.77), (0.28, 0.800), (0.384, 0.846), (0.58, 0.850), *map(tuple, _run(
    [(0.80, 0.849), (0.90, 0.840), (0.976, 0.823), (1.026, 0.804), (1.112, 0.766), (1.300, 0.697), (1.463, 0.638), (1.540, 0.602), (1.640, 0.545), (1.80, 0.46)], 0.05))], blur=0.014)

# how far the nose and tail fall back towards the corners, seen from above
_nose_hi = Curve([(0, 0), (0.25, 0.005), (0.449, 0.028), (0.55, 0.088), (0.637, 0.165), (0.73, 0.245), (0.79, 0.310), (0.822, 0.380), (0.86, 0.50), (1.4, 2.6)], blur=0.03, smooth=True)
_nose_lo = Curve([(0, 0), (0.335, 0.006), (0.50, 0.040), (0.630, 0.110), (0.70, 0.135), (0.750, 0.163), (0.775, 0.225), (0.800, 0.300), (0.833, 0.400), (0.86, 0.50), (1.4, 2.4)], blur=0.02, smooth=True)
_tail = Curve([(0, 0), (0.30, 0.018), (0.45, 0.038), (0.57, 0.064), (0.635, 0.082), (0.70, 0.128), (0.773, 0.205), (0.80, 0.280), (0.827, 0.400), (0.855, 0.500), (1.4, 2.6)], blur=0.025, smooth=True)


def half_width(x, z):
    w = _width(z)
    rear = smoothstep(0.62, 1.10, x + 0.45 * (z - 0.80))
    front = smoothstep(-0.72, -1.02, x - 0.25 * (z - 0.80))
    band = smoothstep(1.090, 0.960, z) * smoothstep(0.36, 0.60, z)
    w = w + (0.024 * rear + 0.022 * front) * band
    # the doors turn in along a crease, then out again above the sill
    door = smoothstep(-0.84, -0.66, x) * smoothstep(0.86, 0.62, x)
    w = w - door * 0.016 * smoothstep(0.76, 0.655, z) * smoothstep(0.40, 0.50, z)
    w = w - 0.055 * smoothstep(-1.20, -1.60, x) * smoothstep(0.86, 0.97, z)
    up = smoothstep(1.03, 1.25, z)
    return w - up * (0.030 * (np.maximum(0.10 - x, 0) / 1.1) ** 2.2 + 0.078 * (np.maximum(x - 0.5, 0) / 1.2) ** 1.6)


def _plan(x, ay, z):
    """That fall-back at a point, and how steeply it grows sideways."""
    n = smoothstep(-1.42, -1.72, x)
    hi = smoothstep(0.745, 0.810, z)
    t = smoothstep(1.35, 1.75, x)
    k = 1 + 0.35 * smoothstep(1.12, 1.20, z)
    s = (0.050 + 0.200 * smoothstep(1.03, 1.12, z)) * smoothstep(0.30, -0.35, x) * (1 - n)
    back = -n * (hi * _nose_hi(ay) + (1 - hi) * _nose_lo(ay)) + t * k * _tail(ay) - s * (ay / 0.9) ** 2.4
    grow = n * (hi * _nose_hi.slope(ay) + (1 - hi) * _nose_lo.slope(ay)) + t * k * _tail.slope(ay) + s * 2.67 * (ay / 0.9) ** 1.4
    return back, grow


def flank(x, ay, z):
    """The sides alone."""
    return (ay - half_width(x, z)) / np.sqrt(1 + _width.slope(z) ** 2)


def _bonnet_relief(x, ay):
    """A broad raised middle, with a soft step down to each wing."""
    edge = 0.395 + 0.24 * (x + 1.95)
    return 0.016 * smoothstep(edge + 0.050, edge - 0.035, ay) * smoothstep(-2.02, -1.72, x) * smoothstep(-0.98, -1.12, x)


def _plate_dish(x, ay, z):
    """The dished panel round the rear number plate."""
    side = smoothstep(0.012, -0.022, ay - (0.374 + 0.78 * (0.940 - z)))
    return (0.018 + 0.036 * smoothstep(0.800, 0.915, z)) * side * smoothstep(0.952, 0.922, z) * smoothstep(0.715, 0.790, z) * (x > 1.8)


def _nose_step(x, ay, z):
    """The nose tucks in under its brow, and rolls out again below."""
    return 0.012 * smoothstep(0.62, 0.48, ay) * smoothstep(0.870, 0.840, z) * smoothstep(0.795, 0.830, z) * (x < -1.8)


def skin(x, y, z):
    ay = np.abs(y)
    t = ay / 0.9
    high = smoothstep(1.05, 1.22, z)
    back, grow = _plan(x, ay, z)
    xe = x + back + _plate_dish(x, ay, z) - _nose_step(x, ay, z)
    ze = z + smoothstep(0.86, 1.0, z) * 0.036 * t ** 2.2
    ze = ze - _bonnet_relief(x, ay)
    e = 0.004
    lean = grow * (_side(xe + e, ze) - _side(xe - e, ze)) / (2 * e)
    s = _side(xe, ze) / np.sqrt(1 + lean ** 2)
    return rmax(s, flank(x, ay, z), 0.026 + 0.012 * high)


# ---------- regions, seen straight on ----------

_dlo = table([(1.372, 1.478), (0.950, 1.500), (0.215, 1.503), (-0.050, 1.474), (-0.270, 1.394), (-0.480, 1.277), (-0.655, 1.160),
              (-0.785, 1.066), (0.200, 1.074), (1.200, 1.092), (1.772, 1.108), (1.590, 1.335)],
             [0.05, 0.6, 0.6, 0.4, 0.5, 0.6, 0.6, 0.012, 0.5, 0.5, 0.02, 0.2])
_win_f = table([(0.162, 1.472), (-0.040, 1.446), (-0.250, 1.366), (-0.455, 1.250), (-0.612, 1.100), (0.126, 1.102)],
               [0.02, 0.3, 0.5, 0.5, 0.02, 0.02])
_win_r = table([(0.322, 1.474), (0.930, 1.468), (1.002, 1.310), (0.994, 1.122), (0.300, 1.108)], [0.02, 0.05, 0.12, 0.05, 0.02])
_win_q = table([(1.040, 1.462), (1.345, 1.448), (1.540, 1.318), (1.702, 1.138), (1.172, 1.126), (1.096, 1.330)],
               [0.02, 0.06, 0.2, 0.015, 0.02, 0.4])
_screen = table(sym([(0.566, 1.4965), (0.680, 1.135)]), 0.030)
_rear_glass = table(sym([(0.470, 1.455), (0.532, 1.388), (0.557, 1.335), (0.575, 1.283), (0.607, 1.212), (0.638, 1.160)]), [0.04, 0.06, 0.1, 0.1, 0.1, 0.02] + [0.02, 0.1, 0.1, 0.1, 0.06, 0.04])
_gate = table(sym([(0.545, 1.90), (0.575, 1.490), (0.591, 1.420), (0.611, 1.336), (0.622, 1.263), (0.636, 1.192), (0.650, 1.142), (0.628, 1.090), (0.620, 0.650)]), 0.012)
_roof_zone = table([(-1.10, 1.128), (-0.80, 1.080), (0.20, 1.080), (1.20, 1.098), (1.80, 1.122), (1.93, 1.158),
                    (2.30, 1.160), (2.30, 1.95), (-1.10, 1.95)], 0)
_arch = {}
for _name, _ax, _s in (('f', AXLE_F, -1), ('r', AXLE_R, 1)):
    _outer = [(0.488, 0.10), (0.488, 0.420), (0.440, 0.640), (0.385, 0.775), (0.270, 0.842), (-0.235, 0.842),
              (-0.355, 0.775), (-0.430, 0.590), (-0.488, 0.370), (-0.488, 0.10)]
    _inner = [(0.366, 0.00), (0.366, 0.440), (0.312, 0.665), (0.205, 0.745), (-0.175, 0.745), (-0.290, 0.665),
              (-0.362, 0.440), (-0.362, 0.00)]
    _arch[_name] = (table([(_ax + _s * a, b) for a, b in _outer][::_s], 0.05),
                    table([(_ax + _s * a, b) for a, b in _inner][::_s], 0.07))
# front, seen head on: the black bar with a leg down each corner, the bumper's edge, the lower mesh and the skid plate
_wing = table(sym([(0.400, 0.703), (0.505, 0.704), (0.561, 0.737), (0.717, 0.734), (0.750, 0.711), (0.761, 0.628), (0.773, 0.432), (0.756, 0.436),
                   (0.744, 0.572), (0.717, 0.617), (0.650, 0.633), (0.561, 0.637), (0.400, 0.641)]), 0.010, 0.002)
_leg = table([(0.733, 0.612), (0.758, 0.620), (0.769, 0.446), (0.757, 0.446)], 0.004, 0.002)
_bumper_f = table([(-0.467, 0.580), (0.467, 0.580), (0.528, 0.541), (0.606, 0.467), (0.661, 0.433), (0.710, 0.424), (1.20, 0.418), (1.20, 0.0), (-1.20, 0.0),
                   (-1.20, 0.418), (-0.710, 0.424), (-0.661, 0.433), (-0.606, 0.467), (-0.528, 0.541)],
                  [0.03, 0.03, 0.10, 0.10, 0.06, 0.10, 0, 0, 0, 0, 0.10, 0.06, 0.10, 0.10])
_mesh = table(sym([(0.405, 0.487), (0.508, 0.359)]), 0.010)
_skid_f = table(sym([(0.580, 0.338), (0.692, 0.298), (0.707, 0.264), (0.690, 0.18)]), 0.010)
_skid_r = table(sym([(0.550, 0.551), (0.600, 0.531), (0.640, 0.478), (0.686, 0.400), (0.670, 0.34)]), 0.018)
_lamp_side = table([(1.900, 1.158), (2.35, 1.158), (2.35, 1.070), (2.078, 1.070), (1.965, 0.960), (1.715, 0.945)],
                   [0.02, 0, 0, 0.01, 0.02, 0.006])
_lamp_red = table([(1.985, 1.142), (2.35, 1.142), (2.35, 1.109), (2.022, 1.105), (1.955, 0.988), (1.905, 0.984)],
                  [0.05, 0, 0, 0.03, 0.006, 0.006])
_spoiler = table([(1.420, 1.5225), (1.500, 1.5115), (1.590, 1.5025), (1.767, 1.485), (1.760, 1.462), (1.620, 1.420), (1.420, 1.400)],
                 [0.01, 0.4, 0.4, 0.006, 0.006, 0.05, 0.01], 0.003)
_rail = table([(-0.425, 1.430), *map(tuple, _run([(-0.415, 1.452), (-0.330, 1.518), (-0.139, 1.578), (0.000, 1.592), (0.322, 1.601), (0.552, 1.597), (0.859, 1.584),
                                                 (1.136, 1.572), (1.390, 1.535), (1.462, 1.465)], 0.05)), (1.470, 1.430)], 0, 0.003)


def windscreen(x, y, z):
    return np.maximum(_screen(y, z + 0.036 * (np.abs(y) / 0.9) ** 2.2), np.maximum(x - 0.10, -1.150 - x))


def gate(x, y, z):
    return np.maximum(_gate(y, z), 1.530 - x)


def rear_glass(x, y, z):
    return np.maximum(_rear_glass(y, z), 1.5 - x)


def sunroof(x, y, z, x0=-0.06, x1=0.90, hw=0.420):
    return np.maximum(box2(x, y, ((x0 + x1) / 2, 0), ((x1 - x0) / 2, hw), 0.05), 1.45 - z)


def lamp_band(x, y, z):
    """Headlamps joined by a slim grille. Each lamp is deepest near the corner, then sweeps up to a point."""
    ay = np.abs(y)
    top = np.interp(ay, [0, 0.46, 0.80, 0.90], [0.919, 0.914, 0.953, 0.957]) + 0.008 * smoothstep(-1.82, -1.62, x)
    low = np.interp(ay, [0, 0.483, 0.630, 0.90], [0.856, 0.859, 0.811, 0.811])
    low = np.maximum(low, 0.816 + np.maximum(0, x + 1.825) * 0.670)
    return np.maximum(np.maximum(z - top, (low - z) * 0.88), x + 1.55)


def bonnet(x, y, z):
    ay = np.abs(y)
    reach = np.interp(x, [-2.10, -1.98, -1.80, -1.60, -1.41, -1.26, -1.14, -1.09, -1.015, -0.96], [0.640, 0.725, 0.785, 0.793, 0.800, 0.816, 0.812, 0.775, 0.684, 0.60])
    return np.maximum(np.maximum(ay - reach, x + 0.80), 0.90 - z)


def cowl(x, y, z):
    ay = np.abs(y)
    at = x - 0.250 * (ay / 0.9) ** 2.4
    return np.maximum(np.maximum(-1.052 - at, at + 0.93), np.maximum(ay - 0.690, 1.05 - z))


def wing(x, y, z):
    return np.maximum(_wing(y, z), x + 1.70)


def nothing(x, y, z):
    return np.ones(np.broadcast(x, y, z).shape)


def tail_lamp_zone(x, y, z):
    return np.maximum(_lamp_side(x, z), 0.652 - np.abs(y))


def tail_panel(x, y, z):
    """The dark strip the light bar sits on."""
    return np.maximum(np.maximum(np.abs(z + 0.036 * (np.abs(y) / 0.9) ** 2.2 - 1.1290) - 0.0270, np.abs(y) - 0.630), 1.85 - x)


def clad_region(x, y, z):
    sill = np.maximum(z - 0.388, np.abs(x) - 1.35)
    nose = np.maximum(_bumper_f(y, z), x + 1.62)
    tail = np.maximum(z - np.interp(x, [1.62, 1.68, 1.765, 1.90, 1.99, 2.07, 2.11], [0.500, 0.506, 0.518, 0.532, 0.558, 0.612, 0.632]), 1.62 - x)
    return np.minimum(np.minimum(sill, car.arch_out(x, z)), np.minimum(nose, tail))


def cladding(x, y, z):
    arch = smoothstep(0.012, -0.030, car.arch_out(x, z))
    grow = 0.006 + 0.015 * arch * smoothstep(1.95, 1.80, np.abs(x)) + car.arch_lip(x, z)
    s = np.maximum(skin(x, y, z) - grow, -car._hollow(x, y, z, SKIN_T))
    s = np.maximum(s, -car.wells(x, y, z))
    s = rmax(s, clad_region(x, y, z) + GAP, 0.008)
    s = cut(s, wing(x, y, z) - 0.002)
    return cut(s, np.maximum(_mesh(y, z), x + 1.80) - 0.002)


# ---------- nose ----------

def _along(x, ay):
    """How far round the corner a point on the lamp is."""
    return ay * 0.80 + (x + 2.15) * 0.62


def _cell(x, ay, z, grow=0.0):
    return box2(_along(x, ay), z, (0.745, 0.862), (0.022 + grow, 0.022 + grow), 0.012)


def lamp_panel(x, y, z):
    ay = np.abs(y)
    sink = 0.005 + 0.022 * smoothstep(0.462, 0.446, ay)
    sink = sink + 0.020 * smoothstep(0.004, -0.004, _cell(x, ay, z, 0.008)) * (ay > 0.5)
    return rmax(_layer(x, y, z, -sink, 0.062), lamp_band(x, y, z) - 0.008, 0.001)


def grille_teeth(x, y, z):
    """Small upright blocks under the bright bar."""
    ay = np.abs(y)
    u = np.abs(np.mod(y + 0.026, 0.052) - 0.026)
    d = np.maximum(np.maximum(u - 0.0215, np.abs(z - 0.870) - 0.0085), ay - 0.440)
    return rmax(_layer(x, y, z, -0.014, 0.034), np.maximum(d, x + 1.90), 0.002)


def bumper_frame(x, y, z):
    """The bright skid plate under the nose."""
    return rmax(_layer(x, y, z, 0.022, 0.040), np.maximum(_skid_f(y, z), x + 1.80), 0.012)


def rear_frame(x, y, z):
    return rmax(_layer(x, y, z, 0.022, 0.024), np.maximum(_skid_r(y, z), 1.90 - x), 0.012)


def lower_grille(x, y, z):
    ay = np.abs(y)
    back = np.maximum(_layer(x, y, z, -0.030, 0.066), np.maximum(_mesh(y, z) - 0.006, x + 1.80))
    ribs = np.abs(np.mod(ay + 0.045, 0.090) - 0.045) - 0.0060
    blades = np.minimum(np.abs(z - 0.394), np.abs(z - 0.421)) - 0.0050
    face = np.maximum(np.minimum(ribs, blades), np.maximum(_mesh(y, z) + 0.001, x + 1.80))
    return np.minimum(back, np.maximum(_layer(x, y, z, -0.008, 0.034), face))


def upper_bar(x, y, z):
    """The black bar across the nose: two slatted openings, and a slatted leg down each corner."""
    ay = np.abs(y)
    hole = box2(ay, z, (0.233, 0.670), (0.128, 0.0265), 0.005)
    ribs = np.abs(np.mod(ay - 0.105, 0.0853) - 0.04265) - 0.0375
    slats = np.maximum(hole, ribs)
    leg = _leg(ay, z)
    steps = np.abs(np.mod(z - 0.446, 0.029) - 0.0145) - 0.0105
    holes = np.minimum(slats, np.maximum(leg, steps))
    fog = np.hypot(ay - 0.722, z - 0.676) - 0.026
    s = np.maximum(_layer(x, y, z, -0.012, 0.055), wing(x, y, z) - 0.004)
    s = cut(s, np.maximum(holes, -(skin(x, y, z) + 0.042)))
    return cut(s, np.maximum(fog, -(skin(x, y, z) + 0.036)))


def fog_ring(x, y, z):
    return np.maximum(np.hypot(np.abs(y) - 0.722, z - 0.676) - 0.0205, x + 1.6)


def plate_front(x, y, z):
    return rmax(box(x, y, z, (-2.200, 0, 0.487), (0.004, 0.250, 0.056), 0.003), np.abs(y) - 0.25, 0.002)


def plate_rear(x, y, z):
    u, v = rot(x - 2.106, z - 0.860, 15)
    return box(u, y, v, (0, 0, 0), (0.004, 0.250, 0.056), 0.003)


# ---------- tail, sides and roof ----------

def spoiler(x, y, z):
    """A roof extension. Its outer ends slope down to thin points where the glass strips begin."""
    ay = np.abs(y)
    t = ay / 0.9
    back = x - 1.529
    edge = 1.420 + 0.285 * back
    side = (ay - 0.589 + 0.513 * back + 0.84 * (z - edge)) / 1.40
    front = 1.492 - x
    low = np.maximum(edge - 0.006 - 0.030 * smoothstep(0.50, 0.36, ay) - z, front)
    wedge = rmax(rmax(_spoiler(x + 0.080 * t ** 2.4, z + 0.036 * t ** 2.2), side, 0.004), low, 0.004)
    return np.minimum(wedge, np.maximum(np.maximum(skin(x, y, z) - 0.0026, edge - z), np.maximum(front, 0.40 - ay)))


def gate_trim_area(x, y, z):
    """The thin bright line down each side of the rear glass."""
    return np.maximum(np.maximum(np.abs(_gate(y, z) + 0.0050) - 0.0030, np.abs(z - 1.280) - 0.130), 1.5 - x)


def stop_lamp(x, y, z):
    t = np.abs(y) / 0.9
    return box(x + 0.080 * t ** 2.4, y, z + 0.036 * t ** 2.2, (1.764, 0, 1.471), (0.0035, 0.130, 0.0050), 0.002)


def rails(x, y, z):
    yc = 0.576 - 0.090 * np.clip((x + 0.40) / 1.85, 0, 1)
    return rmax(_rail(x, z), np.abs(np.abs(y) - yc) - 0.0155, 0.008)


_moved = {n: getattr(car, n) for n in ('fin', 'wiper', 'engine', 'motor')}


# The mirror, triangulated from three photos. v runs outwards along the glass, u backwards out of it.
_pod = table([(-0.090, 1.092), (-0.094, 1.165), (-0.082, 1.206), (-0.052, 1.221), (0.020, 1.221), (0.066, 1.211), (0.090, 1.180), (0.095, 1.140), (0.083, 1.100), (0.050, 1.081), (-0.060, 1.080)],
             [0.015, 0.05, 0.03, 0.04, 0.1, 0.04, 0.04, 0.05, 0.02, 0.05, 0.015], 0.002)
_pod_deep = Curve([(-0.20, 0.205), (-0.10, 0.195), (-0.05, 0.172), (0.013, 0.135), (0.06, 0.097), (0.10, 0.068), (0.20, 0.060)], blur=0.02)


def _pod_axes(x, y):
    return rot(x + 0.562, y - 0.893, -9)


def _mirror_pod(u, v, z):
    e = np.minimum(-_pod(v, z), 0.066)
    return rmax((np.hypot(np.maximum(-u, 0) / _pod_deep(v), 1 - e / 0.066) - 1) * 0.062, u, 0.005)


def mirror(x, y, z):
    """The cap: squarer than the Duster's, and swept back towards its outer end."""
    u, v = _pod_axes(x, y)
    pod = _mirror_pod(u, v, z)
    return rmax(rmax(pod, 1.1230 - z, 0.002), u + 0.0115, 0.002)


def mirror_lower(x, y, z):
    """The black half: its face carries the indicator, and a stout foot ties it to the door."""
    u, v = _pod_axes(x, y)
    pod = _mirror_pod(u, v, z)
    s = cut(pod + 0.0012, np.maximum(np.maximum(1.1218 - z, u + 0.0103), -(pod + 0.012)))
    s = cut(s, np.maximum(_pod(v, z) + 0.0110, -0.0115 - u))
    s = cut(s, np.maximum(_mirror_slot(u, v, z), -(pod + 0.0045)))
    return rmin(s, box(x, y, z, (-0.690, 0.785, 1.086), (0.050, 0.075, 0.022), 0.018), 0.008)


def _mirror_slot(u, v, z):
    return np.maximum(np.maximum(np.abs(z - 1.1130 - 0.05 * (v - 0.05)) - 0.0050, 0.010 - v), u + 0.020)


def mirror_lamp(x, y, z):
    """The indicator along the front of the mirror."""
    u, v = _pod_axes(x, y)
    pod = _mirror_pod(u, v, z)
    return np.maximum(np.maximum(_mirror_slot(u, v, z) + 0.0006, pod + 0.0014), -(pod + 0.0060))


def mirror_glass(x, y, z):
    u, v = _pod_axes(x, y)
    return rmax(_pod(v, z) + 0.0100, np.abs(u + 0.0105) - 0.0030, 0.001)


def fin(x, y, z):
    return _moved['fin'](x + 0.240, y, z + 0.044)


def wiper(x, y, z, y0):
    return _moved['wiper'](x + 0.028, y, z - 0.004, y0)


def engine(x, y, z):
    return _moved['engine'](x - 0.02, y, z)


def motor(x, y, z):
    return _moved['motor'](x - 0.02, y, z)


HANDLES = ((0.068, 0.972), (1.008, 1.020))


def handles(x, y, z):
    ay, d = np.abs(y), 1e9
    for cx, cz in HANDLES:
        w = half_width(np.asarray(cx), np.asarray(cz))
        bar = box(x, ay, z, (cx, w + 0.020, cz), (0.116, 0.0085, 0.0130), 0.008)
        feet = np.minimum(box(x, ay, z, (cx - 0.092, w + 0.006, cz), (0.014, 0.018, 0.010), 0.006),
                          box(x, ay, z, (cx + 0.092, w + 0.006, cz), (0.014, 0.018, 0.010), 0.006))
        d = np.minimum(d, rmin(bar, feet, 0.006))
    return d


def rear_wiper(x, y, z):
    return np.minimum(capsule(x, y, z, (1.990, 0.0, 1.212), (1.960, -0.33, 1.222), 0.008),
                      box(x, y, z, (1.992, 0, 1.206), (0.018, 0.034, 0.016), 0.010))


# ---------- under the floor, simplified. Positions are schematic. ----------

def gas_tanks(x, y, z):
    """Two CNG cylinders under the boot floor."""
    d = 1e9
    for cx in (1.700, 1.945):
        tank = capsule(x, y, z, (cx, -0.36, 0.500), (cx, 0.36, 0.500), 0.112)
        straps = np.maximum(np.hypot(x - cx, z - 0.500) - 0.118, np.abs(np.abs(y) - 0.21) - 0.018)
        d = np.minimum(d, np.minimum(tank, straps))
    return np.minimum(d, capsule(x, y, z, (1.70, 0.44, 0.52), (1.945, 0.44, 0.52), 0.014))


def drive_rear(x, y, z):
    """The shaft and rear gears that all-wheel drive adds."""
    shaft = capsule(x, y, z, (-1.150, 0.12, 0.440), (1.150, 0.0, 0.400), 0.030)
    joints = np.minimum(capsule(x, y, z, (0.02, 0.055, 0.420), (0.10, 0.052, 0.418), 0.052),
                        capsule(x, y, z, (1.03, 0.0, 0.402), (1.10, 0.0, 0.401), 0.060))
    diff = box(x, y, z, (AXLE_R - 0.02, 0, 0.390), (0.130, 0.110, 0.085), 0.050)
    axle = capsule(x, y, z, (AXLE_R, -0.66, WHEEL_R), (AXLE_R, 0.66, WHEEL_R), 0.020)
    return np.minimum(np.minimum(shaft, joints), rmin(diff, axle, 0.02))


# ---------- wheels ----------

_window = table([(0.122, -0.054), (0.190, -0.038), (0.203, 0.060), (0.158, 0.040), (0.128, -0.008)], 0.006, 0.001)
_facet = table([(0.127, -0.060), (0.190, -0.046), (0.212, -0.004), (0.207, 0.058), (0.196, 0.040)], 0.002, 0.001)


def wheel_alloy17(x, y, z):
    """Five windows cut on a slant, like a turbine."""
    u, v = _fold(x, z, 5, -np.pi / 2)
    return _alloy(x, y, z, 0.222, -_window(u, v), dish=0.018, hub_r=0.040, bevel=0.012)


def wheel_facets(x, y, z):
    """The bright cut faces of the machined wheel."""
    u, v = _fold(x, z, 5, -np.radians(135))
    rho = np.hypot(x, z)
    face = 0.090 - 0.018 * np.exp(-((rho - 0.03) / 0.10) ** 2)
    flat = np.maximum(_facet(u, v), np.maximum(y - face - 0.0035, face - 0.004 - y))
    lip = _ring2(rho, y, 0.2255, 0.0060, 0.1035, 0.0040, 0.002)
    return np.minimum(flat, lip)


def wheel_cover17(x, y, z):
    """A plain full cover over a steel wheel. The real cover's pattern isn't in our sources."""
    rho = np.hypot(x, z)
    face = 0.086 + 0.012 * np.exp(-(rho / 0.12) ** 2)
    disc = np.maximum(np.abs(y - face) - 0.0055, rho - 0.219)
    u, v = _fold(x, z, 10, np.pi / 2)
    disc = cut(disc, np.maximum(np.abs(u - 0.176) - 0.018, np.abs(v) - 0.017), 0.004)
    disc = np.maximum(disc, -np.maximum(np.abs(rho - 0.036) - 0.0014, face + 0.001 - y))
    return rmin(_barrel(rho, y, 0.222), disc, 0.006)


# ---------- panels cut out of the skin ----------

def _rear_surround(x, y, z):
    return np.maximum(np.maximum(_rear_glass(y, z) - 0.110, 1.158 - z), 1.5 - x)


def gate_band_area(x, y, z):
    return np.maximum(tail_panel(x, y, z) + 0.0005, gate(x, y, z) + GAP)


def light_bar_area(x, y, z):
    """The light that joins the two tail lamps, in short blocks."""
    ay = np.abs(y)
    gaps = np.abs(np.mod(ay, 0.0560) - 0.0280) - 0.0255
    return np.maximum(np.maximum(np.abs(z + 0.036 * (ay / 0.9) ** 2.2 - 1.1290) - 0.0140, gaps), np.maximum(ay - 0.620, 1.9 - x))


def tail_lamp_area(x, y, z):
    return np.maximum(_lamp_red(x, z), 0.662 - np.abs(y))


def drl_area(x, y, z):
    """Five slanted blocks along the top of each lamp."""
    ay = np.abs(y)
    s = _along(x, ay) - 0.95 * (z - 0.910)
    blocks = np.abs(np.mod(s - 0.375, 0.0880) - 0.0440) - 0.0375
    d = np.maximum(blocks, np.maximum(0.375 - s, s - 0.815))
    top = np.interp(_along(x, ay), [0.39, 0.82], [0.904, 0.944])
    return np.maximum(np.maximum(d, np.abs(z - top + 0.0135) - 0.0135), np.maximum(0.455 - ay, x + 1.55))


def cells_area(x, y, z):
    ay = np.abs(y)
    return np.maximum(_cell(x, ay, z), np.maximum(0.5 - ay, x + 1.6))


def grille_bar_area(x, y, z):
    return np.maximum(np.maximum(np.abs(z - 0.8920) - 0.0080, np.abs(y) - 0.456), x + 1.9)


def under_area(x, y, z):
    return wing(x, y, z) - 0.010


LETTERS = {**car.LETTERS,
           'V': [(0, 1, .5, 0), (.5, 0, 1, 1)], 'I': [(.5, 0, .5, 1)],
           'C': [(1, 1, 0, 1), (0, 1, 0, 0), (0, 0, 1, 0)],
           'O': [(0, 0, 0, 1), (0, 1, 1, 1), (1, 1, 1, 0), (1, 0, 0, 0)]}


def _name(u, z, centre_z, width, height, letter, stroke):
    word, d = 'VICTORIS', 1e9
    wide = [0.30 if c == 'I' else 1.0 for c in word]
    space = (width - letter * sum(wide)) / (len(word) - 1)
    ox, oz = -width / 2, centre_z - height / 2
    for ch, w in zip(word, wide):
        for a, b, c, e in LETTERS[ch]:
            ax, az, bx, bz = ox + a * letter * w, oz + b * height, ox + c * letter * w, oz + e * height
            dx, dz = bx - ax, bz - az
            t = np.clip(((u - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz), 0, 1)
            d = np.minimum(d, np.hypot(u - ax - t * dx, z - az - t * dz) - stroke / 2)
        ox += letter * w + space
    return d


def name_rear_area(x, y, z):
    return np.maximum(_name(y, z, 0.977, 0.470, 0.026, 0.042, 0.0072), 1.9 - x)


def reflector_area(x, y, z):
    return np.maximum(box2(np.abs(y), z, (0.486, 0.581), (0.084, 0.018), 0.008), 1.9 - x)


def cup_area(x, y, z):
    d = 1e9
    for cx, cz in HANDLES:
        d = np.minimum(d, np.hypot((x - cx) / 1.35, z - cz) - 0.036)
    return np.maximum(d, 0.5 - np.abs(y))


SEAMS = [
    ('side', [(-0.800, 1.076), (-0.862, 1.000), (-0.880, 0.900), (-0.880, 0.560), (-0.850, 0.395)], 'both'),
    ('side', [(0.228, 1.074), (0.224, 0.900), (0.196, 0.395)], 'both'),
    ('side', [(1.196, 1.092), (1.200, 0.985), (1.188, 0.905), (1.150, 0.848)], 'both'),
    ('side', [(1.345, 0.888), (1.530, 0.888), (1.543, 0.901), (1.543, 1.023), (1.530, 1.036), (1.345, 1.036),
              (1.332, 1.023), (1.332, 0.901), (1.345, 0.888)], 'left'),
    ('side', [(-1.655, 0.945), (-1.580, 0.905), (-1.520, 0.852)], 'both'),
]

HUB_Z = WHEEL_R
_shared = dict(vars(car))
vars(car).update({k: v for k, v in list(globals().items()) if not k.startswith('__') and k not in ('car', 'np') and v is not _shared.get(k)})
car.under_band, car.frame_out, car.vent, car.spoiler_zone = wing, nothing, nothing, nothing


# ---------- what to mesh: see parts.py and assemble.py ----------

def recipes(parts, panels, look):
    """Turn the Duster's lists into this car's."""
    C = car
    for n in ('under_spoiler', 'rear_tread', 'bumper_ribs', 'mudflaps', 'vents', 'door_grips', 'tyre18', 'wheel_steel17', 'wheel_alloy18', 'wheel_facets18'):
        parts.pop(n)
    for n in ('spoiler', 'fins', 'lamp_trim', 'grip_pocket', 'name_front', 'under_panel', 'fog_back', 'gate_recess', 'tail_white', 'door_badge'):
        panels.pop(n)
    for n, (f, *rest) in list(parts.items()):
        if hasattr(C, n):
            parts[n] = (getattr(C, n), *rest)
    NOSE = ((-2.24, 0, 0.22), (-1.50, 0.92, 1.02))
    deep = lambda d: (lambda x, y, z: skin(x, y, z) > -d)

    def part(name, shape, area, step, mirrored, keep, material, budget):
        parts[name] = (shape, area, step, mirrored, keep)
        look[name] = (material, budget)

    def sheet(name, up, outline, area, step, edge, material, budget):
        panels[name] = (up, outline, area, step, True, edge)
        look[name] = (material, budget)

    part('cladding', cladding, ((-2.24, 0, 0.20), (2.22, 0.96, 0.90)), 0.0105, True, None, 'plastic', 15000)
    part('lamp_panel', lamp_panel, NOSE, 0.0062, True, deep(0.052), 'gloss', 5500)
    part('grille_teeth', grille_teeth, ((-2.20, 0, 0.85), (-1.85, 0.47, 0.89)), 0.0040, True, deep(0.030), 'gloss', 3500)
    part('bumper_frame', bumper_frame, ((-2.26, 0, 0.18), (-1.76, 0.80, 0.39)), 0.0070, True, deep(0.034), 'silver', 3400)
    part('lower_grille', lower_grille, ((-2.24, 0, 0.35), (-1.90, 0.60, 0.53)), 0.0046, True, deep(0.050), 'plastic', 9000)
    part('upper_bar', upper_bar, ((-2.24, 0, 0.42), (-1.70, 0.90, 0.80)), 0.0044, True, deep(0.050), 'plastic', 14000)
    part('rear_frame', rear_frame, ((1.90, 0, 0.32), (2.24, 0.72, 0.54)), 0.0065, True, deep(0.012), 'silver', 3000)
    part('plate_front', plate_front, ((-2.24, -0.27, 0.41), (-2.17, 0.27, 0.56)), 0.0060, False, None, 'plate', 200)
    part('plate_rear', plate_rear, ((2.05, -0.27, 0.78), (2.15, 0.27, 0.94)), 0.0060, False, None, 'plate', 200)
    part('spoiler', spoiler, ((1.47, 0, 1.37), (1.80, 0.64, 1.56)), 0.0036, True, deep(0.010), 'gloss', 11000)
    part('mirror_lamp', mirror_lamp, ((-0.76, 0.86, 1.09), (-0.50, 1.02, 1.14)), 0.0020, False, None, 'silver', 900)
    part('stop_lamp', stop_lamp, ((1.73, -0.15, 1.45), (1.78, 0.15, 1.49)), 0.0025, False, None, 'red', 200)
    part('rails', rails, ((-0.46, 0.45, 1.41), (1.50, 0.62, 1.64)), 0.0070, True, lambda x, y, z: skin(x, y, z) > -0.012, 'rail', 2600)
    part('handles', handles, ((-0.08, 0.80, 0.93), (1.16, 0.96, 1.04)), 0.0055, True, None, 'paint', 2600)
    part('rear_wiper', rear_wiper, ((1.90, -0.36, 1.16), (2.06, 0.06, 1.26)), 0.0048, False, None, 'plastic', 700)
    part('fin', fin, ((1.05, -0.04, 1.50), (1.44, 0.04, 1.66)), 0.0060, False, None, 'gloss', 600)
    part('gas_tanks', gas_tanks, ((1.55, -0.50, 0.36), (2.09, 0.50, 0.64)), 0.0090, False, None, 'gas', 3600)
    part('drive_rear', drive_rear, ((-1.20, -0.70, 0.28), (1.46, 0.70, 0.50)), 0.0100, False, None, 'drive', 3600)
    R = ((-0.25, -0.11, -0.25), (0.25, 0.115, 0.25))
    part('wheel_alloy17', wheel_alloy17, R, 0.0046, False, None, 'steel_black', 10000)
    part('wheel_facets', wheel_facets, ((-0.25, 0.05, -0.25), (0.25, 0.115, 0.25)), 0.0034, False, None, 'alloy', 3600)
    part('wheel_cover17', wheel_cover17, R, 0.0052, False, None, 'alloy', 8000)

    sheet('drl', 0.001, drl_area, NOSE, 0.0052, 0.006, 'lamp', 2600)
    sheet('lamp_cells', -0.013, cells_area, NOSE, 0.0060, 0.008, 'cells', 900)
    sheet('lamp_cover', 0.0032, C.lamp_cover_area, NOSE, 0.0090, 0, 'lens', 1600)
    sheet('grille_bar', 0.002, grille_bar_area, ((-2.22, 0, 0.86), (-1.85, 0.48, 0.92)), 0.0055, 0.012, 'silver', 900)
    sheet('fog_lamps', -0.010, fog_ring, ((-2.22, 0.66, 0.62), (-1.80, 0.88, 0.74)), 0.0060, 0.010, 'fog', 500)
    sheet('gate_band', -0.002, gate_band_area, ((1.90, 0, 1.04), (2.18, 0.72, 1.20)), 0.009, 0.010, 'gloss', 1200)
    sheet('light_bar', 0.002, light_bar_area, ((1.90, 0, 1.07), (2.18, 0.70, 1.16)), 0.0050, 0.006, 'red', 2200)
    sheet('gate_rim', -0.003, C.gate_rim_area, ((1.50, 0, 1.12), (2.12, 0.74, 1.64)), 0.009, 0.008, 'gloss', 1600)
    sheet('gate_trim', 0.0025, gate_trim_area, ((1.52, 0.5, 1.13), (2.00, 0.72, 1.44)), 0.0036, 0.006, 'silver', 900)
    sheet('gate_glass', -0.006, C.rear_glass_area, ((1.56, 0, 1.16), (2.10, 0.68, 1.58)), 0.012, 0, 'glass', 700)
    sheet('tail_housing', -0.003, C.tail_housing_area, ((1.64, 0.60, 0.90), (2.18, 0.94, 1.19)), 0.0080, 0, 'gloss', 2600)
    sheet('tail_lamps', 0.003, tail_lamp_area, ((1.82, 0.62, 0.94), (2.18, 0.94, 1.17)), 0.0060, 0.007, 'red', 1500)
    sheet('reflectors', 0.010, reflector_area, ((1.85, 0.38, 0.54), (2.24, 0.62, 0.62)), 0.0070, 0.006, 'red', 300)
    sheet('handle_cups', 0.0012, cup_area, ((-0.02, 0.78, 0.90), (1.12, 0.94, 1.06)), 0.0070, 0, 'gloss', 500)
    sheet('glass_side', -0.008, C.side_glass_area, ((-0.72, 0.45, 1.06), (1.76, 0.92, 1.52)), 0.012, 0, 'glass', 2000)
    sheet('frame_black', -0.003, C.frame_area, ((-0.84, 0.45, 1.02), (1.82, 0.95, 1.56)), 0.009, 0.008, 'gloss', 5000)
    sheet('glass_front', -0.004, C.front_glass_area, ((-1.14, 0, 1.08), (0.10, 0.82, 1.62)), 0.012, 0, 'glass', 1400)
    sheet('cowl', -0.006, C.cowl_area, ((-1.10, 0, 1.04), (-0.62, 0.82, 1.24)), 0.0080, 0, 'plastic', 700)
    sheet('bonnet', 0, C.bonnet_area, ((-2.22, 0, 0.90), (-0.86, 0.86, 1.24)), 0.0060, 0.007, 'paint', 9000)
    sheet('roof_paint', 0, C.roof_area, ((-1.14, 0, 1.04), (2.14, 0.90, 1.70)), 0.0100, 0.007, 'roof', 9000)
    sheet('sunroof_front', -0.001, sunroof_a, ((-0.12, 0, 1.50), (0.50, 0.50, 1.68)), 0.012, 0.014, 'gloss', 1200)
    sheet('sunroof_rear', -0.001, sunroof_b, ((0.38, 0, 1.50), (0.98, 0.50, 1.68)), 0.012, 0.014, 'gloss', 1200)
    TAIL = ((1.50, 0, 0.62), (2.24, 0.92, 1.68))
    for n, step in (('gate_paint', 0.0085), ('gate_inner', 0.018)):
        up, area, _, _, m, e = panels[n]
        panels[n] = (up, area, TAIL, step, m, e)
    up, area, _, step, m, e = panels['body_paint']
    panels['body_paint'] = (up, area, ((-2.24, 0, 0.22), (2.22, 0.96, 1.72)), step, m, e)
    panels['name_rear'] = (0.004, name_rear_area, ((2.03, -0.26, 0.94), (2.18, 0.26, 1.01)), 0.0032, False, 0.006)
    look['name_rear'] = ('silver', 2200)


def sunroof_a(x, y, z):
    return sunroof(x, y, z, -0.06, 0.430) + 0.003


def sunroof_b(x, y, z):
    return sunroof(x, y, z, 0.440, 0.90) + 0.003


WHEELS = ('tyre17', 'wheel_alloy17', 'wheel_facets', 'wheel_cover17', 'brake', 'caliper')
SHOWN = ('tyre17', 'wheel_alloy17', 'wheel_facets')
HIDDEN = ('engine', 'motor', 'battery', 'cable', 'gas_tanks', 'drive_rear')
PIVOTS = {
    'tailgate': (1.600, 0.0, 1.505),
    'mirror_r': (-0.690, 0.790, 1.090), 'mirror_l': (-0.690, -0.790, 1.090),
    'wiper_a_pivot': (-1.013, -0.56, 1.174), 'wiper_b_pivot': (-1.013, 0.02, 1.174),
}
