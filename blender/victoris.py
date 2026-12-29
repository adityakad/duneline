"""The Maruti Victoris, as shapes: an unofficial likeness of the car sold in India.

Modelled from scratch. Proportions were measured from press photos and Maruti Suzuki's published
dimensions (4.36 m long, 1.795 m wide, 2.60 m wheelbase, 0.90 m front overhang). The maker's logo is left off on purpose.

Importing this file replaces the Duster's shapes in car.py with the ones below. What isn't replaced is shared: the
seats, dashboard, engine, tyres and brakes are simple stand-ins on both cars.
"""
import numpy as np

import car
from car import GAP, LINER_T, SKIN_T, _alloy, _barrel, _fold, _layer, _less, _ring2, sym, table
from sdf import (Curve, Table2D, box, box2, capsule, cut, fillet, polygon, rmax, rmin, rot, smoothstep)

AXLE_F, AXLE_R, WHEEL_Y, WHEEL_R = -1.300, 1.300, 0.780, 0.346

# ---------- the outer skin ----------

_line = [  # x, z, corner radius
    (-2.000, 0.255, .04), (-2.130, 0.285, .05), (-2.168, 0.350, .04), (-2.190, 0.430, .06), (-2.196, 0.580, .03),
    (-2.172, 0.625, .03), (-2.182, 0.800, .06), (-2.140, 0.866, .03), (-2.124, 0.945, .03), (-2.075, 0.992, .05),
    (-1.860, 1.062, .5), (-1.460, 1.112, .8), (-1.010, 1.142, .04), (-0.400, 1.512, .30), (-0.120, 1.590, .5),
    (0.280, 1.624, 1.0), (0.800, 1.626, 1.5), (1.300, 1.598, 1.0), (1.660, 1.545, .03), (2.050, 1.172, .03),
    (2.112, 1.160, .02), (2.138, 1.085, .04), (2.150, 0.960, .10), (2.128, 0.690, .02), (2.152, 0.672, .02),
    (2.160, 0.500, .06), (2.110, 0.360, .06), (1.800, 0.290, .05)]
SIDE = fillet([p[:2] for p in _line], [p[2] for p in _line])
_side = Table2D(lambda u, v: polygon(u, v, SIDE), -2.7, 2.7, -0.2, 2.1, 0.0025, key=SIDE)

_width = Curve([(0.0, 0.77), (0.28, 0.790), (0.40, 0.832), (0.58, 0.852), (0.80, 0.861), (0.96, 0.862),
                (1.04, 0.850), (1.09, 0.828), (1.14, 0.800), (1.50, 0.655), (1.62, 0.590), (1.80, 0.52)], blur=0.018)


def half_width(x, z):
    w = _width(z)
    rear = smoothstep(0.62, 0.92, x + 0.45 * (z - 0.80)) * smoothstep(2.06, 1.80, x)
    front = smoothstep(-0.72, -0.96, x - 0.25 * (z - 0.80))
    band = smoothstep(1.110, 1.020, z) * smoothstep(0.36, 0.60, z)
    w = w + (0.026 * rear + 0.020 * front) * band
    # the doors turn in along a crease, then out again above the sill
    door = smoothstep(-0.84, -0.66, x) * smoothstep(0.86, 0.62, x)
    w = w - door * 0.020 * smoothstep(0.76, 0.655, z) * smoothstep(0.40, 0.50, z)
    up = smoothstep(1.05, 1.25, z)
    return w - up * (0.030 * (np.abs(x - 0.10) / 1.1) ** 2.2 * (x < 0.10) + 0.055 * smoothstep(0.30, 1.90, x))


def flank(x, ay, z):
    side = (ay - half_width(x, z)) / np.sqrt(1 + _width.slope(z) ** 2)
    low = smoothstep(1.16, 1.02, z)
    nose = -(x + 1.895) * 0.660 + (ay - 0.862) * 0.751 - (1 - low) * 0.3
    tail = (x - 1.905) * 0.560 + (ay - 0.862) * 0.828 - smoothstep(1.17, 1.30, z) * 0.3
    return rmax(rmax(side, nose, 0.060), tail, 0.040)


