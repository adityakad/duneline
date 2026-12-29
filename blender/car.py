"""The car, as shapes: an unofficial likeness of the 2026 Renault Duster sold in India.

Modelled from scratch. Proportions were measured from press photos and the published
dimensions (4.34 m long, 1.81 m wide, 2.66 m wheelbase). The maker's logo is left off on purpose.

Metres. x runs front (-) to back (+), +y is the car's right, z is up, the ground is z = 0.
"""
import numpy as np
from sdf import (Curve, Table2D, box, box2, capsule, cut, fillet, polygon, rmax, rmin, rot, smoothstep, spline)

AXLE_F, AXLE_R, WHEEL_Y, WHEEL_R = -1.3285, 1.3285, 0.785, 0.350
HUB_Z = WHEEL_R


def table(points, radii, step=0.004):
    p = fillet(points, radii)
    lo, hi = p.min(0) - 0.6, p.max(0) + 0.6
    return Table2D(lambda u, v: polygon(u, v, p), lo[0], hi[0], lo[1], hi[1], step, key=p)


def sym(points):
    """Mirror a half outline (y >= 0, top to bottom) into a closed one."""
    return points + [(-a, b) for a, b in reversed(points)]


# ---------- the outer skin ----------

def _run(points, near=0.07):
    """A long, even curve through measured points. Averaging over a few centimetres takes out the last millimetres of measuring error."""
    c = spline(points, 0.01)
    n = int(near / 0.01)
    w = np.hanning(2 * n + 3)[1:-1]
    w /= w.sum()
    ends = np.concatenate([2 * c[0] - c[n:0:-1], c, 2 * c[-1] - c[-2:-n - 2:-1]])
    c = np.stack([np.convolve(ends[:, a], w, 'valid') for a in (0, 1)], 1)
    return c[::3] if len(c) % 3 == 1 else np.concatenate([c[::3], c[-1:]])


_NOSE = fillet(
    [(-0.920, 0.288), (-1.200, 0.268), (-1.870, 0.262), (-1.992, 0.336), (-2.044, 0.366), (-2.118, 0.475), (-2.144, 0.655), (-2.120, 0.738), (-2.066, 0.803),
     (-2.090, 0.890), (-2.069, 0.948), (-2.017, 0.978)],
    [0, 0.1, 0.04, 0.05, 0.03, 0.06, 0.05, 0.03, 0.02, 0.05, 0.03, 0])
_BONNET = _run([(-2.017, 0.978), (-1.947, 1.006), (-1.876, 1.033), (-1.771, 1.065), (-1.595, 1.093), (-1.419, 1.114), (-1.243, 1.127), (-1.102, 1.134), (-0.905, 1.140)])
_ROOF = _run([(-0.905, 1.140), (-0.715, 1.286), (-0.538, 1.412), (-0.362, 1.503), (-0.186, 1.563), (-0.010, 1.598), (0.166, 1.619), (0.519, 1.632), (0.871, 1.632),
              (1.224, 1.621), (1.478, 1.603), (1.690, 1.560)])
_TAIL = fillet(
    [(1.690, 1.560), (1.835, 1.410), (2.035, 1.212), (2.078, 1.161), (2.098, 1.020), (2.105, 0.921), (2.099, 0.738),
     (2.092, 0.668), (2.120, 0.650), (2.160, 0.597), (2.153, 0.470), (2.081, 0.360), (1.835, 0.326), (1.700, 0.305), (0.900, 0.302)],
    [0, 0.6, 0.06, 0.05, 0.3, 0.3, 0.3, 0.008, 0.02, 0.04, 0.03, 0.03, 0.1, 0.04, 0])
SIDE = np.concatenate([_NOSE, _BONNET[1:], _ROOF[1:], _TAIL[1:]])
_side = Table2D(lambda u, v: polygon(u, v, SIDE), -2.7, 2.7, -0.2, 2.1, 0.0025, key=SIDE)


def _soften(t, z0, z1, cells):
    """Blend the field's last hard steps away above z0, so long reflections run clean."""
    w = np.exp(-0.5 * (np.arange(-3 * cells, 3 * cells + 1) / cells) ** 2)
    w /= w.sum()
    soft = t.t
    for axis in (0, 1):
        pad = [(0, 0), (0, 0)]
        pad[axis] = (3 * cells, 3 * cells)
        wide = np.pad(soft, pad, mode='edge')
        soft = sum(k * np.take(wide, np.arange(soft.shape[axis]) + i, axis=axis) for i, k in enumerate(w))
    z = t.v0 + np.arange(t.t.shape[1]) * t.step
    on = smoothstep(z0, z1, z)[None, :]
    t.t = (t.t * (1 - on) + soft * on).astype(np.float32)


_soften(_side, 0.98, 1.03, 5)

# creased below the waist, one even sweep above it
_width = Curve([(0.0, 0.79), (0.30, 0.826), (0.36, 0.838), (0.465, 0.842), (0.600, 0.852), *map(tuple, _run(
    [(0.812, 0.862), (0.887, 0.857), (0.996, 0.845), (1.060, 0.827), (1.127, 0.793), (1.224, 0.750), (1.409, 0.692), (1.540, 0.640), (1.640, 0.585), (1.80, 0.52)], 0.05))], blur=0.013)
_shoulder = Curve([(0, 0), (0.45, 0.1), (0.62, 0.55), (0.80, 1), (0.99, 1), (1.09, 0.55), (1.18, 0), (2, 0)], blur=0.06)


def half_width(x, z):
    w = _width(z)
    # hips over the wheels, starting along a slanted line in the doors
    rear = smoothstep(0.62, 1.20, x + 0.75 * (z - 0.80))
    front = smoothstep(-0.78, -1.10, x - 0.25 * (z - 0.80))
    w = w + (0.027 * rear + 0.021 * front) * _shoulder(z)
    # the body narrows towards both ends, most of all at the waist
    waist = 0.25 + 0.75 * smoothstep(0.55, 0.95, z)
    w = w - 0.155 * _ease(x - 1.47, 0.05) * waist - 0.095 * _ease(-x - 1.58, 0.05) * waist
    up = smoothstep(1.05, 1.25, z)
    return w - up * (0.040 * (np.abs(x - 0.45) / 1.35) ** 2.2 + 0.060 * smoothstep(1.32, 1.75, x) - 0.035 * smoothstep(1.6, 2.0, x))


def _ease(t, r):
    """max(t, 0) with a soft start."""
    return np.where(t < -r, 0, np.where(t > r, t, (t + r) ** 2 / (4 * r)))


# How far the nose and tail fall back towards the corners, seen from above
_nose_hi = Curve([(0, 0), (0.20, 0.004), (0.37, 0.016), (0.46, 0.036), (0.55, 0.072), (0.646, 0.119), (0.72, 0.172), (0.785, 0.242), (0.832, 0.345), (0.87, 0.50), (1.4, 2.6)], blur=0.03, smooth=True)
_nose_lo = Curve([(0, 0), (0.25, 0.004), (0.45, 0.022), (0.60, 0.055), (0.66, 0.080), (0.729, 0.125), (0.774, 0.158), (0.831, 0.236), (0.865, 0.34), (1.4, 2.0)], blur=0.02, smooth=True)
_tail_hi = Curve([(0, 0), (0.20, 0.003), (0.33, 0.012), (0.42, 0.028), (0.52, 0.047), (0.565, 0.066), (0.68, 0.122), (0.76, 0.160), (0.79, 0.185), (0.82, 0.27), (1.4, 2.4)], blur=0.02, smooth=True)
_tail_lo = Curve([(0, 0), (0.30, 0.012), (0.50, 0.048), (0.68, 0.092), (0.74, 0.175), (0.80, 0.300), (0.83, 0.38), (1.4, 2.4)], blur=0.02, smooth=True)


def _plan(x, ay, z):
    """That fall-back at a point, and how steeply it grows sideways."""
    n = smoothstep(-1.42, -1.72, x)
    hi = smoothstep(0.775, 0.850, z)
    t = smoothstep(1.35, 1.75, x)
    low = smoothstep(0.700, 0.640, z)
    k = 1 + 0.18 * smoothstep(1.15, 1.25, z)
    # the windscreen curves as well, more at the top
    s = (0.030 + 0.100 * smoothstep(1.20, 1.50, z)) * smoothstep(0.30, -0.45, x) * (1 - n)
    back = -n * (hi * _nose_hi(ay) + (1 - hi) * _nose_lo(ay)) + t * k * ((1 - low) * _tail_hi(ay) + low * _tail_lo(ay)) - s * (ay / 0.9) ** 2.4
    grow = n * (hi * _nose_hi.slope(ay) + (1 - hi) * _nose_lo.slope(ay)) + t * k * ((1 - low) * _tail_hi.slope(ay) + low * _tail_lo.slope(ay)) + s * 2.67 * (ay / 0.9) ** 1.4
    return back, grow


def flank(x, ay, z):
    """The sides alone."""
    return (ay - half_width(x, z)) / np.sqrt(1 + _width.slope(z) ** 2)


def _bonnet_relief(x, ay):
    """Height added to the bonnet: a broad raised panel, with two tapered scoops let into it."""
    on = smoothstep(-1.79, -1.70, x) * smoothstep(-1.00, -1.10, x)
    edge = 0.415 + 0.150 * (x + 1.80)
    plateau = smoothstep(edge + 0.022, edge - 0.022, ay)
    line = 0.185 + 0.085 * (x + 1.60)
    # each scoop runs out to a point at the front; it is steep on its outer side and climbs back slowly towards the middle
    grow = np.clip((x + 1.70) / 0.45, 0, 1)
    across = smoothstep(line + 0.012, line - 0.008, ay) * smoothstep(line - 0.028 - 0.100 * grow, line - 0.008, ay)
    along = grow ** 0.7 * smoothstep(-1.06, -1.16, x)
    return on * plateau * 0.011 - across * along * 0.015


