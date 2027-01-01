"""The Hyundai Creta, as shapes: an unofficial likeness of the petrol and diesel car sold in India since 2024.

Modelled from scratch. Proportions were measured from press and review photos and the published dimensions
(4.33 m long, 1.79 m wide, 1.635 m high, 2.61 m wheelbase). The maker's logo is left off on purpose.

Importing this file replaces the Duster's shapes in car.py with the ones below. What isn't replaced is shared: the
seats, dashboard, engine and brakes are simple stand-ins on every car.
"""
import numpy as np

import car
from car import GAP, SKIN_T, _alloy, _fold, _barrel, _layer, _less, sym, table, _run, _soften
from sdf import (Curve, Table2D, box, box2, cut, fillet, polygon, rmax, rmin, rot, smoothstep)

AXLE_F, AXLE_R, WHEEL_Y, WHEEL_R = -1.305, 1.305, 0.776, 0.340

# ---------- the outer skin ----------
# Measured from about 50 points matched between nine photos, good to about a centimetre.

_BROW, _BASE, _END = (-2.050, 0.972), (-1.105, 1.140), (1.690, 1.515)
_line = [  # x, z, corner radius
    (-1.900, 0.245, .04), (-2.060, 0.255, .04), (-2.140, 0.290, .03), (-2.188, 0.330, .02), (-2.196, 0.450, .05), (-2.204, 0.545, .02), (-2.196, 0.566, .008),
    (-2.168, 0.600, .012), (-2.150, 0.640, .03), (-2.148, 0.800, .10), (-2.136, 0.890, .05), (-2.110, 0.948, .012), (-2.098, 0.956, .006),
    (-2.050, 0.972, 0), (-2.010, 0.996, 0), (-1.950, 1.024, 0), (-1.860, 1.053, 0), (-1.720, 1.085, 0), (-1.550, 1.112, 0), (-1.350, 1.130, 0),
    (-1.105, 1.140, 0), (-0.940, 1.243, 0), (-0.780, 1.341, 0), (-0.640, 1.421, 0), (-0.520, 1.482, 0), (-0.400, 1.534, 0), (-0.280, 1.567, 0), (-0.130, 1.586, 0),
    (0.050, 1.596, 0), (0.350, 1.602, 0), (0.800, 1.597, 0), (1.200, 1.577, 0), (1.480, 1.547, 0), (1.690, 1.515, .05),
    (1.796, 1.490, .008), (1.800, 1.466, .006), (1.756, 1.453, .010), (1.850, 1.325, .30), (1.938, 1.195, .06), (1.985, 1.140, .012), (1.992, 1.124, .010),
    (2.072, 1.106, .014), (2.100, 1.080, .02), (2.094, 0.980, .012), (2.084, 0.960, .012), (2.100, 0.792, .012), (2.122, 0.704, .010), (2.108, 0.690, .008),
    (2.112, 0.662, .008), (2.136, 0.640, .012), (2.138, 0.520, .03), (2.108, 0.425, .03), (2.030, 0.395, .03), (1.960, 0.340, .05), (1.760, 0.325, .05), (0.800, 0.310, .1), (-0.800, 0.285, .1)]
_a, _b = [next(i for i, p in enumerate(_line) if p[:2] == q) for q in (_BASE, _END)]
_c = next(i for i, p in enumerate(_line) if p[:2] == _BROW)
_top = [p[:2] for p in _line]
SIDE = np.concatenate([fillet([p[:2] for p in _line[_b:]] + [p[:2] for p in _line[:_c + 1]], [0] + [p[2] for p in _line[_b + 1:]] + [p[2] for p in _line[:_c]] + [0]),
                       _run(_top[_c:_a + 1])[1:], _run(_top[_a:_b + 1])[1:-1]])
_side = Table2D(lambda u, v: polygon(u, v, SIDE), -2.7, 2.7, -0.2, 2.1, 0.0025, key=SIDE)
# the same outline without the ledges over the bumper, the rear lamps and the glass, which stop short of the corners
_plain = [p for p in _line if p[:2] not in ((-2.196, 0.566), (-2.168, 0.600), (2.108, 0.690), (2.112, 0.662))]
_b2, _c2 = [next(i for i, p in enumerate(_plain) if p[:2] == q) for q in (_END, _BROW)]
_plain_line = np.concatenate([fillet([p[:2] for p in _plain[_b2:]] + [p[:2] for p in _plain[:_c2 + 1]], [0] + [p[2] for p in _plain[_b2 + 1:]] + [p[2] for p in _plain[:_c2]] + [0]),
                              _run(_top[_c:_a + 1])[1:], _run(_top[_a:_b + 1])[1:-1]])
_side_plain = Table2D(lambda u, v: polygon(u, v, _plain_line), -2.7, 2.7, -0.2, 2.1, 0.0025, key=_plain_line)



def _profile(x, z, ay):
    k = smoothstep(0.630, 0.710, ay)
    return _side(x, z) * (1 - k) + _side_plain(x, z) * k


# Right at the corners the ends are read as how far forward or back they reach at each height: smooth where the outline
# above would jump, and without the shelf over the rear lamps, which melts into the wing.
_ahead = Curve([(-0.2, -1.70), (0.245, -1.900), (0.290, -2.140), (0.330, -2.188), (0.450, -2.196), (0.545, -2.200), (0.640, -2.152), (0.800, -2.148), (0.890, -2.136), (0.948, -2.108), (0.972, -2.050),
                (0.996, -2.010), (1.024, -1.950), (1.053, -1.860), (1.085, -1.720), (1.112, -1.550), (1.130, -1.350), (1.140, -1.105), (1.341, -0.780), (1.482, -0.520), (1.586, -0.130), (1.9, 1.2)], blur=0.010)
_behind = Curve([(-0.2, 1.30), (0.300, 1.700), (0.340, 1.960), (0.425, 2.108), (0.520, 2.138), (0.640, 2.136), (0.704, 2.122), (0.792, 2.100), (1.070, 2.092), (1.106, 2.050), (1.195, 1.938), (1.325, 1.850), (1.453, 1.756),
                 (1.515, 1.690), (1.577, 1.200), (1.9, -0.4)], blur=0.022)


_width = Curve([(0.0, 0.70), (0.255, 0.780), (0.325, 0.815), (0.405, 0.850), (0.475, 0.866), (0.555, 0.871), *map(tuple, _run(
    [(0.800, 0.869), (0.935, 0.850), (1.025, 0.826), (1.075, 0.806), (1.155, 0.753), (1.251, 0.705), (1.375, 0.668), (1.495, 0.632), (1.550, 0.590), (1.600, 0.50), (1.80, 0.25)], 0.05))], blur=0.014)

# how far the nose and tail fall back towards the corners, seen from above
_nose_hi = Curve([(0, 0), (0.25, 0.010), (0.342, 0.022), (0.465, 0.042), (0.547, 0.080), (0.63, 0.135), (0.72, 0.212), (0.785, 0.285), (0.81, 0.340), (0.84, 0.47), (1.4, 3.6)], blur=0.025, smooth=True)
_nose_lo = Curve([(0, 0), (0.25, 0.005), (0.458, 0.024), (0.55, 0.058), (0.63, 0.105), (0.70, 0.172), (0.76, 0.240), (0.80, 0.300), (0.84, 0.400), (0.87, 0.55), (1.4, 3.4)], blur=0.025, smooth=True)
_tail = Curve([(0, 0), (0.25, 0.006), (0.42, 0.018), (0.58, 0.050), (0.66, 0.088), (0.723, 0.135), (0.77, 0.178), (0.80, 0.240), (0.83, 0.340), (0.86, 0.50), (1.4, 3.4)], blur=0.025, smooth=True)