def _bonnet_relief(x, ay):
    """A broad raised middle, with a soft step down to each wing."""
    edge = 0.395 + 0.24 * (x + 1.95)
    return 0.016 * smoothstep(edge + 0.050, edge - 0.035, ay) * smoothstep(-2.02, -1.72, x) * smoothstep(-0.98, -1.12, x)


def _plate_dish(x, ay, z):
    """The dished panel round the rear number plate."""
    side = smoothstep(0.012, -0.022, ay - (0.330 + 0.55 * (0.985 - z)))
    return 0.034 * side * smoothstep(0.992, 0.960, z) * smoothstep(0.745, 0.800, z) * (x > 1.8)


def _nose_step(x, ay, z):
    """The nose tucks in under its brow, and rolls out again below."""
    return 0.012 * smoothstep(0.62, 0.48, ay) * smoothstep(0.870, 0.840, z) * smoothstep(0.795, 0.830, z) * (x < -1.8)


def skin(x, y, z):
    ay = np.abs(y)
    t = ay / 0.9
    front, back = smoothstep(0.30, -0.45, x), smoothstep(0.95, 1.65, x)
    high = smoothstep(1.05, 1.22, z)
    xe = x - (0.055 + 0.065 * high) * t ** 2.4 * front + (0.045 + 0.050 * high) * t ** 2.4 * back
    xe = xe + _plate_dish(x, ay, z) - _nose_step(x, ay, z)
    ze = z + smoothstep(0.86, 1.0, z) * 0.036 * t ** 2.2
    ze = ze - _bonnet_relief(x, ay)
    r = 0.028 + 0.012 * high
    return rmax(_side(xe, ze), flank(x, ay, z), r)


# ---------- regions, seen straight on ----------

_dlo = table([(1.372, 1.478), (0.950, 1.500), (0.215, 1.503), (-0.050, 1.474), (-0.270, 1.394), (-0.480, 1.277), (-0.655, 1.160),
              (-0.785, 1.066), (0.200, 1.074), (1.200, 1.092), (1.772, 1.108), (1.590, 1.335)],
             [0.05, 0.6, 0.6, 0.4, 0.5, 0.6, 0.6, 0.012, 0.5, 0.5, 0.02, 0.2])
_win_f = table([(0.162, 1.472), (-0.040, 1.446), (-0.250, 1.366), (-0.455, 1.250), (-0.612, 1.100), (0.126, 1.102)],
               [0.02, 0.3, 0.5, 0.5, 0.02, 0.02])
_win_r = table([(0.322, 1.474), (0.930, 1.468), (1.002, 1.310), (0.994, 1.122), (0.300, 1.108)], [0.02, 0.05, 0.12, 0.05, 0.02])
_win_q = table([(1.040, 1.462), (1.345, 1.448), (1.540, 1.318), (1.702, 1.138), (1.172, 1.126), (1.096, 1.330)],
               [0.02, 0.06, 0.2, 0.015, 0.02, 0.4])
_screen = table(sym([(0.590, 1.532), (0.730, 1.166)]), 0.05)
_rear_glass = table(sym([(0.490, 1.500), (0.592, 1.205)]), 0.045)
_gate = table(sym([(0.545, 1.90), (0.545, 1.520), (0.640, 1.205), (0.655, 1.140), (0.648, 0.700)]),
              [0, 0.05, 0.04, 0.03, 0.03, 0.03, 0.03, 0.04, 0.05, 0])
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
_wing = table(sym([(0.400, 0.752), (0.500, 0.782), (0.745, 0.782), (0.782, 0.735), (0.808, 0.440), (0.768, 0.440),
                   (0.716, 0.620), (0.640, 0.668), (0.400, 0.664)]), 0.018)
_leg = table([(0.722, 0.672), (0.776, 0.690), (0.796, 0.455), (0.772, 0.455)], 0.006, 0.002)
_bumper_f = table([(-0.480, 0.592), (0.480, 0.592), (0.650, 0.446), (1.20, 0.424), (1.20, 0.0), (-1.20, 0.0), (-1.20, 0.424), (-0.650, 0.446)],
                  [0.05, 0.05, 0.05, 0, 0, 0, 0, 0.05])