def skin(x, y, z):
    ay = np.abs(y)
    t = ay / 0.9
    high = smoothstep(1.05, 1.22, z)
    back, grow = _plan(x, ay, z)
    xe = x + back
    ze = z + smoothstep(0.86, 1.0, z) * (0.040 + 0.035 * smoothstep(1.30, 1.50, z)) * t ** 2.2
    ze = ze - _bonnet_relief(x, ay)
    e = 0.004
    lean = grow * (_side(xe + e, ze) - _side(xe - e, ze)) / (2 * e)
    s = _side(xe, ze) / np.sqrt(1 + lean ** 2)
    r = 0.022 + 0.014 * high + 0.012 * smoothstep(1.30, 1.50, z)
    return rmax(s, flank(x, ay, z), r)


# ---------- regions, seen straight on ----------

_dlo = table([(-0.800, 1.112), (-0.620, 1.262), (-0.450, 1.366), (-0.300, 1.440), (-0.150, 1.494), (0.000, 1.525), (0.150, 1.541),
              (0.300, 1.549), (0.600, 1.548), (0.950, 1.543), (1.245, 1.528), (1.420, 1.352), (1.408, 1.330), (1.140, 1.230),
              (0.930, 1.160), (0.500, 1.141), (0.150, 1.126), (-0.250, 1.106), (-0.600, 1.094)],
             [0.010, 0.6, 0.6, 0.5, 0.5, 0.6, 1, 1, 1, 1, 0.035, 0.02, 0.02, 0.3, 0.25, 1, 1, 1, 0.08])
_win_f = table([(-0.690, 1.150), (-0.600, 1.236), (-0.450, 1.340), (-0.300, 1.417), (-0.150, 1.473), (0.020, 1.507), (0.186, 1.520), (0.096, 1.150)],
               [0.02, 0.5, 0.6, 0.5, 0.5, 0.4, 0.025, 0.02])
_win_r = table([(0.362, 1.528), (0.880, 1.522), (0.958, 1.350), (0.945, 1.205), (0.820, 1.166), (0.302, 1.151)],
               [0.02, 0.03, 0.06, 0.03, 0.10, 0.02])
_win_q = table([(1.040, 1.505), (1.236, 1.497), (1.382, 1.350), (1.170, 1.268)], [0.03, 0.04, 0.03, 0.03])
_screen = table(sym([(0.575, 1.556), (0.730, 1.172)]), 0.05)
_rear_glass = table(sym([(0.470, 1.468), (0.520, 1.236)]), 0.05)
_gate = table(sym([(0.555, 1.90), (0.555, 1.560), (0.590, 1.400), (0.575, 1.215), (0.560, 1.153), (0.579, 0.921), (0.549, 0.683), (0.548, 0.670)]),
              [0, 0.03, 0.2, 0.05, 0.03, 0.08, 0.02, 0, 0, 0.02, 0.08, 0.03, 0.05, 0.2, 0.03, 0])
_roof_zone = table([(-0.965, 1.130), (0.90, 1.130), (1.235, 1.549), (1.70, 1.512), (1.90, 1.40), (1.95, 1.95), (-0.965, 1.95)], 0)
_OUTER = {
    'f': [(-1.823, 0.10), (-1.823, 0.540), (-1.795, 0.635), (-1.740, 0.712), (-1.650, 0.783), (-1.550, 0.840), (-1.460, 0.860), (-1.350, 0.866),
          (-1.190, 0.862), (-1.090, 0.842), (-1.000, 0.780), (-0.945, 0.716), (-0.895, 0.655), (-0.867, 0.600), (-0.853, 0.420), (-0.850, 0.10)],
    'r': [(0.836, 0.10), (0.838, 0.470), (0.846, 0.570), (0.900, 0.667), (0.960, 0.737), (1.040, 0.806), (1.110, 0.845), (1.200, 0.863),
          (1.350, 0.873), (1.480, 0.872), (1.570, 0.857), (1.650, 0.805), (1.720, 0.728), (1.785, 0.637), (1.808, 0.550), (1.810, 0.10)]}
_INNER = {
    'f': [(-1.752, -0.05), (-1.748, 0.530), (-1.705, 0.618), (-1.630, 0.692), (-1.550, 0.738), (-1.470, 0.760), (-1.350, 0.766),
          (-1.200, 0.766), (-1.120, 0.745), (-1.045, 0.692), (-0.980, 0.620), (-0.938, 0.545), (-0.927, 0.400), (-0.925, -0.05)],
    'r': [(0.932, -0.05), (0.935, 0.480), (0.972, 0.586), (1.030, 0.660), (1.100, 0.716), (1.190, 0.752), (1.300, 0.762), (1.470, 0.762),
          (1.560, 0.742), (1.640, 0.682), (1.705, 0.608), (1.742, 0.530), (1.746, 0.400), (1.746, -0.05)]}
_arch = {k: (table(_OUTER[k], 0.10), table(_INNER[k], 0.10)) for k in 'fr'}
_frame_out = table([(0.122, 0.760), (0.158, 0.738), (0.208, 0.738), (0.240, 0.752), (0.565, 0.748), (0.625, 0.712), (0.700, 0.575), (0.720, 0.488), (0.714, 0.420), (0.672, 0.345),
                    (-0.672, 0.345), (-0.714, 0.420), (-0.720, 0.488), (-0.700, 0.575), (-0.625, 0.712), (-0.565, 0.748), (-0.240, 0.752), (-0.208, 0.738), (-0.158, 0.738), (-0.122, 0.760)],
                   [0.006, 0.006, 0.006, 0.006, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.006, 0.006, 0.006, 0.006], 0.003)
_frame_in = table(sym([(0.500, 0.668), (0.530, 0.640), (0.602, 0.480), (0.612, 0.408), (0.590, 0.384), (0.480, 0.368)]), 0.012, 0.003)
_slot_c = table([(-0.088, 0.748), (0.088, 0.748), (0.106, 0.716), (-0.106, 0.716)], 0.003, 0.002)
_slot_s = table([(0.262, 0.739), (0.478, 0.735), (0.486, 0.703), (0.236, 0.707)], 0.003, 0.002)
_under = table([(0.622, 0.830), (0.622, 0.797), (0.660, 0.774), (0.683, 0.738), (0.684, 0.650), (0.668, 0.572), (0.655, 0.480), (-0.655, 0.480), (-0.668, 0.572), (-0.684, 0.650), (-0.683, 0.738), (-0.660, 0.774), (-0.622, 0.797), (-0.622, 0.830)], 0.012)
_vent = table([(0.763, 0.737), (0.829, 0.741), (0.832, 0.705), (0.815, 0.650), (0.785, 0.564), (0.768, 0.553), (0.727, 0.549), (0.757, 0.650)], 0.005, 0.002)
_tail_panel = table(sym([(0.700, 1.162), (0.700, 0.914), (0.400, 0.917), (0.326, 0.880)]), 0.010)
_recess = table(sym([(0.395, 1.102), (0.528, 1.102), (0.472, 1.048), (0.548, 0.930), (0.400, 0.930), (0.328, 0.893)]), 0.004)
_ring = table(sym([(0.205, 0.611), (0.243, 0.645), (0.545, 0.645), (0.635, 0.602), (0.690, 0.540), (0.690, 0.487), (0.605, 0.445)]), 0.010, 0.003)
_ring_in = table(sym([(0.196, 0.562), (0.248, 0.598), (0.553, 0.598), (0.622, 0.530), (0.605, 0.503)]), 0.008, 0.003)
_fin_line = fillet([(1.622, 1.411), (1.773, 1.506), (1.768, 1.480), (1.755, 1.440), (1.756, 1.408), (1.768, 1.384), (1.802, 1.357), (1.863, 1.313), (1.957, 1.240), (1.952, 1.229), (1.860, 1.250), (1.764, 1.299)],
                   [0.002, 0.003, 0.02, 0.03, 0.03, 0.03, 0.1, 0.3, 0.004, 0.006, 0.10, 0.2], 8)
_spoiler_side = fillet([(1.420, 1.90), (1.420, 1.590), (1.434, 1.560), (1.474, 1.520), (1.545, 1.468), (1.622, 1.411), (1.773, 1.506), (2.10, 1.480), (2.10, 1.90)],
                       [0, 0.05, 0.05, 0.10, 0.6, 0.002, 0.002, 0, 0], 8)
_sill = table([(-0.785, 0.408), (-0.712, 0.440), (0.170, 0.453), (0.650, 0.464), (0.832, 0.458), (0.808, 0.412), (0.440, 0.405), (0.350, 0.420), (-0.730, 0.402)], 0.004, 0.003)
_badge = table([(-0.599, 1.002), (-0.892, 0.995), (-0.892, 0.880), (-0.597, 0.889)], 0.008, 0.002)
_rail_out = table([(-0.290, 1.560), (0.000, 1.655), (0.200, 1.666), (0.500, 1.671), (0.900, 1.668), (1.180, 1.654), (1.440, 1.560)], [0, 0.12, 1.5, 1.5, 1.5, 0.12, 0], 0.003)
_rail_in = table([(0.075, 1.600), (0.110, 1.634), (0.500, 1.642), (1.040, 1.634), (1.115, 1.590), (1.115, 1.50), (0.075, 1.50)], [0, 0.012, 1.5, 0.012, 0, 0, 0], 0.003)


