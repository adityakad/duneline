"""The car, as shapes: an unofficial likeness of the 2026 Renault Duster sold in India.

Modelled from scratch. Proportions were measured from press photos and the published
dimensions (4.34 m long, 1.81 m wide, 2.66 m wheelbase). The maker's logo is left off on purpose.

Metres. x runs front (-) to back (+), +y is the car's right, z is up, the ground is z = 0.
"""
import numpy as np
from sdf import (Curve, Table2D, box, box2, capsule, cut, fillet, polygon, rmax, rmin, rot, smoothstep)

AXLE_F, AXLE_R, WHEEL_Y, WHEEL_R = -1.3285, 1.3285, 0.785, 0.350
HUB_Z = WHEEL_R


def table(points, radii, step=0.004):
    p = fillet(points, radii)
    lo, hi = p.min(0) - 0.6, p.max(0) + 0.6
    return Table2D(lambda u, v: polygon(u, v, p), lo[0], hi[0], lo[1], hi[1], step)


def sym(points):
    """Mirror a half outline (y >= 0, top to bottom) into a closed one."""
    return points + [(-a, b) for a, b in reversed(points)]


# ---------- the outer skin ----------

SIDE = fillet(
    [(-2.00, 0.262), (-2.10, 0.335), (-2.145, 0.45), (-2.150, 0.70), (-2.108, 0.800), (-2.100, 0.930),
     (-2.055, 0.990), (-1.774, 1.078), (-1.417, 1.124), (-0.945, 1.166), (-0.395, 1.512), (-0.150, 1.592),
     (0.400, 1.632), (1.000, 1.624), (1.500, 1.594), (1.710, 1.560), (1.985, 1.236), (2.062, 1.180),
     (2.090, 0.950), (2.098, 0.672), (2.150, 0.640), (2.160, 0.470), (2.090, 0.365), (1.800, 0.300)],
    [0.04, 0.08, 0.10, 0.05, 0.03, 0.03, 0.05, 0.5, 0.8, 0.05, 0.30, 0.5, 1.2, 1.5, 1.0, 0.03, 0.05, 0.04,
     0.2, 0.012, 0.03, 0.06, 0.06, 0.05])
_side = Table2D(lambda u, v: polygon(u, v, SIDE), -2.7, 2.7, -0.2, 2.1, 0.0025)

_width = Curve([(0.0, 0.78), (0.30, 0.800), (0.42, 0.842), (0.60, 0.861), (0.80, 0.869), (0.95, 0.867),
                (1.02, 0.856), (1.08, 0.829), (1.14, 0.800), (1.54, 0.640), (1.64, 0.585), (1.80, 0.52)],
               blur=0.020)


def half_width(x, z):
    w = _width(z)
    # hips over the wheels, starting along a slanted line in the doors
    rear = smoothstep(0.52, 0.80, x + 0.55 * (z - 0.80)) * smoothstep(2.08, 1.80, x)
    front = smoothstep(-0.70, -0.96, x - 0.25 * (z - 0.80))
    band = smoothstep(1.130, 1.045, z) * smoothstep(0.36, 0.62, z)
    w = w + (0.030 * rear + 0.024 * front) * band
    # a shallow facet low on the doors
    door = smoothstep(-0.88, -0.74, x) * smoothstep(0.92, 0.70, x)
    w = w - door * 0.013 * smoothstep(0.80, 0.66, z) * smoothstep(0.42, 0.52, z)
    up = smoothstep(1.05, 1.25, z)
    return w - up * 0.040 * (np.abs(x - 0.45) / 1.35) ** 2.2


def flank(x, ay, z):
    """The sides alone, with the nose and tail corners cut off at an angle."""
    side = (ay - half_width(x, z)) / np.sqrt(1 + _width.slope(z) ** 2)
    low = smoothstep(1.16, 1.02, z)
    nose = -(x + 1.900) * 0.637 + (ay - 0.868) * 0.771 - (1 - low) * 0.3
    tail = (x - 1.880) * 0.490 + (ay - 0.868) * 0.872 - (1 - low) * 0.3
    return rmax(rmax(side, nose, 0.045), tail, 0.050)