_mesh = table(sym([(0.385, 0.505), (0.560, 0.372)]), 0.012)
_skid_f = table(sym([(0.545, 0.350), (0.735, 0.268), (0.700, 0.200)]), 0.015)
_skid_r = table(sym([(0.560, 0.520), (0.610, 0.510), (0.680, 0.392), (0.640, 0.340)]), 0.015)
_lamp_side = table([(1.900, 1.158), (2.35, 1.158), (2.35, 1.070), (2.078, 1.070), (1.965, 0.960), (1.715, 0.945)],
                   [0.02, 0, 0, 0.01, 0.02, 0.006])
_lamp_red = table([(1.985, 1.142), (2.35, 1.142), (2.35, 1.109), (2.022, 1.105), (1.955, 0.988), (1.905, 0.984)],
                  [0.05, 0, 0, 0.03, 0.006, 0.006])
_fin_line = fillet([(1.560, 1.575), (1.782, 1.530), (1.776, 1.498), (1.752, 1.462), (1.900, 1.325), (2.080, 1.168), (2.060, 1.150),
                    (1.985, 1.166), (1.790, 1.340), (1.640, 1.480)], [0.01, 0.01, 0.03, 0.04, 0.3, 0.01, 0.01, 0.02, 0.2, 0.06], 24)
_spoiler = table([(1.480, 1.606), (1.620, 1.584), (1.796, 1.534), (1.790, 1.508), (1.690, 1.498), (1.480, 1.540)],
                 [0.01, 0.05, 0.008, 0.008, 0.03, 0.01], 0.003)
_rail = table([(-0.385, 1.480), (-0.300, 1.562), (-0.080, 1.624), (0.350, 1.650), (0.850, 1.648), (1.200, 1.622), (1.430, 1.570), (1.470, 1.480)],
              [0, 0.10, 0.5, 1.0, 1.0, 0.5, 0.08, 0], 0.003)


def windscreen(x, y, z):
    return np.maximum(_screen(y, z), np.maximum(x - 0.02, -1.000 - x))


def gate(x, y, z):
    return np.maximum(_gate(y, z), 1.625 - x)


def rear_glass(x, y, z):
    return np.maximum(_rear_glass(y, z), 1.5 - x)


def sunroof(x, y, z, x0=-0.06, x1=0.90, hw=0.420):
    return np.maximum(box2(x, y, ((x0 + x1) / 2, 0), ((x1 - x0) / 2, hw), 0.05), 1.45 - z)


def lamp_band(x, y, z):
    """Headlamps joined by a slim grille. Each lamp is deepest near the corner, then sweeps up to a point."""
    ay = np.abs(y)
    top = 0.946 + 0.024 * smoothstep(-2.02, -1.66, x) - 0.012 * smoothstep(0.55, 0.85, ay)
    low = 0.808 + 0.060 * (1 - np.clip((ay - 0.430) / 0.170, 0, 1))
    low = np.maximum(low, 0.806 + np.maximum(0, x + 1.895) * 0.60)
    return np.maximum(np.maximum(z - top, (low - z) * 0.88), x + 1.55)


def bonnet(x, y, z):
    ay = np.abs(y)
    reach = np.interp(x, [-2.10, -1.98, -1.80, -1.40, -0.96], [0.640, 0.725, 0.790, 0.800, 0.792])
    return np.maximum(np.maximum(ay - reach, x + 0.80), 0.90 - z)


def cowl(x, y, z):
    ay = np.abs(y)
    at = x - 0.090 * (ay / 0.9) ** 2.4
    return np.maximum(np.maximum(-1.050 - at, at + 0.90), np.maximum(ay - 0.755, 1.05 - z))


def wing(x, y, z):
    return np.maximum(_wing(y, z), x + 1.70)


def nothing(x, y, z):
    return np.ones(np.broadcast(x, y, z).shape)


def tail_lamp_zone(x, y, z):
    return np.maximum(_lamp_side(x, z), 0.652 - np.abs(y))


def tail_panel(x, y, z):
    """The dark strip the light bar sits on."""
    return np.maximum(np.maximum(np.abs(z - 1.1240) - 0.0320, np.abs(y) - 0.656), 1.85 - x)