def _fin(x, z):
    """Side view of the spoiler's ends, worked out exactly so the gloss black reflects cleanly."""
    return polygon(x, z, _fin_line)


def arch_out(x, z):
    return np.minimum(_arch['f'][0](x, z), _arch['r'][0](x, z))


def arch_in(x, z):
    return np.minimum(_arch['f'][1](x, z), _arch['r'][1](x, z))


def wells(x, y, z):
    return np.maximum(arch_in(x, z), 0.50 - np.abs(y))


def glasshouse(x, y, z):
    return np.maximum(_dlo(x, z), 0.30 - np.abs(y))


def side_windows(x, y, z):
    return np.minimum(np.minimum(_win_f(x, z), _win_r(x, z)), _win_q(x, z))


def windscreen(x, y, z):
    return np.maximum(_screen(y, z), np.maximum(x - 0.05, -0.985 - x))


def gate(x, y, z):
    return np.maximum(_gate(y, z), 1.660 - x)


def rear_glass(x, y, z):
    return np.maximum(_rear_glass(y, z), 1.6 - x)


def sunroof(x, y, z, x0=-0.02, x1=1.12, hw=0.455):
    return np.maximum(box2(x, y, ((x0 + x1) / 2, 0), ((x1 - x0) / 2, hw), 0.05), 1.45 - z)


def _lamp_low(x):
    return np.maximum(0.803, 0.900 + (x + 1.733) * 0.84)


def lamp_band(x, y, z):
    """Headlamps and grille: one dark band that wraps round the corners to a point."""
    top = 0.950 - 0.014 * smoothstep(0, 0.45, np.abs(y)) + 0.011 * smoothstep(0.55, 0.8, np.abs(y))
    return np.maximum(np.maximum(z - top, (_lamp_low(x) - z) * 0.77), x + 1.720 + 0.12 * (0.948 - z))


def bonnet(x, y, z):
    """The bonnet lid. Its edges are the shut lines."""
    ay = np.abs(y)
    reach = np.interp(x, [-2.03, -1.95, -1.88, -1.79, -1.60, -1.30, -0.96], [0.625, 0.642, 0.650, 0.672, 0.712, 0.742, 0.765])
    return np.maximum(np.maximum(ay - reach, x + 0.80), 0.90 - z)


def cowl(x, y, z):
    """Black strip at the foot of the windscreen, where the wipers sit."""
    ay = np.abs(y)
    at = x - 0.090 * (ay / 0.9) ** 2.4
    return np.maximum(np.maximum(-1.012 - at, at + 0.88), np.maximum(ay - 0.745, 1.05 - z))


def under_band(x, y, z):
    return np.maximum(_under(y, z), x + 1.80)


def frame_out(x, y, z):
    return np.maximum(_frame_out(y, z), x + 1.75)


def vent(x, y, z):
    return np.maximum(_vent(np.abs(y), z), x + 1.70)


def tail_lamp_zone(x, y, z):
    ay = np.abs(y)
    top = 1.063 + (x - 1.680) * 0.29
    low = 0.978 - (x - 1.680) * 0.175
    line = np.interp(z, [0.683, 0.921, 1.153, 1.20], [0.553, 0.583, 0.564, 0.555])
    return np.maximum(np.maximum(z - top, low - z) * 0.96, np.maximum(1.680 + 0.04 * (1.06 - z) - x, line - ay))


def _gate_line(z):
    """Where the tailgate ends and the lamps begin."""
    return np.interp(z, [0.683, 0.921, 1.153, 1.20], [0.555, 0.585, 0.566, 0.557])


def tail_panel(x, y, z):
    return np.maximum(np.maximum(_tail_panel(y, z), 1.85 - x), np.abs(y) - _gate_line(z))


def fog_pocket(x, y, z):
    return np.maximum(box2(np.abs(y), z, (0.748, 0.408), (0.040, 0.031), 0.006), x + 1.60)


def clad_region(x, y, z):
    sill = np.maximum(z - np.interp(x, [-0.80, -0.72, 0.17, 0.65, 0.84], [0.415, 0.448, 0.462, 0.473, 0.466]), np.abs(x) - 1.35)
    nose = np.maximum(z - 0.491, x + 1.70)
    tail = np.maximum((z - np.interp(x, [1.80, 1.99, 2.02], [0.560, 0.672, 0.674])) * 0.87, 1.70 - x)
    return np.minimum(np.minimum(sill, arch_out(x, z)), np.minimum(nose, tail))


def roof_zone(x, y, z):
    return _roof_zone(x, z)


# ---------- the parts ----------

GAP = 0.0030
SKIN_T, LINER_T = 0.028, 0.045


def _hollow(x, y, z, depth):
    s = skin(x, y, z) + depth
    return np.maximum(np.maximum(s, 0.40 - z), np.maximum(-0.98 - x, x - 2.4))


def arch_lip(x, z):
    """A rolled edge round each wheel opening, with a shallow channel beside it."""
    d = arch_in(x, z)
    return 0.004 * smoothstep(0.022, 0.014, d) - 0.0035 * np.exp(-((d - 0.030) / 0.006) ** 2)


def cladding(x, y, z):
    ay = np.abs(y)
    # the arches stand proud, with a sloping face round their outer edge
    d = arch_out(x, z)
    ends = smoothstep(1.99, 1.84, np.abs(x))
    grow = 0.006 + 0.019 * smoothstep(-0.002, -0.030, d) * ends
    # the sill's insert stands out above a set-back foot
    sill = np.abs(x) < 0.86
    grow = grow + sill * (0.007 * smoothstep(0.003, -0.003, _sill(x, z)) - 0.012 * smoothstep(0.350, 0.342, z)) * smoothstep(-0.002, 0.004, d)
    # behind: a flat step on top of the bumper, and a crease across its corners
    back = smoothstep(1.86, 1.96, x)
    grow = grow - back * 0.006 * smoothstep(0.532, 0.522, z) * smoothstep(0.66, 0.72, ay)
    s = np.maximum(skin(x, y, z) - grow, -_hollow(x, y, z, SKIN_T))
    s = np.maximum(s, -wells(x, y, z))
    s = rmax(s, clad_region(x, y, z) + GAP, 0.005)
    s = cut(s, fog_pocket(x, y, z) - 0.001)
    s = cut(s, np.maximum(np.maximum(_ring_in(y, z), 2.0 - x), -(skin(x, y, z) + 0.010)) - 0.001)
    return cut(s, frame_out(x, y, z) - 0.002)


def well_liner(x, y, z):
    """Dark cups behind the wheels, so you can't see into the body."""
    w = np.maximum(arch_in(x, z), 0.46 - np.abs(y))
    return np.maximum(np.maximum(w - 0.026, 0.005 - w), skin(x, y, z) + 0.010)


def liner(x, y, z):
    # thicker than two mesh cells, or it breaks up. Only the inner face is kept.
    s = np.maximum(skin(x, y, z) + 0.004, -_hollow(x, y, z, LINER_T))
    s = np.maximum(s, -wells(x, y, z))
    s = np.maximum(s, np.maximum(0.42 - z, -0.94 - x))
    for cutter in (side_windows, windscreen, gate, sunroof):
        s = cut(s, cutter(x, y, z) - 0.004)
    return s


# ---------- nose ----------

def _layer(x, y, z, proud, depth):
    s = skin(x, y, z)
    return np.maximum(s - proud, -(s + depth))


_LENS = [table(p, 0.004, 0.002) for p in (
    [(0.536, 0.867), (0.632, 0.867), (0.628, 0.812), (0.556, 0.809), (0.540, 0.822)],
    [(0.662, 0.867), (0.742, 0.867), (0.722, 0.815), (0.664, 0.812), (0.652, 0.826)],
    [(0.752, 0.867), (0.788, 0.867), (0.776, 0.818), (0.734, 0.816)])]


def _modules(ay, z, grow=0.0):
    """The light units in each headlamp, wide by the grille and narrow at the corner."""
    return np.minimum(np.minimum(_LENS[0](ay, z), _LENS[1](ay, z)), _LENS[2](ay, z)) - grow


def lamp_panel(x, y, z):
    """Dark backing of the band. The grille sits deeper than the lamps, and the light units have a trough of their own."""
    ay = np.abs(y)
    sink = 0.005 + 0.024 * smoothstep(0.436, 0.424, ay)
    row = np.maximum(np.maximum(z - 0.872, 0.440 - ay), x + 1.800)
    sink = sink + 0.016 * smoothstep(0.004, -0.010, row)
    return rmax(_layer(x, y, z, -sink, 0.062), lamp_band(x, y, z) - 0.008, 0.001)