def _bonnet_relief(x, ay):
    """Height added to the bonnet: a broad raised panel, with two tapered scoops let into it."""
    on = smoothstep(-1.80, -1.66, x) * smoothstep(-1.00, -1.10, x)
    edge = 0.415 + 0.150 * (x + 1.80)
    plateau = smoothstep(edge + 0.022, edge - 0.022, ay)
    line = 0.185 + 0.085 * (x + 1.60)
    # each scoop is steep on its outer side and climbs back slowly towards the middle
    across = smoothstep(line + 0.014, line - 0.010, ay) * smoothstep(line - 0.105, line - 0.012, ay)
    along = smoothstep(-1.62, -1.50, x) * smoothstep(-1.08, -1.24, x)
    return on * plateau * 0.011 - across * along * 0.020


def skin(x, y, z):
    ay = np.abs(y)
    t = ay / 0.9
    front, back = smoothstep(0.30, -0.45, x), smoothstep(0.95, 1.65, x)
    high = smoothstep(1.05, 1.22, z)
    xe = x - (0.045 + 0.075 * high) * t ** 2.4 * front + (0.040 + 0.030 * high) * t ** 2.4 * back
    ze = z + smoothstep(0.86, 1.0, z) * 0.040 * t ** 2.2
    ze = ze - _bonnet_relief(x, ay)
    side = flank(x, ay, z)
    r = 0.030 + 0.018 * smoothstep(-1.75, -2.0, x) * smoothstep(0.95, 1.05, z) + 0.012 * high
    return rmax(_side(xe, ze), side, r)


# ---------- regions, seen straight on ----------

_dlo = table([(1.285, 1.536), (0.215, 1.549), (-0.144, 1.510), (-0.375, 1.402), (-0.600, 1.244), (-0.800, 1.106),
              (0.160, 1.118), (0.850, 1.142), (1.060, 1.205), (1.405, 1.322)],
             [0.05, 0.6, 0.25, 0.4, 0.6, 0.012, 0.5, 0.25, 0.10, 0.03])
_win_f = table([(0.150, 1.512), (-0.135, 1.480), (-0.365, 1.370), (-0.600, 1.200), (-0.672, 1.136), (0.118, 1.148)],
               [0.03, 0.2, 0.4, 0.5, 0.02, 0.025])
_win_r = table([(0.335, 1.518), (0.868, 1.513), (0.938, 1.232), (0.835, 1.176), (0.318, 1.152)],
               [0.03, 0.03, 0.05, 0.08, 0.03])
_win_q = table([(1.262, 1.508), (1.052, 1.510), (1.098, 1.262), (1.368, 1.348)], [0.03, 0.02, 0.03, 0.03])
_screen = table(sym([(0.590, 1.540), (0.725, 1.165)]), 0.05)
_rear_glass = table(sym([(0.500, 1.505), (0.585, 1.252)]), 0.045)
_gate = table(sym([(0.560, 1.90), (0.560, 1.560), (0.655, 1.215), (0.668, 1.140), (0.655, 0.676)]),
              [0, 0.05, 0.04, 0.03, 0.03, 0.03, 0.03, 0.04, 0.05, 0])
_roof_zone = table([(-0.965, 1.130), (0.90, 1.130), (1.235, 1.549), (1.70, 1.512), (1.90, 1.40), (1.95, 1.95), (-0.965, 1.95)], 0)
_arch = {}
for _name, _ax, _s in (('f', AXLE_F, -1), ('r', AXLE_R, 1)):
    _outer = [(0.490, 0.10), (0.490, 0.360), (0.450, 0.590), (0.330, 0.775), (0.175, 0.852), (-0.165, 0.852),
              (-0.320, 0.782), (-0.445, 0.600), (-0.500, 0.360), (-0.500, 0.10)]
    _inner = [(0.372, 0.00), (0.372, 0.480), (0.290, 0.655), (0.175, 0.745), (-0.150, 0.745), (-0.275, 0.660),
              (-0.365, 0.480), (-0.365, 0.00)]
    _arch[_name] = (table([(_ax + _s * a, b) for a, b in _outer][::_s], 0.06),
                    table([(_ax + _s * a, b) for a, b in _inner][::_s], 0.07))