def clad_region(x, y, z):
    sill = np.maximum(z - 0.388, np.abs(x) - 1.35)
    nose = np.maximum(_bumper_f(y, z), x + 1.62)
    tail = np.maximum(z - (0.668 - 0.36 * np.maximum(0, 2.080 - x)), 1.62 - x)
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
    return box2(_along(x, ay), z, (0.690, 0.856), (0.030 + grow, 0.023 + grow), 0.012)


def lamp_panel(x, y, z):
    ay = np.abs(y)
    sink = 0.005 + 0.022 * smoothstep(0.446, 0.430, ay)
    sink = sink + 0.020 * smoothstep(0.004, -0.004, _cell(x, ay, z, 0.008)) * (ay > 0.5)
    return rmax(_layer(x, y, z, -sink, 0.062), lamp_band(x, y, z) - 0.008, 0.001)


def grille_teeth(x, y, z):
    """Small upright blocks under the bright bar."""
    ay = np.abs(y)
    u = np.abs(np.mod(y + 0.026, 0.052) - 0.026)
    d = np.maximum(np.maximum(u - 0.0215, np.abs(z - 0.882) - 0.0095), ay - 0.425)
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
    blades = np.minimum(np.abs(z - 0.415), np.abs(z - 0.458)) - 0.0055
    face = np.maximum(np.minimum(ribs, blades), np.maximum(_mesh(y, z) + 0.001, x + 1.80))
    return np.minimum(back, np.maximum(_layer(x, y, z, -0.008, 0.034), face))


def upper_bar(x, y, z):
    """The black bar across the nose: two slatted openings, and a slatted leg down each corner."""
    ay = np.abs(y)
    hole = box2(ay, z, (0.215, 0.708), (0.130, 0.030), 0.005)
    ribs = np.abs(np.mod(ay - 0.085, 0.0435) - 0.02175) - 0.0180
    slats = np.maximum(hole, ribs)
    leg = _leg(ay, z)
    steps = np.abs(np.mod(z - 0.455, 0.034) - 0.017) - 0.0125
    holes = np.minimum(slats, np.maximum(leg, steps))
    fog = np.hypot((ay - 0.742) * 1.0, z - 0.730) - 0.030
    s = np.maximum(_layer(x, y, z, -0.012, 0.055), wing(x, y, z) - 0.004)
    s = cut(s, np.maximum(holes, -(skin(x, y, z) + 0.042)))
    return cut(s, np.maximum(fog, -(skin(x, y, z) + 0.036)))


def fog_ring(x, y, z):
    return np.maximum(np.hypot(np.abs(y) - 0.742, z - 0.730) - 0.0235, x + 1.6)


def plate_front(x, y, z):
    return rmax(box(x, y, z, (-2.212, 0, 0.532), (0.004, 0.250, 0.056), 0.003), np.abs(y) - 0.25, 0.002)


def plate_rear(x, y, z):
    u, v = rot(x - 2.124, z - 0.880, -4)
    return box(u, y, v, (0, 0, 0), (0.004, 0.250, 0.056), 0.003)


# ---------- tail, sides and roof ----------

def spoiler(x, y, z):
    ay = np.abs(y)
    t = ay / 0.9
    out = flank(x, ay, z) - 0.005
    top = rmax(_spoiler(x + 0.080 * t ** 2.4, z + 0.036 * t ** 2.2), out, 0.010)
    ends = rmax(polygon(x + 0.040 * t ** 2.4, z, _fin_line), rmax(out, 0.612 - ay + 0.12 * (1.40 - z), 0.010), 0.010)
    return rmin(top, ends, 0.014)


def stop_lamp(x, y, z):
    t = np.abs(y) / 0.9
    return box(x + 0.080 * t ** 2.4, y, z + 0.036 * t ** 2.2, (1.794, 0, 1.521), (0.0035, 0.130, 0.0050), 0.002)


def rails(x, y, z):
    yc = 0.588 - 0.062 * smoothstep(-0.3, 1.45, x)
    return rmax(_rail(x, z), np.abs(np.abs(y) - yc) - 0.0155, 0.008)