def half_width(x, z):
    w = _width(z)
    band = smoothstep(1.120, 1.040, z) * smoothstep(0.48, 0.70, z)
    w = w + (0.010 * smoothstep(0.62, 1.00, x) + 0.006 * smoothstep(-0.74, -1.00, x)) * band
    door = smoothstep(-0.86, -0.68, x) * smoothstep(0.93, 0.72, x)
    # a crease under the handles, and below it a door that leans in, then flares out sharply over the sill
    line = 0.907 + 0.0445 * x
    w = w + 0.007 * door * smoothstep(line - 0.022, line + 0.006, z) * smoothstep(line + 0.13, line + 0.02, z)
    top = 0.560 + 0.018 * x
    w = w - 0.024 * door * smoothstep(0.84, 0.62, z) * smoothstep(top - 0.100, top + 0.014, z)
    # the wings swell towards the wheel arches
    w = w + 0.009 * smoothstep(0.085, 0.012, np.minimum(_arch['f'][0](x, z), _arch['r'][0](x, z))) * (z > 0.45)
    w = w - 0.040 * smoothstep(-0.50, -1.05, x) * smoothstep(0.95, 1.05, z)
    up = smoothstep(1.06, 1.22, z)
    return w - up * (0.030 * (np.maximum(0.20 - x, 0) / 1.1) ** 1.6 + 0.075 * (np.maximum(x - 0.9, 0) / 0.95) ** 1.5)


def _plan(x, ay, z):
    """That fall-back at a point, and how steeply it grows sideways."""
    n = smoothstep(-1.42, -1.72, x)
    hi = smoothstep(0.560, 0.800, z)
    t = smoothstep(1.25, 1.62, x)
    s = (0.050 + 0.200 * smoothstep(1.03, 1.12, z)) * smoothstep(0.30, -0.35, x) * (1 - n)
    back = -n * (hi * _nose_hi(ay) + (1 - hi) * _nose_lo(ay)) + t * _tail(ay) - s * (ay / 0.9) ** 2.4
    grow = n * (hi * _nose_hi.slope(ay) + (1 - hi) * _nose_lo.slope(ay)) + t * _tail.slope(ay) + s * 2.67 * (ay / 0.9) ** 1.4
    return back, grow


def flank(x, ay, z):
    """The sides alone."""
    return (ay - half_width(x, z)) / np.sqrt(1 + _width.slope(z) ** 2)


def _bonnet_relief(x, ay):
    """A broad raised middle, with a crisp shoulder that spreads towards the lamps."""
    edge = 0.345 + 0.19 * (-1.10 - x)
    return 0.014 * smoothstep(edge + 0.055, edge - 0.030, ay) * smoothstep(-2.03, -1.78, x) * smoothstep(-0.98, -1.12, x)


def skin(x, y, z):
    ay = np.abs(y)
    t = ay / 0.9
    high = smoothstep(1.05, 1.22, z)
    back, grow = _plan(x, ay, z)
    xe = x + back
    ze = z + smoothstep(0.94, 1.08, z) * 0.034 * t ** 2.2 + smoothstep(1.40, 1.50, z) * smoothstep(1.35, 1.75, x) * 0.050 * t ** 2.2
    # over the front wheels the bonnet rolls down into the wings
    ze = ze + 0.030 * smoothstep(-0.92, -1.50, x) * smoothstep(0.52, 0.80, ay) * smoothstep(0.975, 1.050, z)
    ze = ze - _bonnet_relief(x, ay)
    e = 0.004
    lean = grow * (_profile(xe + e, ze, ay) - _profile(xe - e, ze, ay)) / (2 * e)
    s = _profile(xe, ze, ay) / np.sqrt(1 + lean ** 2)
    m = smoothstep(0.735, 0.790, ay)
    if np.any(m > 0):
        nose = (_ahead(ze) - xe) / np.sqrt(1 + grow ** 2 + _ahead.slope(ze) ** 2)
        tail = (xe - _behind(ze)) / np.sqrt(1 + grow ** 2 + _behind.slope(ze) ** 2)
        s = s * (1 - m) + np.maximum(np.maximum(nose, tail), 0.25 - ze) * m
    return rmax(s, flank(x, ay, z), 0.024 + 0.012 * high)


# ---------- regions, seen straight on ----------

# black from the windscreen's pillars to the rear quarter, under the silver arc
_dlo = table([(-1.02, 1.103), (-0.569, 1.103), (-0.228, 1.118), (0.197, 1.143), (0.700, 1.183), (1.033, 1.229), (1.278, 1.266), (1.208, 1.331), (1.119, 1.423),
              (1.006, 1.495), (0.730, 1.523), (0.280, 1.541), (0.016, 1.541), (-0.190, 1.537), (-0.335, 1.508), (-0.480, 1.470), (-1.02, 1.140)],
             [0, 0.1, 0.5, 0.5, 0.5, 0.3, 0.012, 0.25, 0.15, 0.12, 0.4, 0.5, 0.4, 0.10, 0.02, 0.02, 0])
_arc = table([(-0.192, 1.5365), (0.016, 1.541), (0.280, 1.541), (0.730, 1.523), (1.006, 1.495), (1.119, 1.423), (1.208, 1.331), (1.276, 1.262), (1.680, 1.222),
              (1.512, 1.390), (1.440, 1.452), (1.345, 1.494), (1.200, 1.526), (1.023, 1.546), (0.608, 1.562), (0.155, 1.571), (-0.100, 1.556)],
             [0.002, 0.4, 0.5, 0.4, 0.12, 0.15, 0.25, 0.006, 0.006, 0.3, 0.12, 0.12, 0.3, 0.5, 0.5, 0.3, 0.05])
_dark = table([(1.440, 1.452), (1.512, 1.390), (1.680, 1.222), (1.740, 1.212), (2.10, 1.205), (2.10, 1.470), (1.760, 1.470), (1.600, 1.463)], [0.01, 0.3, 0.006, 0, 0, 0, 0, 0])
_win_f = table([(-0.548, 1.130), (0.160, 1.153), (0.232, 1.499), (-0.065, 1.505), (-0.239, 1.440), (-0.462, 1.272), (-0.570, 1.178)], [0.02, 0.012, 0.012, 0.20, 0.5, 0.5, 0.02])
_win_r = table([(0.337, 1.164), (0.945, 1.223), (0.962, 1.474), (0.366, 1.496)], [0.015, 0.012, 0.012, 0.012])
_win_d = table([(0.985, 1.230), (1.222, 1.262), (1.150, 1.376), (1.068, 1.452), (1.000, 1.472)], [0.012, 0.010, 0.25, 0.06, 0.012])
_screen = table(sym([(0.505, 1.514), (0.672, 1.145)]), 0.035)
_rear_glass = table(sym([(0.400, 1.444), (0.512, 1.428), (0.560, 1.350), (0.600, 1.212), (0.300, 1.192)]), [0.2, 0.05, 0.2, 0.03, 0.5, 0.5, 0.03, 0.2, 0.05, 0.2])
_gate = table(sym([(0.540, 1.90), (0.540, 1.475), (0.602, 1.365), (0.655, 1.205), (0.614, 1.120), (0.608, 0.700), (0.605, 0.655)]), 0.010)
_roof_zone = table([(-0.985, 1.118), (-0.569, 1.103), (-0.228, 1.118), (0.197, 1.143), (0.700, 1.183), (1.033, 1.229), (1.276, 1.264), (1.680, 1.222), (1.740, 1.212), (2.30, 1.205), (2.30, 1.95), (-0.985, 1.95)], 0)
_arch = {
    'f': (table([(-1.305 + a, b) for a, b in [(-0.475, 0.10), (-0.475, 0.480), (-0.455, 0.590), (-0.398, 0.723), (-0.284, 0.815), (-0.102, 0.853), (0.106, 0.846), (0.261, 0.775), (0.386, 0.645), (0.452, 0.480), (0.478, 0.297), (0.478, 0.10)]],
                [0, .2, .2, .2, .2, .2, .2, .2, .2, .2, .2, 0]),
          table([(-1.305 + a, b) for a, b in [(-0.372, 0.00), (-0.372, 0.400), (-0.330, 0.540), (-0.240, 0.655), (-0.115, 0.712), (0.040, 0.715), (0.208, 0.667), (0.315, 0.562), (0.374, 0.407), (0.385, 0.0)]],
                [0, .2, .2, .2, .2, .2, .2, .2, .2, 0])),
    'r': (table([(1.305 + a, b) for a, b in [(-0.482, 0.10), (-0.478, 0.400), (-0.455, 0.505), (-0.398, 0.660), (-0.281, 0.791), (-0.129, 0.858), (0.062, 0.873), (0.230, 0.849), (0.373, 0.753), (0.453, 0.595), (0.480, 0.480), (0.480, 0.10)]],
                [0, .2, .2, .2, .2, .2, .2, .2, .2, .2, .2, 0]),
          table([(1.305 + a, b) for a, b in [(-0.382, 0.0), (-0.374, 0.380), (-0.300, 0.578), (-0.196, 0.682), (-0.024, 0.741), (0.145, 0.722), (0.268, 0.635), (0.345, 0.466), (0.385, 0.355), (0.385, 0.0)]],
                [0, .2, .2, .2, .2, .2, .2, .2, .2, 0]))}