_frame_out = table(sym([(0.585, 0.766), (0.690, 0.430), (0.690, 0.358), (0.636, 0.288)]), 0.02)
_frame_in = table(sym([(0.518, 0.690), (0.600, 0.468), (0.600, 0.402), (0.572, 0.362)]), 0.02)
_slot_c = table([(-0.120, 0.748), (0.120, 0.748), (0.150, 0.712), (-0.150, 0.712)], 0.006, 0.002)
_slot_s = table([(0.190, 0.748), (0.445, 0.748), (0.475, 0.712), (0.215, 0.712)], 0.006, 0.002)
_under = table(sym([(0.690, 0.832), (0.640, 0.600)]), 0.01)
_vent = table([(0.706, 0.722), (0.788, 0.734), (0.778, 0.620), (0.730, 0.556), (0.690, 0.558)], 0.012, 0.002)
_tail_panel = table(sym([(0.700, 1.136), (0.700, 0.985), (0.530, 0.978), (0.455, 0.896)]), 0.012)
_recess = table(sym([(0.535, 1.068), (0.590, 1.030), (0.505, 1.000), (0.435, 0.915)]), 0.01)
_ring = table(sym([(0.240, 0.584), (0.320, 0.626), (0.635, 0.626), (0.715, 0.540), (0.650, 0.432)]), 0.012)
_fin_line = fillet([(1.600, 1.590), (1.848, 1.552), (1.846, 1.505), (1.858, 1.440), (1.912, 1.350), (1.990, 1.246), (1.972, 1.226),
              (1.918, 1.236), (1.790, 1.385), (1.690, 1.505)],
                   [0.01, 0.01, 0.03, 0.06, 0.10, 0.008, 0.008, 0.01, 0.10, 0.06], 24)
_badge = table([(-0.600, 0.985), (-0.893, 0.985), (-0.893, 0.862), (-0.700, 0.862), (-0.628, 0.895)], 0.010, 0.002)
_rail_out = table([(-0.285, 1.560), (-0.020, 1.682), (0.500, 1.700), (1.070, 1.688), (1.400, 1.560)], [0, 0.10, 1.5, 0.12, 0], 0.003)
_rail_in = table([(-0.010, 1.560), (0.085, 1.662), (0.500, 1.677), (1.000, 1.667), (1.140, 1.560)], [0, 0.04, 1.5, 0.04, 0], 0.003)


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
    return np.maximum(_rear_glass(y, z), 1.5 - x)


def sunroof(x, y, z, x0=-0.02, x1=1.12, hw=0.455):
    return np.maximum(box2(x, y, ((x0 + x1) / 2, 0), ((x1 - x0) / 2, hw), 0.05), 1.45 - z)


def _lamp_low(x):
    return np.maximum(0.814, 0.775 + (x + 1.900) * 0.82)


def lamp_band(x, y, z):
    """Headlamps and grille: one dark band that wraps round the corners to a point."""
    top = 0.957 + 0.010 * smoothstep(0.5, 0.8, np.abs(y))
    return np.maximum(np.maximum(z - top, (_lamp_low(x) - z) * 0.85), x + 1.690)


def bonnet(x, y, z):
    """The bonnet lid. Its edges are the shut lines."""
    ay = np.abs(y)
    reach = np.interp(x, [-2.03, -1.95, -1.80, -1.40, -0.96], [0.640, 0.700, 0.742, 0.768, 0.778])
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
    top = 1.136 - np.maximum(0, 2.00 - x) * 0.235
    low = 0.932 + np.maximum(0, 2.00 - x) * 0.070
    return np.maximum(np.maximum(z - top, low - z), np.maximum(1.672 - x, 0.680 - np.abs(y)))


def tail_panel(x, y, z):
    return np.maximum(_tail_panel(y, z), 1.85 - x)


def fog_pocket(x, y, z):
    return np.maximum(box2(np.abs(y), z, (0.735, 0.445), (0.040, 0.030), 0.008), x + 1.60)


def clad_region(x, y, z):
    sill = np.maximum(z - 0.450, np.abs(x) - 1.35)
    nose = np.maximum(z - 0.505, x + 1.70)
    tail = np.maximum(z - 0.662, 1.70 - x)
    return np.minimum(np.minimum(sill, arch_out(x, z)), np.minimum(nose, tail))


def roof_zone(x, y, z):
    return _roof_zone(x, z)


# ---------- the parts ----------

GAP = 0.0030
SKIN_T, LINER_T = 0.028, 0.045


def _hollow(x, y, z, depth):
    s = skin(x, y, z) + depth
    return np.maximum(np.maximum(s, 0.40 - z), np.maximum(-0.98 - x, x - 2.4))