def grille_teeth(x, y, z):
    """A band of six-sided plates that carries the name, over two rows of open cells with lipped sills."""
    ay = np.abs(y)
    side = ay - 0.436 + 0.32 * np.maximum(0, 0.905 - z)
    pitch = 0.0655
    k = np.abs(np.mod(y, 2 * pitch) - pitch)  # 0 between letters, pitch at a letter
    w = np.abs(z - 0.906)
    plate = np.maximum(0.872 - z, z - 0.946)
    groove = np.abs(np.abs(k - pitch / 2) - 0.35 * np.maximum(0, w - 0.012)) - 0.0022
    notch = np.maximum(np.maximum(0.930 - z, z - 0.940), np.abs(k) - 0.014)
    face = rmax(_layer(x, y, z, -0.006, 0.040), np.maximum(plate, side), 0.003)
    face = np.maximum(face, -np.maximum(np.minimum(groove, notch), -(skin(x, y, z) + 0.011)))
    # the cells below: sloping posts and a lip along the foot of each row
    d = 9.0
    for row, zc in enumerate((0.8605, 0.8330)):
        u = np.abs(np.mod(y + (pitch if row else 0), 2 * pitch) - pitch)
        post = np.abs(u) - (0.010 + 0.75 * np.maximum(0, zc + 0.012 - z))
        lip = np.abs(z - zc + 0.0125) - 0.0032
        d = np.minimum(d, np.maximum(np.minimum(post, lip), np.abs(z - zc) - 0.0155))
    cells = rmax(_layer(x, y, z, -0.012, 0.034), np.maximum(np.maximum(d, side), x + 1.90), 0.002)
    return np.minimum(np.maximum(face, x + 1.90), cells)


LETTERS = {
    'D': [(0, 0, 0, 1), (0, 1, .80, 1), (.80, 1, 1, .70), (1, .70, 1, .30), (1, .30, .80, 0), (.80, 0, 0, 0)],
    'U': [(0, 1, 0, .22), (0, .22, .2, 0), (.2, 0, .8, 0), (.8, 0, 1, .22), (1, .22, 1, 1)],
    'S': [(1, 1, 0, 1), (0, 1, 0, .5), (0, .5, 1, .5), (1, .5, 1, 0), (1, 0, 0, 0)],
    'T': [(0, 1, 1, 1), (.5, 1, .5, 0)],
    'E': [(1, 1, .18, 1), (.18, 1, 0, .8), (0, .8, 0, .2), (0, .2, .18, 0), (0, .5, 1, .5), (.18, 0, 1, 0)],
    'R': [(0, 0, 0, 1), (0, 1, 1, 1), (1, 1, 1, .5), (1, .5, 0, .5), (.45, .5, 1, 0)],
}