# the nose: lamps and grille are one black panel
_mask = table(sym([(0.460, 0.9530), (0.560, 0.9590), (0.800, 0.9870), (0.830, 0.935), (0.790, 0.891), (0.651, 0.872), (0.5565, 0.852), (0.5565, 0.632), (0.464, 0.621)]),
              [0.3, 0.3, 0.01, 0.01, 0.06, 0.3, 0.008, 0.03, 0.01, 0.01, 0.03, 0.008, 0.3, 0.06, 0.01, 0.01, 0.3, 0.3])
_hollow_f = table(sym([(0.452, 0.9120), (0.452, 0.632)]), 0.008)
_corner = [(0.637, 0.594), (0.632, 0.750), (0.648, 0.776), (0.782, 0.805), (0.797, 0.790), (0.822, 0.432), (1.20, 0.432), (1.20, 0.0)]
_bumper_f = table(sym(_corner), [0.02, 0.02, 0.02, 0.015, 0.015, 0.02, 0, 0, 0, 0, 0.02, 0.015, 0.015, 0.02, 0.02, 0.02])
_mesh = table(sym([(0.456, 0.492), (0.456, 0.360)]), 0.008)
_horn = [(0.632, 0.562), (0.657, 0.540), (0.712, 0.310), (0.640, 0.240)]
_skid_f = table(sym([*_horn, (0.460, 0.262), (0.440, 0.322)]), [0.01, 0.01, 0.02, 0.02, 0.01, 0.01, 0.01, 0.01, 0.02, 0.02, 0.01, 0.01])
_skid_r = table(sym([(0.627, 0.648), (0.648, 0.640), (0.692, 0.495), (0.680, 0.400), (0.470, 0.385)]), 0.010)
_slot_r = table(sym([(0.449, 0.627), (0.449, 0.550)]), 0.006)
_recess = table(sym([(0.432, 0.966), (0.322, 0.800)]), 0.010)
_lens = table([(0.655, 0.764), (0.772, 0.778), (0.790, 0.612), (0.655, 0.604)], 0.010, 0.002)
_vent = table([(0.660, 0.552), (0.800, 0.552), (0.812, 0.440), (0.690, 0.440)], 0.012, 0.002)
_silver_sill = table([(-0.805, 0.255), (-0.800, 0.296), (-0.646, 0.355), (0.060, 0.377), (0.660, 0.391), (0.730, 0.370), (0.812, 0.326), (0.800, 0.255)], [0, 0.02, 0.06, 0.5, 0.05, 0.05, 0.02, 0], 0.002)
_rail = table([(-0.135, 1.545), (-0.100, 1.588), (0.008, 1.619), (0.251, 1.635), (0.723, 1.624), (1.179, 1.594), (1.400, 1.558), (1.510, 1.520), (1.440, 1.515), (1.370, 1.541), (1.170, 1.571), (0.723, 1.601), (0.251, 1.612), (0.040, 1.597), (-0.030, 1.560)],
              [0, 0.02, 0.15, 0.6, 1.0, 0.8, 0.2, 0.01, 0.02, 0.2, 0.8, 1.0, 0.6, 0.10, 0.02], 0.003)


def glasshouse(x, y, z):
    return np.maximum(_dlo(x, z), 0.30 - np.abs(y))


def roof_arc(x, y, z):
    """The silver arc over the doors and down the rear pillar."""
    return np.maximum(_arc(x, z), 0.30 - np.abs(y))


def _glass_foot(ay):
    return 1.180 + 0.026 * (ay / 0.62) ** 2


def _lip(ay):
    return 1.4620 - 0.084 * (ay / 0.9) ** 2.2


def dark_pillar(x, y, z):
    """Black between that arc and the rear glass, outside the tailgate."""
    return np.maximum(np.maximum(_dark(x, z), 0.30 - np.abs(y)), z - _lip(np.abs(y)) - 0.02 * smoothstep(1.70, 1.50, x))


def side_windows(x, y, z):
    return np.minimum(np.minimum(_win_f(x, z), _win_r(x, z)), _win_d(x, z))


def windscreen(x, y, z):
    ay = np.abs(y)
    # the glass starts behind the wiper panel, whatever the height of the bonnet in front
    return np.maximum(_screen(y, z + 0.034 * (ay / 0.9) ** 2.2), np.maximum(x - 0.02, -1.096 - x + 0.245 * (ay / 0.9) ** 2.4))


def gate(x, y, z):
    return np.maximum(_gate(y, z), 1.660 - x)


def rear_glass(x, y, z):
    return np.maximum(_rear_glass(y, z), 1.6 - x)


def sunroof(x, y, z, x0=-0.17, x1=0.98, hw=0.410):
    return np.maximum(box2(x, y, ((x0 + x1) / 2, 0), ((x1 - x0) / 2, hw), 0.05), 1.50 - z)


def lamp_band(x, y, z):
    return np.maximum(_mask(y, z), x + 1.66)


def bonnet(x, y, z):
    """The lid folds over the wings, so its shut line runs along the car's sides."""
    line = np.interp(x, [-2.10, -2.00, -1.870, -1.681, -1.423, -1.172, -0.90], [0.952, 0.956, 0.980, 1.012, 1.063, 1.098, 1.114])
    ay = np.abs(y)
    line = np.minimum(line, 0.954 + 0.033 * smoothstep(0.50, 0.80, ay) + 9 * (x > -1.80))
    steep = 1 + 0.9 * smoothstep(-1.50, -1.15, x)  # the wing flattens out towards the screen: keep the gap even
    return np.maximum((line - z) * steep, (x + 0.900 - 0.50 * (z - 1.10)) * 0.894)


def cowl(x, y, z):
    ay = np.abs(y)
    at = x - 0.245 * (ay / 0.9) ** 2.4
    return np.maximum(np.maximum(-1.145 - at, at + 1.020), np.maximum(ay - 0.720, 1.05 - z))


def nothing(x, y, z):
    return np.ones(np.broadcast(x, y, z).shape)


def tail_panel(x, y, z):
    """The dark strip across the tailgate that holds the light."""
    ay = np.abs(y)
    return np.maximum(np.maximum(0.974 - z, z - 1.1060), np.maximum(ay - 0.6070, 1.85 - x))


_wrap = table([(1.752, 1.086), (1.800, 1.098), (1.930, 1.106), (2.30, 1.106), (2.30, 0.974), (1.935, 0.980), (1.884, 0.992), (1.795, 1.054)], [0.006, 0.1, 0.3, 0, 0, 0.3, 0.05, 0.05], 0.002)


def tail_lamp_zone(x, y, z):
    """The same strip carried round each corner, to a point on the wing."""
    return np.maximum(_wrap(x, z), 0.6145 - np.abs(y))