def cladding(x, y, z):
    arch = smoothstep(0.012, -0.030, arch_out(x, z))
    grow = 0.007 + 0.016 * arch * smoothstep(1.95, 1.80, np.abs(x))
    s = np.maximum(skin(x, y, z) - grow, -_hollow(x, y, z, SKIN_T))
    s = np.maximum(s, -wells(x, y, z))
    s = rmax(s, clad_region(x, y, z) + GAP, 0.008)
    s = cut(s, fog_pocket(x, y, z) - 0.001)
    s = cut(s, np.maximum(np.maximum(_ring(y, z), 2.0 - x), -(skin(x, y, z) + 0.012)) - 0.001)
    return cut(s, frame_out(x, y, z) - 0.002)


def well_liner(x, y, z):
    """Dark cups behind the wheels, so you can't see into the body."""
    w = np.maximum(arch_in(x, z), 0.46 - np.abs(y))
    return np.maximum(np.maximum(w - 0.020, -w), skin(x, y, z) + 0.010)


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


def _modules(ay, z, grow=0.0):
    """Three light units side by side in each headlamp."""
    u, d = ay - 0.35 * (z - 0.868), 9.0
    for a, b in ((0.500, 0.584), (0.602, 0.682), (0.700, 0.768)):
        d = np.minimum(d, box2(u, z, ((a + b) / 2, 0.868), ((b - a) / 2 + grow, 0.026 + grow), 0.007))
    return d


def lamp_panel(x, y, z):
    """Dark backing of the band. The grille part sits deeper than the lamps, and each light unit has its own cup."""
    ay = np.abs(y)
    sink = 0.005 + 0.020 * smoothstep(0.452, 0.436, ay)
    sink = sink + 0.018 * smoothstep(0.003, -0.004, _modules(ay, z, 0.007)) * (x < -1.86)
    return rmax(_layer(x, y, z, -sink, 0.060), lamp_band(x, y, z) - 0.008, 0.001)


def grille_teeth(x, y, z):
    """Three rows of six-sided blocks behind the name."""
    ay = np.abs(y)
    d = 1e9
    for row, zc in enumerate((0.846, 0.886, 0.926)):
        u, w = np.abs(np.mod(y + (0.038 if row % 2 else 0), 0.076) - 0.038), np.abs(z - zc)
        d = np.minimum(d, np.maximum((u + 0.55 * w - 0.0350) * 0.876, w - 0.0145))
    d = np.maximum(d, np.maximum(ay - 0.434, x + 1.90))
    return rmax(_layer(x, y, z, -0.013, 0.030), d, 0.003)