def _word(u, z, centre_z, width, height, letter, stroke):
    """The model name in plain strokes."""
    word, d = 'DUSTER', 1e9
    pitch = (width - letter) / (len(word) - 1)
    for i, ch in enumerate(word):
        ox, oz = -width / 2 + i * pitch, centre_z - height / 2
        for a, b, c, e in LETTERS[ch]:
            ax, az, bx, bz = ox + a * letter, oz + b * height, ox + c * letter, oz + e * height
            dx, dz = bx - ax, bz - az
            t = np.clip(((u - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz), 0, 1)
            d = np.minimum(d, np.maximum(np.abs(u - ax - t * dx), np.abs(z - az - t * dz)) - stroke / 2)
    return d


def bumper_frame(x, y, z):
    """The big bracket round the lower grille, with three slots along its top edge."""
    ay = np.abs(y)
    d_in = _frame_in(y, z)
    ring = cut(_frame_out(y, z), d_in, 0.004)
    slots = np.minimum(_slot_c(y, z), _slot_s(ay, z))
    ring = np.maximum(ring, x + 1.80)
    proud = 0.024 - 0.012 * smoothstep(0.42, 0.30, z)
    # the face slopes back into the opening, and each slot has bevelled sides
    proud = proud - 0.012 * smoothstep(0.024, 0.002, d_in)
    s = rmax(_layer(x, y, z, proud, 0.040), ring + 0.001, 0.007)
    s0 = skin(x, y, z)
    return np.maximum(s, -np.maximum((slots - 0.8 * np.clip(s0 - proud + 0.011, 0, 0.03)) * 0.78, -(s0 + 0.012)))


def lower_grille(x, y, z):
    """Behind the bracket: a ribbed panel for the number plate, over three rows of long cells."""
    ay = np.abs(y)
    back = np.maximum(_layer(x, y, z, -0.034, 0.070), np.maximum(_frame_out(y, z) + 0.012, x + 1.80))
    bars = 9.0
    for zc, h in ((0.5450, 0.0058), (0.5090, 0.0034), (0.4840, 0.0055), (0.4500, 0.0034), (0.4260, 0.0055), (0.3960, 0.0034)):
        bars = np.minimum(bars, np.abs(z - zc) - h)
    # posts that splay out like the legs of an A
    ties = 9.0
    for top, foot, shift in ((0.545, 0.500, 0.0), (0.484, 0.442, 0.018), (0.426, 0.385, 0.036)):
        u = np.abs(np.mod(ay - shift + 0.105, 0.210) - 0.105)
        leg = np.abs(u - 0.55 * np.maximum(0, top - z)) * 0.88 - 0.0052
        ties = np.minimum(ties, np.maximum(leg, np.maximum(z - top - 0.004, foot - z)))
    face = np.maximum(np.minimum(bars, ties), np.maximum(_frame_in(y, z) - 0.004, x + 1.80))
    d = np.minimum(back, np.maximum(_layer(x, y, z, -0.006, 0.040), face))
    ribs = 0.0022 * smoothstep(0.646, 0.643, z) * smoothstep(0.560, 0.563, z) * (0.5 + 0.5 * np.cos((z - 0.5605) * 2 * np.pi / 0.0104))
    plate = np.maximum(np.maximum(0.556 - z, z - 0.700), np.maximum(_frame_in(y, z) - 0.004, x + 1.80))
    return np.minimum(d, np.maximum(_layer(x, y, z, -0.006, 0.040) + ribs, plate))


def vents(x, y, z):
    """Upright vents on the corners: a slatted channel, with a smooth black blade outside it."""
    ay = np.abs(y)
    v = np.maximum(_vent(ay, z), x + 1.70)
    split = ay - (0.800 - 0.23 * np.maximum(0, 0.700 - z))  # less than 0 in the channel
    back = np.maximum(_layer(x, y, z, -0.030, 0.056), v - 0.010)
    slats = np.maximum(np.abs(np.mod(z - 0.40 * (ay - 0.77) - 0.558, 0.0455) - 0.0228) - 0.0050, split)
    rim = cut(v - 0.004, v + 0.0065)
    post = np.abs(split - 0.003) - 0.0045
    blade = np.maximum(-split, v)
    face = np.maximum(_layer(x, y, z, -0.002, 0.030), np.maximum(np.minimum(np.minimum(slats, post), rim), v - 0.004))
    face = np.minimum(face, np.maximum(_layer(x, y, z, -0.007, 0.030), blade))
    return np.minimum(back, face)


def plate_front(x, y, z):
    return rmax(box(x + 0.055 * (z - 0.625), y, z, (-2.170, 0, 0.625), (0.004, 0.250, 0.060), 0.003), np.abs(y) - 0.25, 0.002)


def plate_rear(x, y, z):
    u, v = rot(x - 2.078, z - 0.981, 19)
    return box(u, y, v, (0, 0, 0), (0.004, 0.250, 0.060), 0.003)


# ---------- tail ----------

def _lift(x, ay, z):
    """The spoiler bows forward and down towards its ends."""
    t = ay / 0.52
    return x + 0.055 * t ** 2.4, z + 0.026 * t ** 2.2


def _outside(x, ay, z):
    return flank(x, ay, z) - 0.004


def spoiler(x, y, z):
    """The roof runs on into a spoiler that wraps over the tailgate's corners."""
    ay = np.abs(y)
    u, w = _lift(x, ay, z)
    # the lip has a shallow scoop in the middle
    d = rmax(_spoiler_roof(u + 0.010 * smoothstep(0.30, 0.24, ay), w), flank(x, ay, z), 0.030)
    k = smoothstep(1.430, 1.540, x)
    return skin(x, y, z) * (1 - k) + d * k


def spoiler_area(x, y, z):
    ay = np.abs(y)
    return np.maximum(polygon(x, z, _spoiler_side) + GAP / 2, x + 0.055 * (ay / 0.52) ** 2.4 - 1.8305)


def fins(x, y, z):
    """The black blades under the spoiler's ends, beside the glass, flush with the pillar."""
    return flank(x, np.abs(y), z)


def fins_area(x, y, z):
    return np.maximum(_fin(x, z) + GAP / 2, 0.45 - np.abs(y))


def spoiler_zone(x, y, z):
    """Where the body gives way to the spoiler and its blades."""
    return np.maximum(np.minimum(polygon(x, z, _spoiler_side), np.maximum(_fin(x, z), 0.45 - np.abs(y))), 1.0 - z)


def under_spoiler(x, y, z):
    """The black panel between the spoiler and the glass, which holds the high brake light."""
    ay = np.abs(y)
    u, w = _lift(x, ay, z)
    d = np.maximum(_spoiler_under(u, w), ay - 0.500)
    return np.maximum(d, _outside(x, ay, z) + 0.022)


def stop_lamp(x, y, z):
    """High brake light under the spoiler."""
    u, w = _lift(x, np.abs(y), z)
    return box(u, y, w, (1.727, 0, 1.488), (0.006, 0.190, 0.0055), 0.002)


_spoiler_roof = table([(1.300, 1.618), (1.440, 1.607), (1.600, 1.590), (1.700, 1.571), (1.831, 1.546), (1.95, 1.522), (1.95, 1.20), (1.300, 1.20)], [0, 0.5, 0.8, 0.8, 0.8, 0, 0, 0], 0.003)
_spoiler_under = table([(1.560, 1.560), (1.740, 1.527), (1.795, 1.527), (1.735, 1.500), (1.716, 1.486), (1.742, 1.448), (1.690, 1.440), (1.560, 1.500)], [0, 0, 0.01, 0.02, 0.01, 0.01, 0, 0], 0.003)


def rear_frame(x, y, z):
    """Bracket set into the rear bumper: a stepped brow, two legs and a sill."""
    ring = cut(_ring(y, z), _ring_in(y, z), 0.003)
    proud = 0.022 - 0.010 * smoothstep(0.012, 0.001, _ring_in(y, z)) - 0.012 * smoothstep(0.500, 0.480, z) * smoothstep(0.62, 0.56, np.abs(y))
    return rmax(_layer(x, y, z, proud, 0.020), np.maximum(ring, 2.0 - x), 0.006)


def rear_tread(x, y, z):
    """Ribs along the top of the rear bumper, to stand on."""
    band = np.maximum(np.maximum(z - 0.668, 0.6535 - z), np.abs(y) - 0.545)
    ribs = np.abs(np.mod(y + 0.8 * (x - 2.10), 0.0140) - 0.0070) - 0.0036
    return rmax(_layer(x, y, z, 0.0095, 0.004), np.maximum(np.maximum(band - 0.006, ribs), 2.05 - x), 0.0012)


def bumper_ribs(x, y, z):
    """The dark panel inside the rear bracket, with fine lines along its foot."""
    lines = 0.0022 * smoothstep(0.546, 0.543, z) * (0.5 + 0.5 * np.cos((z - 0.505) * 2 * np.pi / 0.0104))
    cap = np.abs(box2(y, z, (0.455, 0.540), (0.052, 0.036), 0.010)) - 0.0016
    lines = lines + 0.003 * smoothstep(0.0012, -0.0012, cap)
    return np.maximum(_layer(x, y, z, -0.004, 0.012) + lines, np.maximum(_ring_in(y, z) - 0.003, 2.0 - x))


# ---------- sides and roof ----------

def rails(x, y, z):
    ay = np.abs(y)
    prof = cut(_rail_out(x, z), _rail_in(x, z), 0.004)
    yc = 0.600 - 0.30 * np.maximum(0, z - 1.60) - 0.030 * ((x - 0.55) / 0.8) ** 2
    wide = 0.016 + 0.006 * smoothstep(1.665, 1.625, z)
    return rmax(prof, np.abs(ay - yc) - wide, 0.007)


# The mirror, triangulated from three photos. v runs outwards along the glass, u backwards out of it.
_pod = table([(-0.134, 1.130), (-0.143, 1.165), (-0.128, 1.207), (-0.094, 1.242), (-0.052, 1.256), (0.010, 1.252), (0.060, 1.239),
              (0.100, 1.219), (0.122, 1.196), (0.130, 1.165), (0.125, 1.135), (0.110, 1.106), (0.075, 1.096), (0.000, 1.092), (-0.090, 1.092)],
             [0.03, 0.06, 0.06, 0.05, 0.08, 0.3, 0.12, 0.06, 0.04, 0.04, 0.04, 0.02, 0.08, 0.3, 0.02], 0.002)


# how far the cap reaches forward: deepest beside the door, shallow at the outer end
_pod_deep = Curve([(-0.20, 0.150), (-0.10, 0.148), (-0.03, 0.138), (0.03, 0.114), (0.08, 0.086), (0.13, 0.068), (0.20, 0.060)], blur=0.02)


def _pod_axes(x, y):
    return rot(x + 0.555, y - 0.925, -25)


def _mirror_pod(u, v, z):
    e = np.minimum(-_pod(v, z), 0.090)
    bowl = (np.hypot(np.maximum(0.033 - u, 0) / _pod_deep(v), 1 - e / 0.090) - 1) * 0.080
    inner = (-0.088 - 0.44 * (0.033 - u) - v) * 0.915
    return rmax(rmax(bowl, inner, 0.018), u - 0.033, 0.005)


def _pod_split(v):
    """The lower edge of the painted cap: it steps up over the indicator."""
    return 1.136 + 0.019 * smoothstep(0.022, 0.040, v)


def mirror(x, y, z):
    """The painted cap of the right door mirror. The left one is a reflection."""
    u, v = _pod_axes(x, y)
    return rmax(rmax(_mirror_pod(u, v, z), _pod_split(v) - z, 0.003), u - 0.0215, 0.002)


def mirror_lower(x, y, z):
    """The black half: the rim round the glass, the slot for the indicator, the underside and the foot."""
    u, v = _pod_axes(x, y)
    pod = _mirror_pod(u, v, z)
    split = _pod_split(v)
    s = pod + 0.0010 + 0.0040 * smoothstep(split - 0.001, split + 0.004, z) * smoothstep(0.0227, 0.0200, u)
    s = cut(s, np.maximum(rmax(pod + 0.0125, _pod(v, z) + 0.0150, 0.004), 0.0215 - u))
    foot = box(u + 0.066 - 0.25 * (z - 1.11), v, z, (0, -0.126, 1.110), (0.034, 0.054, 0.024), 0.012)
    return rmin(s, foot, 0.008)


def mirror_lamp(x, y, z):
    """The indicator, a slim strip under the cap."""
    u, v = _pod_axes(x, y)
    pod = _mirror_pod(u, v, z)
    return rmax(np.maximum(pod - 0.0004, -(pod + 0.0060)), np.maximum(np.maximum(np.abs(z - 1.1475) - 0.0050, 0.036 - v), u - 0.012), 0.0015)


def mirror_glass(x, y, z):
    u, v = _pod_axes(x, y)
    inner = (-0.088 - 0.44 * (0.033 - u) - v) * 0.915
    return rmax(np.maximum(_pod(v, z), inner) + 0.0140, np.abs(u - 0.0225) - 0.0030, 0.001)


def plain_mirror_lower(x, y, z):
    foot = capsule(x, y, z, (-0.640, 0.800, 1.122), (-0.622, 0.885, 1.128), 0.022)
    u, v = rot(x + 0.600, y - 0.932, -10)
    base = box(u - 0.010, v, z, (0, 0, 1.128), (0.074, 0.088, 0.018), 0.014)
    return rmin(foot, base, 0.02)


def plain_mirror_glass(x, y, z):
    u, v = rot(x + 0.600, y - 0.932, -10)
    return box(u, v, z, (0.0460, -0.004, 1.178), (0.0085, 0.078, 0.050), 0.003)


def handles(x, y, z):
    ay = np.abs(y)
    w = half_width(np.asarray(0.0), np.asarray(0.955))
    u = x - 0.007
    # a bar that is deep at the front and tapers to a point behind
    half = 0.0165 - 0.050 * np.maximum(0, u) - 0.02 * np.maximum(0, -u - 0.06)
    bar = box(x, ay, z, (0.007, w + 0.0165 - 0.9 * u ** 2, 0.955), (0.120, 0.0085, half), 0.0075)
    feet = np.minimum(box(x, ay, z, (-0.098, w + 0.008, 0.955), (0.014, 0.018, 0.012), 0.006),
                      box(x, ay, z, (0.106, w + 0.008, 0.955), (0.013, 0.018, 0.008), 0.006))
    return rmin(bar, feet, 0.006)


def fin(x, y, z):
    base = 1.592
    prof = np.maximum(np.maximum(z - base - 0.072, (x - 1.500) * 0.9 - 0.070 + (z - base) * 0.35),
                      -(x - 1.370) * 0.62 + (z - base) * 0.78)
    return rmax(prof, np.abs(y) - 0.020 + (z - base) * 0.17, 0.008)


def wiper(x, y, z, y0):
    return np.minimum(capsule(x, y, z, (-0.985, y0, 1.170), (-0.925, y0 + 0.30, 1.198), 0.007),
                      capsule(x, y, z, (-0.940, y0 + 0.02, 1.188), (-0.900, y0 + 0.56, 1.196), 0.0055))


def rear_wiper(x, y, z):
    return np.minimum(capsule(x, y, z, (2.008, -0.05, 1.262), (1.970, 0.28, 1.266), 0.008),
                      box(x, y, z, (1.990, -0.05, 1.252), (0.012, 0.030, 0.016), 0.008))


# ---------- cabin ----------

def seat(x, y, z, cx, cy, w):
    base = box(x, y, z, (cx, cy, 0.640), (0.255, w, 0.075), 0.055)
    u, v = rot(x - (cx + 0.235), z - 0.66, -14)
    back = box(u, y - cy, v, (0, 0, 0.315), (0.062, w - 0.012, 0.330), 0.055)
    wings = box(u, np.abs(y - cy), v, (-0.045, w - 0.038, 0.270), (0.050, 0.036, 0.230), 0.032)
    head = box(u, y - cy, v, (-0.015, 0, 0.730), (0.044, 0.125, 0.078), 0.040)
    post = np.hypot(u, np.abs(y - cy) - 0.05) - 0.007
    post = np.maximum(post, np.maximum(0.60 - v, v - 0.70))
    sides = box(x, np.abs(y - cy), z, (cx, w - 0.040, 0.700), (0.210, 0.038, 0.040), 0.034)
    seat_ = rmin(rmin(base, back, 0.03), rmin(wings, sides, 0.03), 0.02)
    channel = np.abs(np.abs(y - cy) - w * 0.42) - 0.004
    seat_ = np.maximum(seat_, -np.maximum(channel, -(seat_ + 0.010)))
    return np.minimum(seat_, np.minimum(head, post))


def front_seats(x, y, z):
    return seat(x, np.abs(y), z, -0.02, 0.365, 0.245)


def rear_bench(x, y, z):
    base = box(x, y, z, (0.86, 0, 0.660), (0.245, 0.620, 0.078), 0.055)
    u, v = rot(x - 1.10, z - 0.68, -16)
    back = box(u, y, v, (0, 0, 0.300), (0.065, 0.610, 0.315), 0.055)
    d = rmin(base, back, 0.03)
    for g in (0.21,):
        d = np.maximum(d, -np.maximum(np.abs(np.abs(y) - g) - 0.004, -(d + 0.012)))
    heads = np.minimum(box(u, np.abs(y), v, (0, 0.40, 0.670), (0.040, 0.115, 0.062), 0.036),
                       box(u, y, v, (0, 0, 0.660), (0.040, 0.100, 0.052), 0.036))
    return np.minimum(d, heads)


def dash(x, y, z):
    top = box(x, y, z, (-0.80, 0, 0.985), (0.205, 0.690, 0.075), 0.050)
    low = box(x, y, z, (-0.86, 0, 0.840), (0.150, 0.670, 0.120), 0.060)
    d = rmin(top, low, 0.03)
    console = box(x, y, z, (-0.27, 0, 0.640), (0.440, 0.095, 0.120), 0.035)
    slot = np.maximum(np.abs(z - 0.945) - 0.012, np.maximum(x + 0.66, -(x + 0.625)))
    d = np.maximum(d, -np.maximum(slot, np.abs(y) - 0.60))
    return rmin(d, console, 0.05)


def cabin_floor(x, y, z):
    return np.maximum(box(x, y, z, (0.50, 0, 0.475), (1.46, 0.745, 0.055), 0.02), -wells(x, y, z) + 0.005)


def steering(x, y, z):
    """Right-hand drive."""
    u, v = rot(x + 0.505, z - 0.965, 24)
    rho = np.hypot(y - 0.365, v)
    ring = np.hypot(rho - 0.178, u) - 0.0145
    hub = box(u, y - 0.365, v, (0.004, 0, 0), (0.022, 0.062, 0.050), 0.02)
    spokes = np.minimum(box(u, np.abs(y - 0.365), v, (0, 0.115, -0.004), (0.009, 0.065, 0.016), 0.008),
                        box(u, y - 0.365, v, (0, 0, -0.110), (0.009, 0.018, 0.065), 0.008))
    col = capsule(x, y, z, (-0.515, 0.365, 0.960), (-0.680, 0.365, 0.890), 0.030)
    return np.minimum(rmin(rmin(ring, spokes, 0.012), hub, 0.015), col)


def mudflaps(x, y, z):
    """Flaps behind each wheel."""
    ay = np.abs(y)
    d = 9.0
    for x0, foot in ((-0.915, 0.215), (1.752, 0.225)):
        u = x - x0 - 0.10 * (0.36 - z)
        d = np.minimum(d, rmax(np.abs(u) - 0.0045, np.maximum(np.abs(ay - 0.775) - 0.100 + 0.35 * np.maximum(0, 0.26 - z), np.maximum(foot - z, z - 0.42)), 0.003))
    return d


# ---------- drivetrain, simplified. Positions are schematic. ----------

def engine(x, y, z):
    block = box(x, y, z, (-1.42, -0.06, 0.640), (0.170, 0.255, 0.150), 0.022)
    head = box(x, y, z, (-1.42, -0.06, 0.850), (0.145, 0.250, 0.062), 0.020)
    d = rmin(block, head, 0.012)
    for i in range(4):
        cy = -0.24 + i * 0.12
        pipe = np.minimum(capsule(x, y, z, (-1.56, cy, 0.840), (-1.72, cy * 0.8, 0.790), 0.024),
                          capsule(x, y, z, (-1.72, cy * 0.8, 0.790), (-1.74, cy * 0.7, 0.640), 0.024))
        d = np.minimum(d, pipe)
        d = np.minimum(d, box(x, y, z, (-1.42, cy, 0.918), (0.035, 0.030, 0.014), 0.008))
    pulley = np.maximum(np.hypot(x + 1.42, z - 0.600) - 0.085, np.abs(y + 0.345) - 0.018)
    gearbox = rmin(capsule(x, y, z, (-1.38, 0.24, 0.560), (-1.36, 0.42, 0.540), 0.120),
                   box(x, y, z, (-1.30, 0.32, 0.480), (0.150, 0.110, 0.075), 0.03), 0.03)
    shafts = capsule(x, y, z, (AXLE_F, -0.66, HUB_Z), (AXLE_F, 0.66, HUB_Z), 0.018)
    return np.minimum(np.minimum(rmin(d, gearbox, 0.02), pulley), shafts)


def motor(x, y, z):
    can = np.maximum(np.hypot(x + 1.30, z - 0.760) - 0.105, np.abs(y - 0.385) - 0.095)
    fins = 0.006 * np.cos(np.arctan2(z - 0.760, x + 1.30) * 22)
    return np.maximum(can - fins, np.abs(y - 0.385) - 0.095)


def battery(x, y, z):
    case = box(x, y, z, (0.86, 0, 0.500), (0.250, 0.500, 0.085), 0.022)
    ribs = np.maximum(np.abs(np.mod(y + 0.05, 0.10) - 0.05) - 0.012, -(case + 0.010))
    return np.maximum(case, -ribs)


def cable(x, y, z):
    pts = [(-1.25, 0.42, 0.66), (-1.00, 0.30, 0.42), (-0.40, 0.12, 0.40), (0.35, 0.10, 0.41), (0.64, 0.10, 0.47)]
    d = 1e9
    for a, b in zip(pts, pts[1:]):
        d = np.minimum(d, capsule(x, y, z, a, b, 0.014))
    return d


# ---------- wheels: axle along y, outer face towards +y ----------

def _ring2(rho, y, rc, hr, yc, hy, r):
    return box2(rho, y, (rc, yc), (hr, hy), r)


def tyre(x, y, z, rim):
    rho, ang = np.hypot(x, z), np.arctan2(z, x)
    mid, half = (rim + 0.010 + WHEEL_R) / 2, (WHEEL_R - rim - 0.010) / 2
    d = _ring2(rho, y, mid, half, 0, 0.112 - 0.006 * smoothstep(mid, WHEEL_R, rho), 0.034)
    grooves = 1e9
    for gy in (-0.045, 0.0, 0.045):
        grooves = np.minimum(grooves, np.abs(y - gy) - 0.0045)
    lugs = np.abs(np.mod(ang * 44 / (2 * np.pi) + np.sign(y) * np.abs(y) * 4.0, 1) - 0.5) / 44 * 2 * np.pi * WHEEL_R - 0.0032
    lugs = np.maximum(lugs, 0.050 - np.abs(y))
    cutters = np.maximum(np.minimum(grooves, lugs), WHEEL_R - 0.009 - rho)
    band = np.abs(rho - (rim + 0.030)) - 0.0016
    band = np.maximum(band, 0.1085 - np.abs(y))
    return np.maximum(np.maximum(d, -cutters), -band)


def _barrel(rho, y, rim):
    wall = np.maximum(np.abs(rho - (rim - 0.004)) - 0.0055, np.abs(y) - 0.100)
    lip = _ring2(rho, y, rim + 0.001, 0.011, 0.098, 0.0065, 0.005)
    back = _ring2(rho, y, rim + 0.001, 0.011, -0.098, 0.0065, 0.005)
    return np.minimum(rmin(wall, lip, 0.006), back)


def _fold(x, z, n, phase=0.0):
    """Repeat a spoke n times around the hub. Returns distance along it and across it."""
    rho, ang = np.hypot(x, z), np.arctan2(z, x) + phase
    step = 2 * np.pi / n
    a = np.mod(ang + step / 2, step) - step / 2
    return rho * np.cos(a), rho * np.sin(a)


_steel_face = Curve([(0, 0.022), (0.066, 0.022), (0.074, 0.030), (0.095, 0.036), (0.125, 0.062), (0.146, 0.088), (0.156, 0.090), (0.170, 0.080), (0.192, 0.077), (0.214, 0.060), (0.24, 0.050)], blur=0.008)


def wheel_steel17(x, y, z):
    """Black pressed steel: a deep bowl, a raised edge and twenty small holes."""
    rim, rho = 0.222, np.hypot(x, z)
    disc = np.maximum((np.abs(y - _steel_face(rho)) - 0.0042) / np.sqrt(1 + _steel_face.slope(rho) ** 2), rho - rim + 0.002)
    u, v = _fold(x, z, 20)
    disc = cut(disc, np.hypot(u - 0.180, v) - 0.0128, 0.003)
    hub = _ring2(rho, y, 0, 0.035, 0.030, 0.012, 0.004)
    a, b = _fold(x, z, 5, np.pi / 2 + np.pi)
    lobes = np.maximum(np.hypot(np.maximum(a - 0.045, 0), b) - 0.026, np.abs(y - 0.026) - 0.006)
    p, q = np.abs(a - 0.062), np.abs(b)
    nuts = np.maximum(np.maximum(p, p * 0.5 + q * 0.866) - 0.0115, np.abs(y - 0.034) - 0.016)
    return np.minimum(rmin(_barrel(rho, y, rim), disc, 0.006), np.minimum(rmin(hub, np.minimum(disc, lobes), 0.004), rmax(nuts, np.hypot(a - 0.062, b) - 0.0125, 0.003)))


def _alloy(x, y, z, rim, spokes, dish=0.020, hub_r=0.048, bevel=0.011):
    rho = np.hypot(x, z)
    face = 0.090 - dish * np.exp(-((rho - 0.03) / 0.10) ** 2)
    slab = np.maximum(np.abs(y - face + 0.020) - 0.022, rho - rim + 0.001)
    d = rmax(slab, spokes, 0.003)
    # broad bevels down both sides of each spoke
    d = np.maximum(d, (spokes + bevel + y - face - 0.002) * 0.7071)
    d = rmin(d, _ring2(rho, y, 0, hub_r, face - 0.018, 0.020, 0.010), 0.012)
    u, v = _fold(x, z, 5, np.pi / 2 + np.pi / 5)
    d = np.maximum(d, -np.maximum(np.hypot(u - 0.056, v) - 0.0095, 0.066 - y))
    d = np.maximum(d, -np.maximum(np.abs(rho - 0.031) - 0.0012, 0.070 - y))
    return rmin(_barrel(rho, y, rim), d, 0.010)


def _arm(u, v, a, b, ra, rb):
    """Tapered straight arm from a to b, mirrored about the spoke's centre line."""
    av = np.abs(v)
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = np.clip(((u - a[0]) * dx + (av - a[1]) * dy) / (dx * dx + dy * dy), 0, 1)
    return np.hypot(u - a[0] - t * dx, av - a[1] - t * dy) - (ra + (rb - ra) * t)


_window17 = table(sym([(0.060, 0.250), (0.053, 0.210), (0.046, 0.122), (0.014, 0.080)]), 0.004, 0.001)
_notch17 = table(sym([(0.062, 0.250), (0.005, 0.153)]), 0.003, 0.001)


def wheel_alloy17(x, y, z):
    """Five broad spokes, each split at its tip by a small notch, with a fine groove down the middle."""
    rim, rho = 0.222, np.hypot(x, z)
    u, v = _fold(x, z, 5, np.pi / 2)
    a, b = _fold(x, z, 5, np.pi / 2 + np.pi / 5)
    d = np.maximum(-_window17(b, a), -_notch17(v, u))
    face = 0.090 - 0.018 * smoothstep(0.15, 0.03, rho)
    s = np.maximum(np.maximum(np.abs(y - face + 0.021) - 0.021, rho - rim + 0.006), d - 0.007)
    s = np.maximum(s, (d + y - face) * 0.7071)
    groove = 0.0040 * smoothstep(0.0036, 0.0018, np.abs(v)) * smoothstep(0.036, 0.040, u)
    s = np.maximum(s, y - face + groove)
    s = rmin(s, _ring2(rho, y, 0, 0.030, face - 0.016, 0.018, 0.003), 0.003)
    s = np.maximum(s, -np.maximum(np.hypot(a - 0.054, b) - 0.0118, face - 0.018 - y))
    return np.minimum(_barrel(rho, y, rim), s)


_window18 = table(sym([(0.034, 0.207), (0.047, 0.128), (0.018, 0.080)]), 0.004, 0.001)
_notch18 = table(sym([(0.109, 0.250), (0.006, 0.155)]), 0.003, 0.001)


def _face18(x, z):
    """Seen straight on: five spokes that fork, and join again in a thin band outside each window. Negative on the metal."""
    u, v = _fold(x, z, 5, np.pi / 2)
    a, b = _fold(x, z, 5, np.pi / 2 + np.pi / 5)
    return np.maximum(-_window18(b, a), -_notch18(v, u)), u, v, a, b


def _dish18(rho):
    return 0.088 - 0.020 * smoothstep(0.16, 0.03, rho)


def wheel_alloy18(x, y, z):
    """Five flat, broad spokes. Each one forks, and the arms of neighbours frame a house-shaped window."""
    rim, rho = 0.236, np.hypot(x, z)
    d, u, v, a, b = _face18(x, z)
    face = _dish18(rho)
    slab = np.maximum(np.abs(y - face + 0.021) - 0.021, rho - rim + 0.010)
    s = np.maximum(slab, d - 0.008)
    # the metal slopes away towards each opening
    s = np.maximum(s, (d + y - face) * 0.7071)
    # a shallow channel runs out along the middle of each spoke
    trough = 0.0045 * smoothstep(0.0100, 0.0065, np.abs(v)) * smoothstep(0.044, 0.050, u) * smoothstep(0.156, 0.150, u)
    s = np.maximum(s, y - face + trough)
    s = rmin(s, _ring2(rho, y, 0, 0.034, face - 0.016, 0.019, 0.003), 0.003)
    s = np.maximum(s, -np.maximum(np.hypot(a - 0.054, b) - 0.0118, face - 0.018 - y))
    return np.minimum(_barrel(rho, y, rim), s)


def wheel_facets18(x, y, z):
    """The hybrid's wheel is the same casting, with the outer faces cut bright."""
    rho = np.hypot(x, z)
    d, u, v, _, _ = _face18(x, z)
    face = _dish18(rho)
    flat = np.maximum(np.maximum(d + 0.0008, rho - 0.2255), 0.150 - 0.51 * np.abs(v) - u)
    return np.maximum(flat, np.maximum(y - face - 0.0010, face - 0.004 - y))


def brake(x, y, z):
    rho = np.hypot(x, z)
    disc = _ring2(rho, y, 0.108, 0.048, 0.010, 0.012, 0.003)
    vent = np.maximum(np.abs(y - 0.010) - 0.0035, 0.12 - rho)
    hat = _ring2(rho, y, 0, 0.066, 0.022, 0.022, 0.006)
    return np.minimum(np.maximum(disc, -vent), hat)


def caliper(x, y, z):
    ang = np.arctan2(z, x)
    d = _ring2(np.hypot(x, z), y, 0.143, 0.034, 0.012, 0.038, 0.012)
    return rmax(d, np.abs(ang) * 0.14 - 0.062, 0.01)


# ---------- panels cut out of the skin ----------
# Each gives an outline: negative inside the panel.

def _less(area, *cutters):
    for c in cutters:
        area = np.maximum(area, -c)
    return area


def paint_area(x, y, z):
    d = np.full(np.broadcast(x, y, z).shape, -1.0)
    d = _less(d, wells(x, y, z))
    for cutter in (clad_region, glasshouse, windscreen, gate, sunroof, lamp_band, under_band, frame_out, vent,
                   tail_lamp_zone, tail_panel, cowl, spoiler_zone):
        d = _less(d, cutter(x, y, z) - GAP)
    return d


def body_area(x, y, z):
    return _less(np.maximum(paint_area(x, y, z), -roof_zone(x, y, z)), bonnet(x, y, z) - GAP / 2)


def bonnet_area(x, y, z):
    return np.maximum(np.maximum(paint_area(x, y, z), -roof_zone(x, y, z)), bonnet(x, y, z) + GAP / 2)


def cowl_area(x, y, z):
    return _less(cowl(x, y, z) + 0.002, windscreen(x, y, z) - 0.006)


def roof_area(x, y, z):
    return np.maximum(paint_area(x, y, z), roof_zone(x, y, z) + 0.0004)


def frame_area(x, y, z):
    return _less(glasshouse(x, y, z) - 0.010, side_windows(x, y, z) - 0.001)


def side_glass_area(x, y, z):
    return np.maximum(side_windows(x, y, z) - 0.006, 0.35 - np.abs(y))


def front_glass_area(x, y, z):
    return windscreen(x, y, z) - 0.008


def rear_glass_area(x, y, z):
    return rear_glass(x, y, z) - 0.006


def sunroof_front_area(x, y, z):
    return sunroof(x, y, z, -0.02, 0.545) + 0.003


def sunroof_rear_area(x, y, z):
    return sunroof(x, y, z, 0.555, 1.12) + 0.003


def _rear_surround(x, y, z):
    foot = 1.206 + 0.24 * np.maximum(0, np.abs(y) - 0.46)
    return np.maximum(np.maximum(np.abs(y) - 0.700, foot - z), 1.5 - x)


def gate_area(x, y, z):
    return _less(gate(x, y, z) + GAP, _rear_surround(x, y, z) - 0.001, tail_panel(x, y, z) - 0.001)


def gate_inner_area(x, y, z):
    return _less(gate(x, y, z) + 0.006, rear_glass(x, y, z) - 0.004)


def gate_rim_area(x, y, z):
    return _less(np.maximum(_rear_surround(x, y, z) - 0.008, gate(x, y, z) + GAP), rear_glass(x, y, z) - 0.001)


def _recess_area(x, y, z):
    return np.maximum(_recess(y, z), 1.85 - x)


def gate_band_area(x, y, z):
    return _less(np.maximum(tail_panel(x, y, z) + 0.0005, gate(x, y, z) + GAP), _recess_area(x, y, z))


def gate_recess_area(x, y, z):
    return _recess_area(x, y, z) - 0.008


_drl = table([(0.452, 0.9235), (0.785, 0.9260), (0.776, 0.9140), (0.724, 0.9140), (0.721, 0.9110), (0.548, 0.9080), (0.522, 0.8890), (0.472, 0.8890)], 0.002, 0.001)


def drl_area(x, y, z):
    """The eyebrow light: a thin line that thickens beside the grille."""
    return np.maximum(_drl(np.abs(y), z), x + 1.800)


def lamp_trim_area(x, y, z):
    """The bright ledge between the eyebrow and the light units, and three short dashes at the corner."""
    ay = np.abs(y)
    ledge = np.maximum(np.maximum(z - 0.886, 0.8755 - z), np.maximum(0.452 - ay, ay - 0.790))
    dash = np.minimum(np.minimum(np.abs(z - 0.888), np.abs(z - 0.872)), np.abs(z - 0.856)) - 0.0032
    dash = np.maximum(dash, np.maximum(0.800 - ay, x + 1.775 + 0.5 * (0.888 - z)))
    return np.minimum(ledge, dash)


def cells_area(x, y, z):
    ay = np.abs(y)
    return np.maximum(_modules(ay, z), x + 1.86)


def lamp_cover_area(x, y, z):
    """Clear cover over each headlamp."""
    return np.maximum(lamp_band(x, y, z) + 0.001, 0.442 - 0.30 * np.maximum(0, 0.905 - z) - np.abs(y))


def name_front_area(x, y, z):
    return np.maximum(_word(-y, z, 0.906, 0.730, 0.040, 0.074, 0.0085), x + 1.9)


def name_rear_area(x, y, z):
    return np.maximum(_word(y, z, 0.8335, 0.405, 0.031, 0.046, 0.0064), 1.9 - x)


def under_area(x, y, z):
    d = _less(under_band(x, y, z) - 0.008, lamp_band(x, y, z) - 0.012)
    return _less(d, frame_out(x, y, z) + 0.004)


def fog_area(x, y, z):
    return np.maximum(box2(np.abs(y), z, (0.742, 0.410), (0.028, 0.024), 0.004), x + 1.6)


def fog_back_area(x, y, z):
    return fog_pocket(x, y, z) - 0.004


def light_bar_area(x, y, z):
    ay = np.abs(y)
    top, low = 1.1455, 1.1335 - 0.0045 * (ay < 0.135)
    d = np.maximum(np.maximum(z - top, low - z), np.maximum(0.062 - ay, ay - 0.553))
    hook = np.maximum(np.maximum(z - top, 1.116 - z), np.maximum(0.538 + 0.4 * (1.128 - z) - ay, ay - 0.553))
    return np.maximum(np.minimum(d, hook), 1.9 - x)


def tail_housing_area(x, y, z):
    return tail_lamp_zone(x, y, z) - 0.008


_hook_top = table([(0.592, 1.137), (0.768, 1.080), (0.768, 1.066), (0.715, 1.066), (0.692, 1.083), (0.616, 1.110), (0.612, 1.098), (0.592, 1.102)], 0.0015, 0.001)
_hook_low = table([(0.594, 0.936), (0.772, 0.988), (0.772, 1.001), (0.715, 1.001), (0.692, 0.985), (0.619, 0.962), (0.614, 0.973), (0.594, 0.971)], 0.0015, 0.001)
_heart = table([(0.688, 1.0335), (0.704, 1.055), (0.768, 1.055), (0.768, 1.012), (0.704, 1.012)], 0.002, 0.001)


def tail_lamp_area(x, y, z):
    """Two red hooks that close in towards the side, with a six-sided block between them."""
    ay = np.abs(y)
    return np.maximum(np.minimum(np.minimum(_hook_top(ay, z), _hook_low(ay, z)), _heart(ay, z)), 1.80 - x)


_whites = table([(0.594, 1.053), (0.674, 1.053), (0.684, 1.037), (0.594, 1.037)], 0.0015, 0.001)


def tail_white_area(x, y, z):
    """Two arrow-ended blocks inside the red, three dashes along the side, and the lights by the number plate."""
    ay = np.abs(y)
    arrows = np.maximum(np.minimum(_whites(ay, z), _whites(ay, 2.067 - z)), 1.90 - x)
    d = 9.0
    for zc, a in ((1.0460, 1.730), (1.0300, 1.755), (1.0140, 1.790)):
        d = np.minimum(d, np.maximum(np.abs(z - zc) - 0.0032, np.maximum(a - 1.5 * (z - zc) - x, x - 1.895)))
    d = np.maximum(d, 0.70 - ay)
    line = np.maximum(np.abs(z - 1.1160) - 0.0036 - 0.0025 * (ay < 0.135), np.maximum(0.062 - ay, ay - 0.530 + 1.2 * (z - 1.116)))
    lamps = np.maximum(np.abs(z - 1.0765) - 0.0062, np.abs(ay - 0.400) - 0.046 + 1.1 * (z - 1.0765))
    return np.minimum(np.minimum(arrows, d), np.maximum(np.minimum(line, lamps), 1.90 - x))


def reflector_area(x, y, z):
    return np.maximum(box2(np.abs(y), z, (0.497, 0.421), (0.046, 0.0145), 0.002), 1.9 - x)


def badge_area(x, y, z):
    return np.maximum(_badge(x, z), 0.5 - np.abs(y))


def cup_area(x, y, z):
    return np.maximum(np.hypot((x - 0.008) / 1.35, z - 0.945) - 0.036, 0.5 - np.abs(y))


_grip = table([(0.998, 1.345), (1.040, 1.345), (1.050, 1.236), (0.974, 1.207)], 0.004, 0.002)
_pocket = table([(0.996, 1.347), (1.050, 1.347), (1.112, 1.252), (1.108, 1.244), (0.970, 1.203)], 0.004, 0.002)


def door_grips(x, y, z):
    """Hidden rear door handles, up by the quarter window: a flat pull beside a dark pocket."""
    pull = np.maximum(_grip(x, z), np.maximum(skin(x, y, z) - 0.001, -(skin(x, y, z) + 0.012)))
    return np.maximum(pull, 0.4 - np.abs(y))


def grip_pocket_area(x, y, z):
    return np.maximum(_pocket(x, z), 0.4 - np.abs(y))


def gate_dip(x, y, z):
    """How deep the number plate's recess is: most under its brow."""
    return -(0.016 + 0.034 * smoothstep(0.930, 1.050, z)) * smoothstep(0.003, -0.012, _recess(y, z)) - 0.002


def tail_facets(x, y, z):
    """The lamp's upper and lower thirds fold inwards."""
    c, h = 1.026, np.interp(x, [1.68, 1.90, 2.02], [0.045, 0.042, 0.085])
    return -0.003 - 0.35 * np.clip(np.abs(z - c) - h, 0, 0.05) * smoothstep(1.67, 1.76, x)


# ---------- panel seams: thin dark ribbons laid on the skin ----------
# view: which way the line is projected on to the body. 'side' lines are drawn on both sides.

SEAMS = [
    ('side', [(-0.790, 1.121), (-0.830, 1.084), (-0.868, 1.046), (-0.890, 1.012), (-0.896, 0.980), (-0.896, 0.655), (-0.867, 0.600), (-0.853, 0.420), (-0.850, 0.355)], 'both'),
    ('side', [(0.203, 1.140), (0.181, 1.000), (0.171, 0.850), (0.165, 0.650), (0.165, 0.500), (0.172, 0.365)], 'both'),
    ('side', [(1.136, 1.240), (1.160, 1.195), (1.182, 1.150), (1.196, 1.105), (1.200, 1.050), (1.198, 0.850), (1.186, 0.805), (1.165, 0.745)], 'both'),
    ('side', [(1.292, 0.912), (1.488, 0.917), (1.507, 0.925), (1.516, 0.944), (1.516, 1.020), (1.507, 1.042), (1.488, 1.050), (1.292, 1.043),
              (1.271, 1.035), (1.263, 1.014), (1.263, 0.942), (1.272, 0.920), (1.292, 0.912)], 'right'),
    ('side', [(1.412, 1.322), (1.560, 1.325), (1.720, 1.328)], 'both', 0.0024),
    ('side', [(-1.733, 0.893), (-1.700, 0.855), (-1.655, 0.800)], 'both'),
]


def seam(view, points, side, width=0.0062, lift=0.0008):
    """A flat ribbon following the body. Returns vertices and quads."""
    pts = np.array(points, float)
    seg = np.linalg.norm(np.diff(pts, axis=0), axis=1)
    at = np.concatenate([[0], np.cumsum(seg)])
    n = max(3, int(at[-1] / 0.018))
    t = np.linspace(0, at[-1], n)
    a, b = np.interp(t, at, pts[:, 0]), np.interp(t, at, pts[:, 1])
    lo, hi = np.full(n, 0.30 if view == 'side' else 0.80), np.full(n, 1.05 if view == 'side' else 1.40)
    place = (lambda m: (a, m, b)) if view == 'side' else (lambda m: (a, b, m))
    for _ in range(30):
        mid = (lo + hi) / 2
        inside = skin(*place(mid)) < 0
        lo, hi = np.where(inside, mid, lo), np.where(inside, hi, mid)
    p = np.stack(place((lo + hi) / 2), axis=1)
    e = 0.002
    g = np.stack([skin(p[:, 0] + e * i, p[:, 1] + e * j, p[:, 2] + e * k) - skin(p[:, 0] - e * i, p[:, 1] - e * j, p[:, 2] - e * k)
                  for i, j, k in ((1, 0, 0), (0, 1, 0), (0, 0, 1))], axis=1)
    g /= np.linalg.norm(g, axis=1, keepdims=True)
    run = np.gradient(p, axis=0)
    across = np.cross(g, run)
    across /= np.linalg.norm(across, axis=1, keepdims=True) + 1e-9
    left, right = p + across * width / 2 + g * lift, p - across * width / 2 + g * lift
    v = np.concatenate([left, right])
    i = np.arange(n - 1)
    q = np.stack([i, i + n, i + n + 1, i + 1], axis=1)
    if side == 'both':
        v = np.concatenate([v, v * [1, -1, 1]])
        q = np.concatenate([q, q[:, ::-1] + 2 * n])
    elif side == 'left':
        v, q = v * [1, -1, 1], q[:, ::-1]
    return v, q


def seams():
    vs, qs, base = [], [], 0
    for s in SEAMS:
        v, q = seam(*s)
        vs.append(v)
        qs.append(q + base)
        base += len(v)
    return np.concatenate(vs), np.concatenate(qs)