def clad_region(x, y, z):
    top = np.interp(x, [-0.85, -0.797, -0.408, 0.233, 0.711, 0.833, 0.90], [0.437, 0.439, 0.446, 0.460, 0.480, 0.489, 0.493])
    sill = np.maximum((z - top) * 0.97, np.abs(x) - 1.35)
    nose = np.maximum(_bumper_f(y, z), x + 1.62)
    side = np.interp(x, [1.60, 1.690, 1.740, 1.825, 1.885, 1.950], [0.535, 0.552, 0.580, 0.662, 0.692, 0.706])
    tail = np.maximum((z - np.minimum(side, 0.706)) * 0.75, 1.62 - x)
    return np.minimum(np.minimum(sill, car.arch_out(x, z)), np.minimum(nose, tail))


def cladding(x, y, z):
    ay = np.abs(y)
    arch = smoothstep(0.012, -0.030, car.arch_out(x, z))
    grow = 0.003 + 0.011 * arch * smoothstep(1.94, 1.80, np.abs(x))
    # the fog lamp's frame stands proud of its lens, and the vent under it is hollow
    front = smoothstep(-1.68, -1.74, x)
    grow = grow - 0.016 * smoothstep(0.004, -0.008, _lens(ay, z)) * front - 0.026 * smoothstep(0.003, -0.011, _vent(ay, z)) * front
    grow = grow - 0.022 * smoothstep(0.004, -0.004, _slot_r(y, z)) * (x > 1.9) + 0.003 * smoothstep(0.024, 0.012, car.arch_in(x, z))
    s = np.maximum(skin(x, y, z) - grow, -car._hollow(x, y, z, SKIN_T))
    s = rmax(s, -car.wells(x, y, z), 0.006)
    s = rmax(s, clad_region(x, y, z) + GAP, 0.006)
    return cut(s, np.maximum(_mesh(y, z), x + 1.80) - 0.002)


# ---------- nose ----------

def lamp_panel(x, y, z):
    ay = np.abs(y)
    sink = 0.002 + 0.040 * smoothstep(0.003, -0.003, _hollow_f(y, z)) + 0.006 * smoothstep(0.003, -0.002, _projector(ay, z) - 0.004)
    return rmax(_layer(x, y, z, -sink, 0.066), lamp_band(x, y, z) + 0.002, 0.001)


_ROWS = ((0.8985, 0.445), (0.8035, 0.533), (0.7060, 0.533))  # height and reach of each bar
_POSTS = (0.131, 0.345)


def grille_teeth(x, y, z):
    """Three bars, each a wedge that stands forward of four upright posts."""
    ay = np.abs(y)
    d = 1e9
    for zc, reach in _ROWS:
        tip = smoothstep(reach - 0.085, reach, ay)
        d = np.minimum(d, np.maximum(np.abs(z - zc + 0.004 * tip) - (0.0185 - 0.005 * tip), ay - reach))
    near = np.min([np.abs(z - zc) for zc, _ in _ROWS], 0)
    proud = 0.012 - 0.45 * np.maximum(near - 0.006, 0)
    bars = np.maximum(_layer(x, y, z, proud, 0.040), d)
    posts = np.maximum(_layer(x, y, z, -0.006, 0.042), np.maximum(np.minimum(np.abs(ay - _POSTS[0]), np.abs(ay - _POSTS[1])) - 0.0085, _hollow_f(y, z)))
    return np.maximum(rmin(bars, posts, 0.003), x + 1.78)


def grille_bright(x, y, z):
    """The bright fronts of those bars, between the posts."""
    ay = np.abs(y)
    d = 1e9
    for zc, reach in _ROWS:
        d = np.minimum(d, np.maximum(np.abs(z - zc) - 0.0110, ay - reach + 0.008))
    gaps = 0.0125 - np.minimum(np.abs(ay - _POSTS[0]), np.abs(ay - _POSTS[1]))
    return rmax(_layer(x, y, z, 0.0155, 0.010), np.maximum(np.maximum(d, gaps), x + 1.78), 0.0020)


def slats(x, y, z):
    """Fine ribs at the back of the grille."""
    ribs = np.abs(np.mod(z, 0.0150) - 0.0075) - 0.0035
    return np.maximum(_layer(x, y, z, -0.030, 0.046), np.maximum(np.maximum(ribs, _hollow_f(y, z)), x + 1.80))


def lower_grille(x, y, z):
    """Two rows of blades with a flat radar cover in the middle."""
    ay = np.abs(y)
    back = np.maximum(_layer(x, y, z, -0.040, 0.060), np.maximum(_mesh(y, z) - 0.006, x + 1.80))
    rows = np.minimum(np.abs(z - 0.402), np.abs(z - 0.452)) - 0.0085
    blades = np.maximum(_layer(x, y, z, -0.010 - 0.35 * np.minimum(np.abs(z - 0.402), np.abs(z - 0.452)), 0.040), np.maximum(rows, _mesh(y, z) + 0.002))
    posts = np.maximum(_layer(x, y, z, -0.020, 0.036), np.maximum(np.abs(ay - np.where(ay < 0.24, 0.135, 0.325)) - 0.006, _mesh(y, z)))
    radar = np.maximum(_layer(x, y, z, -0.006, 0.036), box2(y, z, (0, 0.420), (0.072, 0.060), 0.006))
    return np.maximum(np.minimum(np.minimum(back, radar), np.minimum(blades, posts)), x + 1.80)


def bumper_frame(x, y, z):
    """The silver plate under the nose: a bar across, a broad horn at each end and a lip below."""
    ay = np.abs(y)
    proud = 0.007 + 0.006 * smoothstep(0.40, 0.34, z)
    dent = np.maximum(np.maximum(0.515 - 0.16 * (0.455 - z) - ay, ay - 0.600 - 0.10 * (0.455 - z)), z - 0.455)
    proud = proud - 0.012 * smoothstep(0.004, -0.006, dent)
    return rmax(_layer(x, y, z, proud, 0.034), np.maximum(np.maximum(_skid_f(y, z), -_mesh(y, z)), x + 1.80), 0.004)


def rear_frame(x, y, z):
    ay = np.abs(y)
    proud = 0.006 - 0.5 * np.clip(0.500 - z, 0, 0.02) * (ay < 0.47)
    dent = np.maximum(np.maximum(0.522 - ay, ay - 0.598), z - 0.602)
    proud = proud - 0.014 * smoothstep(0.004, -0.006, dent)
    return rmax(_layer(x, y, z, proud, 0.024), np.maximum(np.maximum(_skid_r(y, z), -_slot_r(y, z)), 1.90 - x), 0.004)


def rear_slot(x, y, z):
    """Two rows of short ribs in the slot between the horns."""
    ay = np.abs(y)
    v = np.minimum(np.abs(z - 0.606), np.abs(z - 0.571)) - 0.0065
    u = np.abs(np.mod(y + 0.058, 0.116) - 0.058) - 0.0500
    return np.maximum(_layer(x, y, z, -0.006 - 0.5 * np.maximum(u + 0.01, 0), 0.030), np.maximum(np.maximum(np.maximum(u, v), _slot_r(y, z) + 0.003), np.maximum(0.090 - ay, 1.90 - x)))


def vents(x, y, z):
    """Three blades in the hollow under each fog lamp."""
    ay = np.abs(y)
    d = np.abs(np.mod(z - 0.4560, 0.0350) - 0.0175) - 0.0070
    return np.maximum(_layer(x, y, z, -0.006 - 0.6 * np.abs(np.mod(z - 0.4560, 0.0350) - 0.0175), 0.034), np.maximum(np.maximum(d, _vent(ay, z) + 0.002), x + 1.68))


def plate_front(x, y, z):
    return box(x, y, z, (-2.214, 0, 0.560), (0.004, 0.250, 0.060), 0.003)


_PLATE_R = (2.068, 0.897, 11.5)


def plate_rear(x, y, z):
    a, b = rot(x - _PLATE_R[0], z - _PLATE_R[1], _PLATE_R[2])
    return box(a, y, b, (0, 0, 0), (0.004, 0.250, 0.060), 0.003)


# ---------- tail, sides and roof ----------

def stop_lamp(x, y, z):
    t = np.abs(y) / 0.9
    return box(x + 0.07 * t ** 2.4, y, z + 0.084 * t ** 2.2, (1.7975, 0, 1.4735), (0.0055, 0.212, 0.0055), 0.002)