LETTERS = {
    'D': [(0, 0, 0, 1), (0, 1, .78, 1), (.78, 1, 1, .76), (1, .76, 1, .24), (1, .24, .78, 0), (.78, 0, 0, 0)],
    'U': [(0, 1, 0, .22), (0, .22, .2, 0), (.2, 0, .8, 0), (.8, 0, 1, .22), (1, .22, 1, 1)],
    'S': [(1, 1, 0, 1), (0, 1, 0, .5), (0, .5, 1, .5), (1, .5, 1, 0), (1, 0, 0, 0)],
    'T': [(0, 1, 1, 1), (.5, 1, .5, 0)],
    'E': [(1, 1, 0, 1), (0, 1, 0, 0), (0, .5, .9, .5), (0, 0, 1, 0)],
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
    ring = cut(_frame_out(y, z), _frame_in(y, z), 0.006)
    ay = np.abs(y)
    ring = cut(ring, np.minimum(_slot_c(y, z), _slot_s(ay, z)), 0.004)
    ring = np.maximum(ring, x + 1.80)
    proud = 0.024 - 0.012 * smoothstep(0.42, 0.30, z)
    return rmax(_layer(x, y, z, proud, 0.040), ring + 0.001, 0.009)


def lower_grille(x, y, z):
    """Dark mesh behind the bracket."""
    ay = np.abs(y)
    back = np.maximum(_layer(x, y, z, -0.030, 0.070), np.maximum(_frame_out(y, z) + 0.012, x + 1.80))
    bars = 1e9
    for zc in (0.388, 0.424, 0.460, 0.496, 0.532):
        bars = np.minimum(bars, np.abs(z - zc) - 0.0055)
    # slim crosses tie the blades together
    u = np.abs(np.mod(y + 0.080, 0.160) - 0.080)
    ties = np.maximum(np.abs(u - 0.62 * np.abs(z - 0.460)) * 0.85 - 0.0050, np.abs(z - 0.460) - 0.072)
    lattice = np.maximum(np.minimum(bars, ties), z - 0.548)
    plate = np.maximum(0.560 - z, z - 0.700)
    face = np.maximum(np.minimum(lattice, plate), np.maximum(_frame_in(y, z) - 0.004, x + 1.80))
    return np.minimum(back, np.maximum(_layer(x, y, z, -0.006, 0.034), face))


def vents(x, y, z):
    """Upright slatted vents on the cut-off corners."""
    v = np.maximum(_vent(np.abs(y), z), x + 1.70)
    back = np.maximum(_layer(x, y, z, -0.022, 0.050), v - 0.010)
    slats = np.abs(np.mod(z - 0.556, 0.030) - 0.015) - 0.0065
    rim = cut(v - 0.006, v + 0.009)
    face = np.maximum(_layer(x, y, z, -0.003, 0.026), np.minimum(np.maximum(slats, v + 0.001), rim))
    return np.minimum(back, face)


def plate_front(x, y, z):
    return rmax(box(x, y, z, (-2.166, 0, 0.627), (0.004, 0.250, 0.056), 0.003), np.abs(y) - 0.25, 0.002)


def plate_rear(x, y, z):
    u, v = rot(x - 2.066, z - 0.985, 7)
    return box(u, y, v, (0, 0, 0), (0.004, 0.250, 0.056), 0.003)


# ---------- tail ----------

def spoiler(x, y, z):
    """Deep roof spoiler whose ends run down beside the glass, level with the body sides."""
    ay = np.abs(y)
    t = ay / 0.9
    out = flank(x, ay, z) - 0.006
    top = polygon_spoiler(x + 0.070 * t ** 2.4, z + 0.040 * t ** 2.2)
    top = rmax(top, out, 0.010)
    ends = rmax(_fin(x, z), rmax(out, 0.628 - ay + 0.10 * (1.40 - z), 0.010), 0.010)
    return rmin(top, ends, 0.014)


def stop_lamp(x, y, z):
    """High brake light in the spoiler's edge."""
    t = np.abs(y) / 0.9
    return box(x + 0.070 * t ** 2.4, y, z + 0.040 * t ** 2.2, (1.842, 0, 1.546), (0.0035, 0.150, 0.0055), 0.002)


polygon_spoiler = table([(1.590, 1.612), (1.700, 1.600), (1.842, 1.560), (1.838, 1.532), (1.715, 1.515), (1.590, 1.545)],
                        [0.01, 0.05, 0.008, 0.008, 0.04, 0.01], 0.003)


def rear_frame(x, y, z):
    """Bracket set into the rear bumper."""
    ring = cut(_ring(y, z) - 0.004, _ring(y, z) + 0.038, 0.004)
    return rmax(_layer(x, y, z, 0.020, 0.020), np.maximum(ring, 2.0 - x), 0.007)


# ---------- sides and roof ----------

def rails(x, y, z):
    ay = np.abs(y)
    prof = cut(_rail_out(x, z), _rail_in(x, z), 0.004)
    yc = 0.606 - 0.30 * np.maximum(0, z - 1.62) - 0.020 * ((x - 0.55) / 0.8) ** 2
    return rmax(prof, np.abs(ay - yc) - 0.019, 0.009)


def mirror(x, y, z):
    """Right door mirror. The left one is a reflection."""
    u, v = rot(x + 0.600, y - 0.960, -10)
    # a rounded pod that narrows towards its outer end, cut flat behind
    c = 0.066 - 0.014 * smoothstep(-0.02, 0.11, v)
    w = z - (1.180 - 0.10 * np.maximum(v, 0) ** 1.0 * 0.12)
    r = (np.abs((u - 0.010) / 0.074) ** 2.7 + np.abs(v / 0.118) ** 2.7 + np.abs(w / c) ** 2.7) ** (1 / 2.7)
    return rmax((r - 1) * 0.062, u - 0.050, 0.008)


def mirror_lower(x, y, z):
    foot = capsule(x, y, z, (-0.640, 0.800, 1.122), (-0.622, 0.905, 1.128), 0.022)
    u, v = rot(x + 0.600, y - 0.960, -10)
    base = box(u - 0.010, v, z, (0, 0, 1.128), (0.062, 0.100, 0.016), 0.014)
    return rmin(foot, base, 0.02)


def mirror_glass(x, y, z):
    u, v = rot(x + 0.600, y - 0.960, -10)
    return box(u, v, z, (0.0460, -0.004, 1.178), (0.0085, 0.092, 0.047), 0.003)


def handles(x, y, z):
    ay = np.abs(y)
    w = half_width(np.asarray(0.0), np.asarray(0.945))
    bar = box(x, ay, z, (0.008, w + 0.021, 0.945), (0.112, 0.0085, 0.0125), 0.008)
    feet = np.minimum(box(x, ay, z, (-0.090, w + 0.008, 0.945), (0.014, 0.018, 0.010), 0.006),
                      box(x, ay, z, (0.106, w + 0.008, 0.945), (0.014, 0.018, 0.010), 0.006))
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
    return np.minimum(capsule(x, y, z, (1.968, 0.0, 1.262), (1.945, 0.26, 1.300), 0.008),
                      box(x, y, z, (1.968, 0, 1.262), (0.016, 0.034, 0.016), 0.010))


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


def wheel_steel17(x, y, z):
    """Black pressed steel, with a ring of small holes."""
    rim, rho = 0.222, np.hypot(x, z)
    face_y = 0.040 + 0.026 * np.exp(-((rho - 0.150) / 0.026) ** 2) - 0.020 * smoothstep(0.10, 0.07, rho)
    disc = np.maximum(np.abs(y - face_y) - 0.0055, rho - rim + 0.002)
    u, v = _fold(x, z, 20)
    disc = cut(disc, np.hypot((u - 0.168) / 1.0, v / 0.8) - 0.0135, 0.003)
    hub = _ring2(rho, y, 0, 0.036, 0.046, 0.020, 0.010)
    u, v = _fold(x, z, 5, np.pi / 2)
    nuts = np.maximum(np.hypot(u - 0.055, v) - 0.0100, np.abs(y - 0.040) - 0.020)
    return np.minimum(rmin(_barrel(rho, y, rim), disc, 0.008), np.minimum(rmin(hub, disc, 0.01), nuts))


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


def wheel_alloy17(x, y, z):
    """Five stout spokes that fork late."""
    u, v = _fold(x, z, 5, np.pi / 2)
    stem = np.maximum(np.abs(v) - (0.036 - 0.03 * u), np.maximum(-u, u - 0.150))
    arms = _arm(u, v, (0.128, 0.012), (0.212, 0.066), 0.0265, 0.0245)
    return _alloy(x, y, z, 0.222, np.minimum(stem, arms))


def wheel_alloy18(x, y, z):
    """Five faceted forks whose arms nearly meet at the rim."""
    u, v = _fold(x, z, 5, np.pi / 2)
    stem = np.maximum(np.abs(v) - (0.0400 - 0.03 * u), np.maximum(-u, u - 0.140))
    arms = _arm(u, v, (0.122, 0.014), (0.226, 0.090), 0.0310, 0.0265)
    spokes = np.minimum(stem, arms)
    groove = np.maximum(np.abs(v) - 0.0042, np.maximum(np.maximum(0.070 - u, u - 0.158), 0.078 - y))
    return np.maximum(_alloy(x, y, z, 0.236, spokes, dish=0.026, bevel=0.015), -groove)


def wheel_plain18(x, y, z):
    """The 18-inch wheel shown on hybrids: ten plain straight spokes, since no design is listed."""
    u, v = _fold(x, z, 10, np.pi / 2)
    spokes = np.maximum(np.abs(v) - (0.0125 + 0.045 * np.clip(np.hypot(x, z) - 0.03, 0, 1)), -u)
    return _alloy(x, y, z, 0.236, spokes, dish=0.014, hub_r=0.052, bevel=0.006)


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
                   tail_lamp_zone, tail_panel, cowl):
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
    return np.maximum(np.maximum(_rear_glass(y, z) - 0.062, 1.225 - z), 1.5 - x)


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