_moved = {n: getattr(car, n) for n in ('mirror', 'mirror_lower', 'mirror_glass', 'fin', 'wiper', 'engine', 'motor', 'liner')}


def mirror(x, y, z):
    """A squarer pod than the Duster's, cut flat behind."""
    u, v = rot(x + 0.630, y - 0.950, -10)
    c = 0.074 - 0.012 * smoothstep(-0.02, 0.11, v)
    w = z - 1.164
    r = (np.abs((u - 0.010) / 0.074) ** 3.6 + np.abs(v / 0.112) ** 3.6 + np.abs(w / c) ** 3.6) ** (1 / 3.6)
    return rmax((r - 1) * 0.066, u - 0.050, 0.008)


def mirror_lower(x, y, z):
    return _moved['mirror_lower'](x + 0.030, y + 0.010, z + 0.022)


def mirror_glass(x, y, z):
    return _moved['mirror_glass'](x + 0.030, y + 0.010, z + 0.022)


def fin(x, y, z):
    return _moved['fin'](x + 0.190, y, z + 0.004)


def wiper(x, y, z, y0):
    return _moved['wiper'](x + 0.028, y, z - 0.004, y0)


def engine(x, y, z):
    return _moved['engine'](x - 0.02, y, z)


def motor(x, y, z):
    return _moved['motor'](x - 0.02, y, z)


HANDLES = ((0.064, 0.968), (1.012, 1.004))


def handles(x, y, z):
    ay, d = np.abs(y), 1e9
    for cx, cz in HANDLES:
        w = half_width(np.asarray(cx), np.asarray(cz))
        bar = box(x, ay, z, (cx, w + 0.020, cz), (0.106, 0.0085, 0.0125), 0.008)
        feet = np.minimum(box(x, ay, z, (cx - 0.092, w + 0.006, cz), (0.014, 0.018, 0.010), 0.006),
                          box(x, ay, z, (cx + 0.092, w + 0.006, cz), (0.014, 0.018, 0.010), 0.006))
        d = np.minimum(d, rmin(bar, feet, 0.006))
    return d


def liner(x, y, z):
    # keep the lining's edge out of sight behind the windscreen
    return cut(_moved['liner'](x, y, z), windscreen(x, y, z) - 0.030)


def rear_wiper(x, y, z):
    return np.minimum(capsule(x, y, z, (2.026, 0.0, 1.222), (1.985, 0.33, 1.246), 0.008),
                      box(x, y, z, (2.030, 0, 1.216), (0.018, 0.034, 0.016), 0.010))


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
    return np.maximum(np.maximum(np.abs(z - 1.1250) - 0.0135, gaps), np.maximum(ay - 0.645, 1.9 - x))


def tail_lamp_area(x, y, z):
    return np.maximum(_lamp_red(x, z), 0.662 - np.abs(y))


def drl_area(x, y, z):
    """Five slanted blocks along the top of each lamp."""
    ay = np.abs(y)
    s = _along(x, ay) - 0.95 * (z - 0.922)
    blocks = np.abs(np.mod(s - 0.375, 0.0880) - 0.0440) - 0.0375
    d = np.maximum(blocks, np.maximum(0.375 - s, s - 0.815))
    top = 0.936 + 0.010 * smoothstep(0.55, 0.85, _along(x, ay))
    return np.maximum(np.maximum(d, np.abs(z - top + 0.0135) - 0.0135), np.maximum(0.455 - ay, x + 1.55))


def cells_area(x, y, z):
    ay = np.abs(y)
    return np.maximum(_cell(x, ay, z), np.maximum(0.5 - ay, x + 1.6))


def grille_bar_area(x, y, z):
    return np.maximum(np.maximum(np.abs(z - 0.9100) - 0.0075, np.abs(y) - 0.440), x + 1.9)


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
    return np.maximum(_name(y, z, 1.030, 0.380, 0.026, 0.038, 0.0068), 1.9 - x)