def sill_trim(x, y, z):
    """The silver strip along the foot of the doors."""
    return rmax(_layer(x, y, z, 0.016, 0.020), np.maximum(_silver_sill(x, z), 0.5 - np.abs(y)), 0.006)


def rails(x, y, z):
    yc = 0.556 - 0.020 * ((x - 0.7) / 0.8) ** 2
    return rmax(_rail(x, z), np.abs(np.abs(y) - yc) - 0.0140, 0.006)


HANDLES = ((0.055, 0.993), (1.082, 1.036))


def handles(x, y, z):
    """Straps that bow out over a hollow in the door."""
    d = 1e9
    for cx, cz in HANDLES:
        u = (x - cx) / 0.108
        s = skin(x, y, z) - 0.020 * np.clip(1 - np.abs(u) ** 3.0, 0, 1)
        d = np.minimum(d, rmax(np.abs(s - 0.001) - 0.0065, box2(x, z, (cx, cz), (0.108, 0.0135), 0.012), 0.004))
    return np.maximum(d, 0.5 - np.abs(y))


_moved = {n: getattr(car, n) for n in ('fin', 'wiper', 'engine')}


# The mirror, triangulated from three photos: a painted cap over a black foot. v runs outwards, u backwards.
_pod = table([(-0.118, 1.180), (-0.104, 1.222), (-0.062, 1.244), (0.040, 1.243), (0.092, 1.220), (0.118, 1.172), (0.112, 1.130), (0.084, 1.112), (-0.070, 1.114), (-0.104, 1.134)],
             [0.05, 0.06, 0.10, 0.20, 0.08, 0.05, 0.03, 0.03, 0.03, 0.03], 0.0015)
_pod_deep = Curve([(-0.20, 0.215), (-0.10, 0.232), (-0.02, 0.255), (0.03, 0.246), (0.07, 0.210), (0.11, 0.150), (0.20, 0.120)], blur=0.02)
_WAIST = 1.1720


def _pod_axes(x, y):
    return rot(x + 0.532, y - 0.915, -8)


def _mirror_pod(u, v, z):
    e = np.minimum(-_pod(v, z), 0.052)
    return rmax((np.hypot(np.maximum(-u, 0) / (0.66 * _pod_deep(v)), 1 - e / 0.052) - 1) * 0.050, u, 0.004)


def _mirror_slot(u, v, z):
    return np.maximum(np.maximum(np.abs(z - _WAIST + 0.0085) - 0.0055, 0.022 - v), u + 0.018)


def mirror(x, y, z):
    """The cap, down to the crease round its waist."""
    u, v = _pod_axes(x, y)
    return rmax(rmax(_mirror_pod(u, v, z), _WAIST - z, 0.0030), u + 0.0115, 0.002)


def mirror_lower(x, y, z):
    u, v = _pod_axes(x, y)
    pod = _mirror_pod(u, v, z)
    s = pod + 0.0010 + 0.0040 * smoothstep(_WAIST - 0.001, _WAIST + 0.004, z)
    s = cut(s, np.maximum(_pod(v, z) + 0.0100, -0.0115 - u))
    a, b = rot(x + 0.628, y - 0.838, -8)
    return rmin(s, box(a, b, z + 0.10 * (b - 0.05), (0, 0, 1.1200), (0.046, 0.098, 0.0150), 0.014), 0.012)


def mirror_lamp(x, y, z):
    """The indicator, just under the crease."""
    u, v = _pod_axes(x, y)
    pod = _mirror_pod(u, v, z)
    return rmax(np.maximum(pod - 0.0006, -(pod + 0.0060)), _mirror_slot(u, v, z), 0.0015)


def mirror_glass(x, y, z):
    u, v = _pod_axes(x, y)
    return rmax(_pod(v, z) + 0.0092, np.abs(u + 0.0105) - 0.0030, 0.001)


def fin(x, y, z):
    return _moved['fin'](x + 0.085, y, z + 0.068)


def wiper(x, y, z, y0):
    return _moved['wiper'](x + 0.110, y, z - 0.001, y0)


def engine(x, y, z):
    return _moved['engine'](x - 0.024, y, z + 0.006)


# ---------- wheels ----------
# Traced from straightened photos. u runs out along a spoke, v across it, both seen from outside.

_long = table([(0.004, 0.058), (0.159, 0.066), (0.206, 0.077), (0.2225, 0.020), (0.196, 0.022), (0.159, 0.042), (0.007, 0.042)], [0.002, 0.03, 0.003, 0.003, 0.006, 0.02, 0.002], 0.001)
_split = table([(0.2225, -0.025), (0.217, -0.055), (0.169, -0.019), (0.078, -0.002), (0.078, 0.008), (0.152, 0.007), (0.123, 0.035), (0.141, 0.035), (0.170, 0.0035)],
               [0.002, 0.003, 0.01, 0.001, 0.001, 0.002, 0.002, 0.002, 0.006], 0.001)
_blade16 = table([(0.030, 0.074), (0.159, 0.101), (0.194, 0.074), (0.2065, 0.000), (0.125, 0.040), (0.048, 0.040)], [0.004, 0.02, 0.006, 0.004, 0.02, 0.004], 0.001)
_arm18 = table([(0.030, -0.007), (0.160, -0.004), (0.196, 0.102), (0.226, 0.086), (0.2085, -0.012), (0.2345, -0.020), (0.216, -0.060), (0.030, -0.056)], [0.002, 0.008, 0.003, 0.003, 0.004, 0.003, 0.004, 0.002], 0.001)


def _pairs(x, z):
    u, v = _fold(-x, z, 5, -np.pi / 2)
    # the long spoke leans far enough to belong to the next fold, so look there too
    c, s = np.cos(2 * np.pi / 5), np.sin(2 * np.pi / 5)
    d = np.minimum(_long(u, v), _split(u, v))
    for k in (1, -1):
        a, b = u * c + k * v * s, v * c - k * u * s
        d = np.minimum(d, np.minimum(_long(a, b), _split(a, b)))
    return d


def _turned(t, x, z, n):
    """One outline repeated n times, wide enough to overlap its neighbours."""
    u, v = _fold(-x, z, n, -np.pi / 2)
    c, s = np.cos(2 * np.pi / n), np.sin(2 * np.pi / n)
    return np.minimum(t(u, v), np.minimum(t(u * c + v * s, v * c - u * s), t(u * c - v * s, v * c + u * s)))


def _facets(x, y, z, flat, rim, dish=0.018):
    """Machined faces that follow the dish of the spokes."""
    rho = np.hypot(x, z)
    face = 0.0905 - dish * np.exp(-((rho - 0.03) / 0.10) ** 2)
    return np.maximum(np.maximum(flat, np.maximum(rho - rim + 0.003, 0.050 - rho)), np.maximum(y - face - 0.0040, face - 0.006 - y))


def _dish_up(x, y, z, dish=0.018):
    rho = np.hypot(x, z)
    return y + dish * np.exp(-((rho - 0.03) / 0.10) ** 2)


FLAT = {'wheel_facets17': _dish_up, 'wheel_facets18': _dish_up}


def wheel_alloy17(x, y, z):
    """Five long leaning spokes, a forked one beside each, and a plain dark one behind."""
    a, b = _fold(-x, z, 5, -np.radians(55))
    plain = np.maximum(np.abs(b) - 0.0085 - 0.035 * np.maximum(a - 0.09, 0), 0.05 - a)
    d = _alloy(x, y, z, 0.222, _pairs(x, z) - 0.006, dish=0.018, hub_r=0.046, bevel=0.005)
    return rmin(d, np.maximum(np.maximum(np.abs(y - 0.058) - 0.018, plain), np.hypot(x, z) - 0.221), 0.004)


def wheel_facets17(x, y, z):
    return _facets(x, y, z, _pairs(x, z), 0.222)


def wheel_alloy18(x, y, z):
    """Five spokes, each ending in a bracket along the rim."""
    return _alloy(x, y, z, 0.235, _turned(_arm18, x, z, 5) - 0.005, dish=0.020, hub_r=0.046, bevel=0.005)