def drl_area(x, y, z):
    """Slim eyebrow strip, thicker at its inner end."""
    ay = np.abs(y)
    top = 0.950 + 0.010 * smoothstep(0.5, 0.8, ay)
    thick = 0.0125 + 0.021 * smoothstep(0.560, 0.520, ay)
    return np.maximum(np.maximum(z - top, top - thick - z), np.maximum(0.462 - ay, x + 1.800))


def cells_area(x, y, z):
    ay = np.abs(y)
    return np.maximum(_modules(ay, z), x + 1.86)


def lamp_cover_area(x, y, z):
    """Clear cover over each headlamp."""
    return np.maximum(lamp_band(x, y, z) + 0.001, 0.456 - np.abs(y))


def name_front_area(x, y, z):
    return np.maximum(_word(-y, z, 0.888, 0.80, 0.044, 0.074, 0.0100), x + 1.9)


def name_rear_area(x, y, z):
    return np.maximum(_word(y, z, 0.835, 0.44, 0.030, 0.046, 0.0066), 1.9 - x)


def under_area(x, y, z):
    d = _less(under_band(x, y, z) - 0.008, lamp_band(x, y, z) - 0.012)
    return _less(d, frame_out(x, y, z) + 0.004)


def fog_area(x, y, z):
    return np.maximum(box2(np.abs(y), z, (0.735, 0.445), (0.034, 0.024), 0.007), x + 1.6)