def reflector_area(x, y, z):
    return np.maximum(box2(np.abs(y), z, (0.560, 0.588), (0.066, 0.016), 0.005), 1.9 - x)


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
    part('grille_teeth', grille_teeth, ((-2.20, 0, 0.86), (-1.85, 0.46, 0.90)), 0.0040, True, deep(0.030), 'gloss', 3500)
    part('bumper_frame', bumper_frame, ((-2.26, 0, 0.18), (-1.76, 0.80, 0.39)), 0.0070, True, deep(0.034), 'silver', 3400)
    part('lower_grille', lower_grille, ((-2.24, 0, 0.35), (-1.90, 0.60, 0.53)), 0.0046, True, deep(0.050), 'plastic', 9000)
    part('upper_bar', upper_bar, ((-2.24, 0, 0.42), (-1.70, 0.90, 0.80)), 0.0044, True, deep(0.050), 'plastic', 14000)
    part('rear_frame', rear_frame, ((1.90, 0, 0.32), (2.24, 0.72, 0.54)), 0.0065, True, deep(0.012), 'silver', 3000)
    part('plate_front', plate_front, ((-2.24, -0.27, 0.46), (-2.18, 0.27, 0.61)), 0.0060, False, None, 'plate', 200)
    part('plate_rear', plate_rear, ((2.09, -0.27, 0.80), (2.16, 0.27, 0.96)), 0.0060, False, None, 'plate', 200)
    part('spoiler', spoiler, ((1.44, 0, 1.13), (2.10, 0.82, 1.64)), 0.0054, True, deep(0.010), 'gloss', 11000)
    part('stop_lamp', stop_lamp, ((1.76, -0.15, 1.50), (1.81, 0.15, 1.54)), 0.0025, False, None, 'red', 200)
    part('rails', rails, ((-0.42, 0.48, 1.47), (1.50, 0.63, 1.68)), 0.0070, True, lambda x, y, z: skin(x, y, z) > -0.012, 'rail', 2600)
    part('handles', handles, ((-0.08, 0.80, 0.93), (1.16, 0.96, 1.04)), 0.0055, True, None, 'paint', 2600)
    part('rear_wiper', rear_wiper, ((1.94, -0.06, 1.17), (2.09, 0.36, 1.28)), 0.0048, False, None, 'plastic', 700)
    part('fin', fin, ((1.10, -0.04, 1.56), (1.44, 0.04, 1.69)), 0.0060, False, None, 'gloss', 600)
    part('gas_tanks', gas_tanks, ((1.55, -0.50, 0.36), (2.09, 0.50, 0.64)), 0.0090, False, None, 'gas', 3600)
    part('drive_rear', drive_rear, ((-1.20, -0.70, 0.28), (1.46, 0.70, 0.50)), 0.0100, False, None, 'drive', 3600)
    R = ((-0.25, -0.11, -0.25), (0.25, 0.115, 0.25))
    part('wheel_alloy17', wheel_alloy17, R, 0.0046, False, None, 'steel_black', 10000)
    part('wheel_facets', wheel_facets, ((-0.25, 0.05, -0.25), (0.25, 0.115, 0.25)), 0.0034, False, None, 'alloy', 3600)
    part('wheel_cover17', wheel_cover17, R, 0.0052, False, None, 'alloy', 8000)

    sheet('drl', 0.001, drl_area, NOSE, 0.0052, 0.006, 'lamp', 2600)
    sheet('lamp_cells', -0.013, cells_area, NOSE, 0.0060, 0.008, 'cells', 900)
    sheet('lamp_cover', 0.0032, C.lamp_cover_area, NOSE, 0.0090, 0, 'lens', 1600)
    sheet('grille_bar', 0.002, grille_bar_area, ((-2.22, 0, 0.88), (-1.85, 0.48, 0.94)), 0.0055, 0.012, 'silver', 900)
    sheet('fog_lamps', -0.010, fog_ring, ((-2.22, 0.66, 0.66), (-1.80, 0.88, 0.80)), 0.0060, 0.010, 'fog', 500)
    sheet('gate_band', -0.002, gate_band_area, ((1.95, 0, 1.06), (2.18, 0.72, 1.20)), 0.009, 0.010, 'gloss', 1200)
    sheet('light_bar', 0.002, light_bar_area, ((1.95, 0, 1.09), (2.18, 0.70, 1.16)), 0.0050, 0.006, 'red', 2200)
    sheet('gate_rim', -0.003, C.gate_rim_area, ((1.58, 0, 1.12), (2.12, 0.74, 1.64)), 0.009, 0.008, 'gloss', 1600)
    sheet('gate_glass', -0.006, C.rear_glass_area, ((1.56, 0, 1.16), (2.10, 0.68, 1.58)), 0.012, 0, 'glass', 700)
    sheet('tail_housing', -0.003, C.tail_housing_area, ((1.64, 0.60, 0.90), (2.18, 0.94, 1.19)), 0.0080, 0, 'gloss', 2600)
    sheet('tail_lamps', 0.003, tail_lamp_area, ((1.82, 0.62, 0.94), (2.18, 0.94, 1.17)), 0.0060, 0.007, 'red', 1500)
    sheet('reflectors', 0.010, reflector_area, ((1.85, 0.45, 0.55), (2.24, 0.66, 0.63)), 0.0070, 0.006, 'red', 300)
    sheet('handle_cups', 0.0012, cup_area, ((-0.02, 0.78, 0.90), (1.12, 0.94, 1.06)), 0.0070, 0, 'gloss', 500)
    sheet('glass_side', -0.008, C.side_glass_area, ((-0.72, 0.45, 1.06), (1.76, 0.92, 1.52)), 0.012, 0, 'glass', 2000)
    sheet('frame_black', -0.003, C.frame_area, ((-0.84, 0.45, 1.02), (1.82, 0.95, 1.56)), 0.009, 0.008, 'gloss', 5000)
    sheet('glass_front', -0.004, C.front_glass_area, ((-1.14, 0, 1.10), (0.06, 0.82, 1.62)), 0.012, 0, 'glass', 1400)
    sheet('cowl', -0.006, C.cowl_area, ((-1.10, 0, 1.06), (-0.70, 0.82, 1.24)), 0.0080, 0, 'plastic', 700)
    sheet('bonnet', 0, C.bonnet_area, ((-2.22, 0, 0.90), (-0.86, 0.86, 1.24)), 0.0060, 0.007, 'paint', 9000)
    sheet('roof_paint', 0, C.roof_area, ((-1.14, 0, 1.04), (2.14, 0.90, 1.70)), 0.0100, 0.007, 'roof', 9000)
    sheet('sunroof_front', -0.001, sunroof_a, ((-0.12, 0, 1.50), (0.50, 0.50, 1.68)), 0.012, 0.014, 'gloss', 1200)
    sheet('sunroof_rear', -0.001, sunroof_b, ((0.38, 0, 1.50), (0.98, 0.50, 1.68)), 0.012, 0.014, 'gloss', 1200)
    TAIL = ((1.56, 0, 0.62), (2.24, 0.92, 1.68))
    for n, step in (('gate_paint', 0.0085), ('gate_inner', 0.018)):
        up, area, _, _, m, e = panels[n]
        panels[n] = (up, area, TAIL, step, m, e)
    up, area, _, step, m, e = panels['body_paint']
    panels['body_paint'] = (up, area, ((-2.24, 0, 0.22), (2.22, 0.96, 1.72)), step, m, e)
    panels['name_rear'] = (0.004, name_rear_area, ((2.05, -0.22, 1.00), (2.18, 0.22, 1.06)), 0.0032, False, 0.006)
    look['name_rear'] = ('silver', 2200)


def sunroof_a(x, y, z):
    return sunroof(x, y, z, -0.06, 0.430) + 0.003


def sunroof_b(x, y, z):
    return sunroof(x, y, z, 0.440, 0.90) + 0.003


WHEELS = ('tyre17', 'wheel_alloy17', 'wheel_facets', 'wheel_cover17', 'brake', 'caliper')
SHOWN = ('tyre17', 'wheel_alloy17', 'wheel_facets')
HIDDEN = ('engine', 'motor', 'battery', 'cable', 'gas_tanks', 'drive_rear')
PIVOTS = {
    'tailgate': (1.630, 0.0, 1.552),
    'mirror_r': (-0.655, 0.852, 1.108), 'mirror_l': (-0.655, -0.852, 1.108),
    'wiper_a_pivot': (-1.013, -0.56, 1.174), 'wiper_b_pivot': (-1.013, 0.02, 1.174),
}