def wheel_facets18(x, y, z):
    """Only the outer ends are cut bright."""
    return _facets(x, y, z, np.maximum(_turned(_arm18, x, z, 5), 0.158 - np.hypot(x, z)), 0.235)


def wheel_cover16(x, y, z):
    """A silver cover with six swept blades, over a steel wheel."""
    rho = np.hypot(x, z)
    face = 0.088 - 0.020 * smoothstep(0.17, 0.05, rho)
    u, v = _fold(-x, z, 6, -np.pi / 2)
    d = _turned(_blade16, x, z, 6)
    fold = 0.006 * smoothstep(0.004, -0.004, (v - 0.060) * 0.97 - (u - 0.05) * 0.14)
    disc = rmax(np.abs(y - face + fold) - 0.0060, np.maximum(d, rho - 0.2065), 0.003)
    hub = rmax(np.abs(y - 0.064) - 0.014, rho - 0.052, 0.006)
    a, b = _fold(x, z, 5, np.pi / 2 + np.pi)
    hub = np.maximum(hub, -np.maximum(np.hypot(a - 0.056, b) - 0.0115, 0.060 - y))
    ring = car._ring2(rho, y, 0.2035, 0.0055, 0.088, 0.008, 0.003)
    steel = np.maximum(np.abs(y - 0.034) - 0.005, np.maximum(rho - 0.205, -np.hypot(*(p - q for p, q in zip(_fold(x, z, 10), (0.160, 0)))) + 0.018))
    return np.minimum(rmin(_barrel(rho, y, 0.209), np.minimum(rmin(disc, hub, 0.006), ring), 0.004), steel)


def tyre16(x, y, z):
    return car.tyre(x, y, z, 0.209)


def tyre18(x, y, z):
    return car.tyre(x, y, z, 0.235)


# ---------- panels cut out of the skin ----------

def frame_area(x, y, z):
    return _less(glasshouse(x, y, z) - 0.002, side_windows(x, y, z) - 0.001, windscreen(x, y, z) - GAP)


def _rear_surround(x, y, z):
    """Everything round the rear glass is black, up to the roof's lip."""
    ay = np.abs(y)
    return np.maximum(np.maximum(_glass_foot(ay) - z, z - _lip(ay)), 1.5 - x)


def _recess_area(x, y, z):
    return np.maximum(_recess(y, z), 1.85 - x)


def gate_area(x, y, z):
    return _less(gate(x, y, z) + GAP, _rear_surround(x, y, z) - 0.001, tail_panel(x, y, z) - 0.001, _recess_area(x, y, z) - 0.001)


def gate_recess_area(x, y, z):
    return _recess_area(x, y, z) - 0.006


def gate_dip(x, y, z):
    """The number plate's hollow: deep at the top, nothing at the foot."""
    return -(0.012 + 0.030 * smoothstep(0.800, 0.960, z)) * smoothstep(0.004, -0.036, _recess(y, z)) - 0.002


def gate_band_area(x, y, z):
    return tail_panel(x, y, z) + 0.0005


def light_bar_area(x, y, z):
    """A thin red line across the car that drops into two blocks at each corner."""
    ay = np.abs(y)
    d = np.maximum(np.abs(z - 1.0675) - 0.0055, ay - 0.598)
    return np.maximum(np.minimum(d, box2(ay, z, (0.5650, 1.0365), (0.0330, 0.0365), 0.002)), 1.85 - x)


def tail_lamp_area(x, y, z):
    ay = np.abs(y)
    d = np.minimum(box2(ay, z, (0.7145, 1.0330), (0.0330, 0.0365), 0.002), np.maximum(np.abs(z - 1.0665) - 0.0055, np.abs(ay - 0.670) - 0.048))
    return np.maximum(d, 1.84 - x)


def tail_white_area(x, y, z):
    """Clear strips under the red blocks, and the indicator at the lamp's point."""
    ay = np.abs(y)
    d = np.minimum(box2(ay, z, (0.7145, 0.9895), (0.0330, 0.0042), 0.001), box2(ay, z, (0.6480, 0.9895), (0.0270, 0.0042), 0.001))
    side = np.maximum(np.maximum(np.abs(x - 1.865 + 0.5 * (z - 1.045)) - 0.0075, np.abs(z - 1.045) - 0.036), 0.7 - ay)
    return np.minimum(np.maximum(d, 1.84 - x), side)


def tail_housing_area(x, y, z):
    return tail_lamp_zone(x, y, z) + 0.002


_projector = table([(0.560, 0.936), (0.672, 0.944), (0.680, 0.897), (0.564, 0.888)], 0.005, 0.001)
_block_in = table([(0.350, 0.9435), (0.460, 0.9450), (0.546, 0.9500), (0.5475, 0.8750), (0.4640, 0.8720), (0.4560, 0.9245), (0.350, 0.9245)], [0.002, 0.1, 0.004, 0.004, 0.004, 0.004, 0.002], 0.001)
_block_out = table([(0.5620, 0.9530), (0.6800, 0.9640), (0.7900, 0.9740), (0.7800, 0.9060), (0.6920, 0.8970), (0.6820, 0.9490), (0.5620, 0.9430)], [0.002, 0.3, 0.004, 0.02, 0.004, 0.004, 0.002], 0.001)


def drl_area(x, y, z):
    """The line of light under the bonnet, ending in two blocks at each side."""
    ay = np.abs(y)
    d = np.maximum(np.abs(z - 0.9345) - 0.0095, ay - 0.332)
    return np.maximum(np.minimum(d, np.minimum(_block_in(ay, z), _block_out(ay, z))), x + 1.70)


def cells_area(x, y, z):
    """The headlamp: one unit in three slices."""
    ay = np.abs(y)
    bars = 0.0025 - np.abs(np.mod(ay - 0.18 * (0.915 - z) - 0.5760, 0.0345) - 0.01725)
    return np.maximum(np.maximum(_projector(ay, z) + 0.004, bars), x + 1.70)


def lamp_cover_area(x, y, z):
    ay = np.abs(y)
    return np.maximum(np.maximum(lamp_band(x, y, z) + 0.003, 0.555 - ay), x + 1.66)


def fog_lamp_area(x, y, z):
    """Two stacked beams behind one dark lens."""
    ay = np.abs(y)
    d = np.minimum(box2(ay, z, (0.717, 0.7285), (0.046, 0.0235), 0.003), box2(ay, z, (0.722, 0.6520), (0.050, 0.0255), 0.003))
    return np.maximum(np.maximum(d, 0.0018 - np.abs(ay - 0.720)), x + 1.60)


def fog_back_area(x, y, z):
    return np.maximum(_lens(np.abs(y), z) - 0.001, x + 1.60)


def reverse_area(x, y, z):
    return np.maximum(box2(y, z, (0, 0.5960), (0.076, 0.0125), 0.003), 1.9 - x)


LETTERS = {'C': [(1, 1, .2, 1), (.2, 1, 0, .8), (0, .8, 0, .2), (0, .2, .2, 0), (.2, 0, 1, 0)], 'R': [(0, 0, 0, 1), (0, 1, 1, 1), (1, 1, 1, .45), (1, .45, .3, .45), (.5, .45, 1, 0)],
           'E': [(1, 1, 0, 1), (0, .5, 1, .5), (0, 0, 1, 0)], 'T': [(0, 1, 1, 1), (.5, 1, .5, 0)], 'A': [(0, 0, .5, 1), (.5, 1, 1, 0)]}