def fog_back_area(x, y, z):
    return fog_pocket(x, y, z) - 0.004


def light_bar_area(x, y, z):
    return np.maximum(np.abs(z - 1.1115) - 0.0060, np.maximum(np.abs(y) - 0.640, 1.9 - x))


def tail_housing_area(x, y, z):
    return tail_lamp_zone(x, y, z) - 0.008


def tail_lamp_area(x, y, z):
    """Two red strokes that close in towards the side, like a wedge."""
    ay = np.abs(y)
    out = np.maximum(0, 2.00 - x)
    run = np.clip((ay - 0.69) / 0.16, 0, 1)
    top, low = 1.106 - 0.030 * run - out * 0.20, 0.962 + 0.018 * run + out * 0.16
    bars = np.minimum(np.abs(z - top) - 0.0110, np.abs(z - low) - 0.0110)
    stub = np.maximum(np.abs(ay - 0.702) - 0.010, np.minimum(np.abs(z - 1.090), np.abs(z - 0.978)) - 0.024)
    return np.maximum(np.minimum(bars, stub), np.maximum(1.875 - x, 0.692 - ay))


def tail_white_area(x, y, z):
    d = np.minimum(np.minimum(np.abs(z - 0.988), np.abs(z - 1.008)), np.abs(z - 1.028)) - 0.0042
    return np.maximum(d, np.maximum(np.maximum(1.705 - x, x - 1.840), 0.6 - np.abs(y)))


def reflector_area(x, y, z):
    return np.maximum(box2(np.abs(y), z, (0.62, 0.385), (0.060, 0.013), 0.004), 1.9 - x)


def badge_area(x, y, z):
    return np.maximum(_badge(x, z), 0.5 - np.abs(y))


def cup_area(x, y, z):
    return np.maximum(np.hypot((x - 0.008) / 1.35, z - 0.945) - 0.036, 0.5 - np.abs(y))


def door_grips(x, y, z):
    """Hidden rear door handles, up by the quarter window."""
    w = half_width(np.asarray(1.02), np.asarray(1.29))
    return box(x + 0.25 * (z - 1.29), np.abs(y), z, (1.022, w + 0.002, 1.290), (0.024, 0.014, 0.068), 0.010)


# ---------- panel seams: thin dark ribbons laid on the skin ----------
# view: which way the line is projected on to the body. 'side' lines are drawn on both sides.

SEAMS = [
    ('side', [(-0.896, 1.100), (-0.898, 0.870), (-0.884, 0.660), (-0.850, 0.458)], 'both'),
    ('side', [(0.172, 1.116), (0.172, 0.458)], 'both'),
    ('side', [(1.072, 1.208), (1.140, 1.140), (1.178, 1.040), (1.184, 0.860)], 'both'),
    ('side', [(1.270, 0.898), (1.502, 0.898), (1.515, 0.911), (1.515, 1.023), (1.502, 1.036), (1.270, 1.036),
              (1.257, 1.023), (1.257, 0.911), (1.270, 0.898)], 'right'),
    ('side', [(1.412, 1.334), (1.600, 1.338), (1.800, 1.340)], 'both'),
    ('side', [(-1.790, 0.872), (-1.765, 0.800), (-1.720, 0.690)], 'both'),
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