def name_rear_area(x, y, z):
    """The model name, low on the left, in plain wide strokes."""
    d, letter, height, pitch = 1e9, 0.0260, 0.0165, 0.0340
    for i, ch in enumerate('CRETA'):
        ox, oz = -0.5805 + i * pitch, 0.8180
        for a, b, c, e in LETTERS[ch]:
            ax, az, bx, bz = ox + a * letter, oz + b * height, ox + c * letter, oz + e * height
            dx, dz = bx - ax, bz - az
            t = np.clip(((y - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz), 0, 1)
            d = np.minimum(d, np.hypot(y - ax - t * dx, z - az - t * dz) - 0.0021)
    return np.maximum(d, 1.9 - x)


_reflector = table([(0.727, 0.680), (0.797, 0.663), (0.789, 0.572), (0.724, 0.588)], 0.004, 0.001)


def reflector_area(x, y, z):
    return np.maximum(_reflector(np.abs(y), z), 1.75 - x)


def cup_area(x, y, z):
    d = 1e9
    for cx, cz in HANDLES:
        d = np.minimum(d, (np.hypot((x - cx) / 0.082, (z - cz) / 0.031) - 1) * 0.031)
    return np.maximum(d, 0.5 - np.abs(y))


SEAMS = [
    ('side', [(-0.846, 1.118), (-0.871, 1.015), (-0.868, 0.806), (-0.857, 0.597), (-0.800, 0.440), (-0.790, 0.330)], 'both'),
    ('side', [(0.243, 1.147), (0.234, 1.060), (0.230, 0.885), (0.230, 0.662), (0.230, 0.455), (0.233, 0.392)], 'both'),
    ('side', [(0.290, 1.541), (0.243, 1.147)], 'both'),
    ('side', [(1.283, 1.262), (1.293, 1.151), (1.250, 0.979), (1.197, 0.866)], 'both'),
    ('side', [(1.400, 1.078), (1.560, 1.080), (1.582, 1.070), (1.594, 0.955), (1.580, 0.930), (1.390, 0.925), (1.369, 0.942), (1.373, 1.052), (1.400, 1.078)], 'left'),
    ('side', [(-1.876, 0.930), (-1.636, 0.794)], 'both'),
    ('side', [(1.672, 0.755), (1.825, 0.975)], 'both'),
]

HUB_Z = WHEEL_R
LINING = (-0.036, 0.012)  # shallow, so that it can't show through the wings
_shared = dict(vars(car))
vars(car).update({k: v for k, v in list(globals().items()) if not k.startswith('__') and k not in ('car', 'np') and v is not _shared.get(k)})
car.under_band, car.frame_out = roof_arc, dark_pillar
car.spoiler_zone = car.vent = nothing


# ---------- what to mesh: see parts.py and assemble.py ----------

def recipes(parts, panels, look):
    """Turn the Duster's lists into this car's."""
    C = car
    for n in ('under_spoiler', 'rear_tread', 'bumper_ribs', 'mudflaps', 'door_grips', 'motor', 'battery', 'cable', 'wheel_steel17'):
        parts.pop(n)
    for n in ('spoiler', 'fins', 'lamp_trim', 'grip_pocket', 'under_panel', 'name_front', 'door_badge'):
        panels.pop(n)
    for n, (f, *rest) in list(parts.items()):
        if hasattr(C, n):
            parts[n] = (getattr(C, n), *rest)
    NOSE = ((-2.24, 0, 0.60), (-1.62, 0.90, 1.02))
    TAIL = ((1.62, 0, 0.63), (2.22, 0.90, 1.58))
    deep = lambda d: (lambda x, y, z: skin(x, y, z) > -d)

    def part(name, shape, area, step, mirrored, keep, material, budget):
        parts[name] = (shape, area, step, mirrored, keep)
        look[name] = (material, budget)

    def sheet(name, up, outline, area, step, edge, material, budget, mirrored=True):
        panels[name] = (up, outline, area, step, mirrored, edge)
        look[name] = (material, budget)

    part('cladding', cladding, ((-2.26, 0, 0.20), (2.20, 0.95, 0.92)), 0.0070, True, None, 'plastic', 20000)
    part('lamp_panel', lamp_panel, NOSE, 0.0050, True, deep(0.060), 'gloss', 9000)
    part('grille_teeth', grille_teeth, ((-2.24, 0, 0.61), (-1.94, 0.56, 0.93)), 0.0038, True, deep(0.038), 'plastic', 12000)
    part('grille_bright', grille_bright, ((-2.24, 0, 0.67), (-1.94, 0.56, 0.93)), 0.0030, True, deep(-0.006), 'silver', 5000)
    part('slats', slats, ((-2.24, 0, 0.61), (-1.98, 0.48, 0.93)), 0.0040, True, deep(0.044), 'plastic', 6000)
    part('lower_grille', lower_grille, ((-2.26, 0, 0.34), (-1.98, 0.48, 0.51)), 0.0042, True, deep(0.044), 'plastic', 9000)
    part('bumper_frame', bumper_frame, ((-2.27, 0, 0.19), (-1.82, 0.74, 0.58)), 0.0056, True, deep(0.028), 'silver', 7000)
    part('rear_frame', rear_frame, ((1.86, 0, 0.36), (2.20, 0.72, 0.67)), 0.0056, True, deep(0.014), 'silver', 6000)
    part('rear_slot', rear_slot, ((1.98, 0, 0.54), (2.18, 0.47, 0.64)), 0.0040, True, deep(0.028), 'plastic', 3600)
    part('vents', vents, ((-2.14, 0.62, 0.42), (-1.72, 0.84, 0.57)), 0.0042, True, deep(0.034), 'plastic', 3600)
    part('sill_trim', sill_trim, ((-0.84, 0.70, 0.24), (0.86, 0.94, 0.42)), 0.0066, True, deep(0.012), 'silver', 3000)
    part('handles', handles, ((-0.07, 0.76, 0.96), (1.21, 0.92, 1.07)), 0.0042, True, deep(0.008), 'paint', 4200)
    part('plate_front', plate_front, ((-2.24, -0.27, 0.48), (-2.19, 0.27, 0.64)), 0.0060, False, None, 'plate', 200)
    part('plate_rear', plate_rear, ((2.02, -0.27, 0.82), (2.12, 0.27, 0.98)), 0.0060, False, None, 'plate', 200)
    part('stop_lamp', stop_lamp, ((1.74, -0.24, 1.45), (1.82, 0.24, 1.49)), 0.0028, False, None, 'red', 300)
    part('rails', rails, ((-0.18, 0.48, 1.48), (1.56, 0.61, 1.66)), 0.0050, True, None, 'rail', 5000)
    part('mirror', mirror, ((-0.84, 0.76, 1.15), (-0.48, 1.07, 1.26)), 0.0026, False, None, 'gloss', 7000)
    part('mirror_lower', mirror_lower, ((-0.84, 0.70, 1.08), (-0.48, 1.07, 1.20)), 0.0026, False, None, 'gloss', 4200)
    part('mirror_glass', mirror_glass, ((-0.60, 0.76, 1.08), (-0.48, 1.07, 1.27)), 0.0030, False, None, 'alloy', 200)
    part('mirror_lamp', mirror_lamp, ((-0.84, 0.90, 1.14), (-0.48, 1.07, 1.19)), 0.0020, False, None, 'silver', 900)
    parts['fin'] = (fin, ((1.16, -0.04, 1.48), (1.58, 0.04, 1.68)), *parts['fin'][2:])
    parts['well_liner'] = (car.well_liner, ((-1.80, 0.42, 0.02), (1.80, 0.94, 0.80)), 0.0120, True, None)
    parts.pop('liner', None)
    parts['engine'] = (engine, ((-1.80, -0.70, 0.28), (-1.08, 0.70, 0.96)), *parts['engine'][2:])
    parts['rear_wiper'] = (rear_wiper, ((1.72, -0.06, 1.14), (2.04, 0.50, 1.30)), 0.0040, False, None)
    T = WHEEL_R + 0.012
    for n, f in (('tyre16', tyre16), ('tyre18', tyre18)):
        part(n, f, ((-T, -0.125, -T), (T, 0.125, T)), 0.0070, False, None, 'rubber', 7000)
    parts['tyre17'] = (parts['tyre17'][0], ((-T, -0.125, -T), (T, 0.125, T)), *parts['tyre17'][2:])
    R, F = ((-0.252, -0.11, -0.252), (0.252, 0.115, 0.252)), ((-0.246, 0.055, -0.246), (0.246, 0.115, 0.246))
    for size, body, bright in ((17, wheel_alloy17, wheel_facets17), (18, wheel_alloy18, wheel_facets18)):
        part(f'wheel_alloy{size}', body, R, 0.0042, False, None, 'steel_black', 12000)
        part(f'wheel_facets{size}', bright, F, 0.0030, False, None, 'alloy', 4200)
    part('wheel_cover16', wheel_cover16, R, 0.0044, False, None, 'alloy', 11000)

    sheet('drl', 0.0010, drl_area, NOSE, 0.0044, 0.006, 'lamp', 3600)
    sheet('lamp_cells', -0.006, cells_area, NOSE, 0.0044, 0.006, 'cells', 1600)
    sheet('lamp_cover', 0.0022, lamp_cover_area, NOSE, 0.0080, 0, 'lens', 1200)
    sheet('name_rear', 0.004, name_rear_area, ((2.00, -0.60, 0.80), (2.14, -0.39, 0.85)), 0.0024, 0.005, 'silver', 2000, False)
    sheet('fog_lamps', -0.0085, fog_lamp_area, ((-2.14, 0.64, 0.60), (-1.76, 0.82, 0.78)), 0.0050, 0.006, 'fog', 1200)
    sheet('fog_back', -0.0095, fog_back_area, ((-2.14, 0.62, 0.58), (-1.74, 0.84, 0.80)), 0.0080, 0, 'gloss', 700)
    sheet('reverse_lamp', -0.008, reverse_area, ((2.00, -0.10, 0.57), (2.18, 0.10, 0.62)), 0.0050, 0.006, 'cells', 300, False)
    sheet('gate_band', -0.0010, gate_band_area, ((1.90, 0, 0.96), (2.14, 0.64, 1.12)), 0.0070, 0.010, 'gloss', 1600)
    sheet('light_bar', 0.0015, light_bar_area, ((1.90, 0, 0.98), (2.14, 0.62, 1.09)), 0.0046, 0.005, 'red', 2200)
    sheet('tail_housing', -0.0010, tail_housing_area, ((1.72, 0.58, 0.95), (2.14, 0.88, 1.13)), 0.0060, 0.008, 'gloss', 1800)
    sheet('tail_lamps', 0.0015, tail_lamp_area, ((1.80, 0.60, 0.98), (2.14, 0.84, 1.09)), 0.0046, 0.005, 'red', 1000)
    sheet('tail_white', 0.0015, tail_white_area, ((1.80, 0.60, 0.97), (2.14, 0.88, 1.10)), 0.0040, 0.004, 'silver', 900)
    sheet('gate_recess', gate_dip, gate_recess_area, ((1.94, 0, 0.78), (2.16, 0.46, 0.99)), 0.0050, 0, 'paint', 3200)
    sheet('gate_rim', -0.003, C.gate_rim_area, ((1.62, 0, 1.16), (2.06, 0.72, 1.50)), 0.0080, 0.008, 'gloss', 2400)
    sheet('gate_glass', -0.005, C.rear_glass_area, ((1.62, 0, 1.17), (2.06, 0.64, 1.48)), 0.012, 0, 'glass', 800)
    sheet('reflectors', 0.0042, reflector_area, ((1.80, 0.70, 0.55), (2.06, 0.84, 0.70)), 0.0050, 0.006, 'red', 500)
    sheet('handle_cups', 0.0012, cup_area, ((-0.08, 0.74, 0.94), (1.22, 0.92, 1.09)), 0.0056, 0, 'gloss', 700)
    sheet('roof_arc', 0.0015, roof_arc, ((-0.24, 0.50, 1.19), (1.74, 0.80, 1.60)), 0.0070, 0.007, 'silver', 4200)
    sheet('dark_pillar', -0.002, dark_pillar_area, ((1.40, 0.44, 1.18), (1.98, 0.80, 1.50)), 0.0080, 0.008, 'gloss', 1800)
    sheet('glass_side', -0.008, C.side_glass_area, ((-0.64, 0.45, 1.09), (1.28, 0.90, 1.54)), 0.012, 0, 'glass', 2200)
    sheet('frame_black', -0.003, frame_area, ((-1.08, 0.3, 1.06), (1.34, 0.90, 1.57)), 0.0080, 0.008, 'gloss', 9000)
    sheet('glass_front', -0.004, C.front_glass_area, ((-1.26, 0, 1.06), (0.06, 0.82, 1.60)), 0.012, 0, 'glass', 1400)
    sheet('cowl', -0.006, C.cowl_area, ((-1.20, 0, 1.02), (-0.74, 0.82, 1.24)), 0.0080, 0, 'plastic', 700)
    sheet('bonnet', 0, C.bonnet_area, ((-2.20, 0, 0.90), (-0.80, 0.92, 1.24)), 0.0066, 0.007, 'paint', 11000)
    sheet('roof_paint', 0, C.roof_area, ((-1.26, 0, 1.06), (2.04, 0.86, 1.66)), 0.0090, 0.007, 'roof', 9000)
    sheet('sunroof_front', -0.001, sunroof_a, ((-0.22, 0, 1.50), (0.46, 0.46, 1.66)), 0.012, 0.014, 'gloss', 1200)
    sheet('sunroof_rear', -0.001, sunroof_b, ((0.34, 0, 1.50), (1.04, 0.46, 1.66)), 0.012, 0.014, 'gloss', 1200)
    for n, step in (('gate_paint', 0.0080), ('gate_inner', 0.018)):
        up, area, _, _, m, e = panels[n]
        panels[n] = (up, area, TAIL, step, m, e)
    up, area, _, step, m, e = panels['body_paint']
    panels['body_paint'] = (up, area, ((-2.24, 0, 0.22), (2.20, 0.95, 1.32)), 0.0082, m, e)


def dark_pillar_area(x, y, z):
    return _less(dark_pillar(x, y, z), gate(x, y, z) - 0.001, roof_arc(x, y, z) - 0.001)


def rear_wiper(x, y, z):
    """A short arm lying along the foot of the rear glass."""
    ay = np.abs(y)
    zc = 1.232 - 0.045 * np.clip(y, 0, 0.5)
    s = skin(x, y, z)
    blade = np.maximum(np.abs(s - 0.012) - 0.0075, np.maximum(np.abs(z - zc) - 0.0055, np.abs(y - 0.245) - 0.205))
    arm = np.maximum(np.abs(s - 0.022) - 0.0060, np.maximum(np.abs(z - zc + 0.006) - 0.0100 + 0.010 * np.clip(y, 0, 0.5), np.abs(y - 0.120) - 0.130))
    boss = np.maximum(np.abs(s - 0.010) - 0.018, np.hypot(y, z - 1.224) - 0.022)
    return np.maximum(rmin(np.minimum(blade, arm), boss, 0.004), 1.7 - x)


def sunroof_a(x, y, z):
    return np.maximum(sunroof(x, y, z), x - 0.4040) + 0.0015


def sunroof_b(x, y, z):
    return np.maximum(sunroof(x, y, z), 0.4040 - x) + 0.0015


GATE = ('gate_paint', 'gate_inner', 'gate_rim', 'gate_band', 'gate_glass', 'gate_recess', 'light_bar', 'name_rear', 'stop_lamp', 'rear_wiper', 'plate_rear')
WHEELS = ('tyre16', 'tyre17', 'tyre18', 'wheel_cover16', 'wheel_alloy17', 'wheel_facets17', 'wheel_alloy18', 'wheel_facets18', 'brake', 'caliper')
SHOWN = ('tyre18', 'wheel_alloy18', 'wheel_facets18')
HIDDEN = ('engine',)
PIVOTS = {
    'tailgate': (1.690, 0.0, 1.490),
    'mirror_r': (-0.720, 0.790, 1.120), 'mirror_l': (-0.720, -0.790, 1.120),
    'wiper_a_pivot': (-1.095, -0.56, 1.171), 'wiper_b_pivot': (-1.095, 0.02, 1.177),
}
