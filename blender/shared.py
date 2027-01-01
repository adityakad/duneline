"""What every car on the site shares: tyres, brakes, doors that really shut, and a furnished cabin.

The cabin is a stand-in, not a copy of any one car's. It is right-hand drive, like every car sold in India.
Loaded last by parts.py, once a car's own shapes are in place.
"""
import numpy as np

import car as C
from sdf import Curve, box, box2, capsule, cut, fillet, polygon, rmax, rmin, rot, smoothstep

_unit = lambda d: 1 / (1 + d * d) ** 0.5


# ---------- doors ----------

SLOT = 0.0024  # half the gap round a door


def _door_lines():
    lines = [s[1] for s in C.SEAMS[:3]]
    flap = next(s for s in C.SEAMS if s[2] != 'both')
    return lines, flap[1], (1 if flap[2] == 'right' else -1)


def _between(a, b):
    """The region between two shut lines, running past the glass above and the sill below."""
    a, b = [(a[0][0], 1.45), *a, (a[-1][0], 0.15)], [(b[0][0], 1.45), *b, (b[-1][0], 0.15)]
    return np.array(a + b[::-1], float)


_lines, _flap, _side = _door_lines()
_DOORS = {'door_front': _between(_lines[0], _lines[1]), 'door_rear': _between(_lines[1], _lines[2])}
_FLAP = fillet(_flap[:-1] if _flap[0] == _flap[-1] else _flap, 0.012)


def _flap_at(x, y, z):
    return np.maximum(polygon(x, z, _FLAP), 0.4 - y * _side)


_body = C.body_area


def door(name):
    return lambda x, y, z: np.maximum(_body(x, y, z), np.maximum(polygon(x, z, _DOORS[name]), 0.4 - np.abs(y)) + SLOT)


def flap_area(x, y, z):
    return np.maximum(_body(x, y, z), _flap_at(x, y, z) + SLOT * 0.8)


def body_area(x, y, z):
    d = _body(x, y, z)
    for p in _DOORS.values():
        d = np.maximum(d, -(np.maximum(polygon(x, z, p), 0.4 - np.abs(y)) - SLOT))
    return np.maximum(d, -(_flap_at(x, y, z) - SLOT * 0.8))


def seams():
    """Dark floors for the gaps round the doors, and the finer lines laid on the skin."""
    vs, qs, base = [], [], 0
    for i, s in enumerate(C.SEAMS):
        shut = i < 3 or s[2] != 'both'
        v, q = C.seam(*s[:3], width=0.018, lift=-0.0062) if shut else C.seam(*s)
        vs.append(v)
        qs.append(q + base)
        base += len(v)
    return np.concatenate(vs), np.concatenate(qs)


# ---------- door handles ----------

HOLLOWS = getattr(C, 'HANDLES', ((0.010, 0.962),))  # middle of each handle: x, z
_smooth_skin = C.skin


def skin(x, y, z):
    """The outer skin, with a hollow for the fingers behind each handle."""
    d = 0.0
    for a, b in HOLLOWS:
        r = np.sqrt(((x - a) / 0.066) ** 2 + ((z - b) / 0.040) ** 2)
        d = d + 0.010 * smoothstep(1.0, 0.35, r)
    return _smooth_skin(x, y, z) + d * (np.abs(y) > 0.4)


# ---------- lining ----------

def baffle_area(x, y, z):
    """A dark sheet behind the grille, so the engine doesn't glint through the gaps."""
    return np.maximum(np.maximum(np.abs(z - 0.65) - 0.30, np.abs(y) - 0.74), x + 1.72)


def lining_area(x, y, z):
    """The inside of the doors, pillars and roof, cut exactly to each window."""
    d = np.maximum(0.43 - z, -0.955 - x)
    d = np.maximum(d, np.where(z > 1.02, -(C.windscreen(x, y, z) + 0.022), -1.0))
    for hole in (C.side_windows, C.gate, C.rear_glass, C.sunroof):
        d = np.maximum(d, -(hole(x, y, z) - 0.003))
    return np.maximum(d, -(C.wells(x, y, z) + 0.004))


def frit_area(x, y, z):
    """The black border printed on the windscreen, with a patch at the top for the mirror."""
    w = C.windscreen(x, y, z)
    patch = np.maximum(np.abs(y) - 0.075 - 0.5 * np.maximum(0, z - 1.47), 1.440 - z)
    return np.maximum(w - 0.007, -np.maximum(w + 0.030, -patch))


def gate_frit_area(x, y, z):
    w = C.rear_glass(x, y, z)
    return np.maximum(w - 0.005, -(w + 0.026))


def side_frit_area(x, y, z):
    """A rubber lip round each side window."""
    w = C.side_windows(x, y, z)
    return np.maximum(np.maximum(w - 0.005, -(w + 0.0065)), 0.35 - np.abs(y))


# ---------- cabin ----------

_pan = Curve([(-0.30, 0.655), (-0.25, 0.690), (-0.12, 0.700), (0.05, 0.672), (0.20, 0.655), (0.30, 0.66)], blur=0.05)


def _seat(x, y, z, cx, cy, w, k=1.0):
    """One sculpted seat: raised sides, a waisted back and a headrest on two posts."""
    u0, ay = x - cx, np.abs(y - cy)
    # cushion: the sides stand up either side of the thighs
    side = smoothstep(w * 0.56, w * 0.80, ay)
    top = _pan(u0) + 0.038 * side * smoothstep(-0.28, -0.12, u0) * k
    plan = box2(u0, ay, (0.0, 0.0), (0.268, w - 0.020 * smoothstep(-0.10, -0.27, u0)), 0.055)
    base = rmax(rmax(z - top, plan, 0.034), 0.560 - z, 0.020)
    # back: leaned, narrow at the shoulders, with wings
    u, v = rot(x - (cx + 0.225), z - 0.655, -15)
    wide = w - 0.004 - 0.060 * smoothstep(0.36, 0.62, v) - 0.016 * smoothstep(0.16, 0.0, v)
    outline = np.maximum((ay - wide) * 0.98, np.maximum(-0.02 - v, v - 0.620 + 0.9 * np.maximum(0, ay - 0.10) ** 2))
    wing = smoothstep(wide * 0.60, wide * 0.86, ay) * smoothstep(0.60, 0.40, v)
    front = -0.052 - 0.046 * wing * k - 0.014 * np.exp(-((v - 0.17) / 0.12) ** 2)
    thick = np.maximum(front - u, u - 0.058 + 0.05 * np.maximum(0, v - 0.30))
    back = rmax(thick, outline, 0.032)
    # headrest: a tapered pad
    hw = 0.128 - 0.10 * np.maximum(0, v - 0.700)
    head = rmax(rmax(np.abs(u + 0.010 - 0.12 * (v - 0.74)) - 0.043, np.abs(ay) - hw, 0.030), np.abs(v - 0.745) - 0.082, 0.034)
    d = np.minimum(rmin(base, back, 0.012), head)
    # sewn seams, where the middle panel meets the sides
    sew = np.minimum(np.abs(_middle(x, y, z, cx, cy, w)), np.where(v > 0.03, np.abs(v - 0.335), np.abs(u0 + 0.03)) + 9.0 * (k < 1))
    return d + 0.0042 * np.exp(-(sew / 0.0045) ** 2) * (d > -0.02), u, v


def _middle(x, y, z, cx, cy, w):
    """The seat's softer middle panel, seen from the front."""
    u0, ay = x - cx, np.abs(y - cy)
    u, v = rot(x - (cx + 0.225), z - 0.655, -15)
    on_back = box2(ay, v, (0, 0.290), (w * 0.565 - 0.05 * smoothstep(0.25, 0.50, v), 0.232), 0.045)
    on_pan = box2(u0, ay, (-0.055, 0), (0.165, w * 0.565), 0.035)
    return np.where(v > 0.045, np.maximum(on_back, u + 0.02), np.maximum(on_pan, 0.600 - z))


def _posts(u, v, ay):
    return np.maximum(np.hypot(u + 0.004, ay - 0.052) - 0.0065, np.maximum(0.57 - v, v - 0.70))


def front_seats(x, y, z):
    ay = np.abs(y)
    d, u, v = _seat(x, ay, z, -0.02, 0.365, 0.250)
    skirt = rmax(box2(x + 0.02, ay - 0.365, (0, 0), (0.225, 0.215), 0.05), np.abs(z - 0.545) - 0.030, 0.01)
    return np.minimum(np.minimum(d, _posts(u, v, np.abs(ay - 0.365))), skirt)


def front_middle(x, y, z):
    return _middle(x, np.abs(y), z, -0.02, 0.365, 0.250)


def rear_bench(x, y, z):
    ay = np.abs(y)
    d, u, v = _seat(x, ay, z, 0.865, 0.372, 0.262, 0.55)
    mid, um, vm = _seat(x, y, z, 0.875, 0.0, 0.130, 0.2)
    mid = np.maximum(mid, vm - 0.690) + 0.0
    d = rmin(d, mid, 0.006)
    return np.minimum(d, _posts(u, v, np.abs(ay - 0.372)))


def rear_middle(x, y, z):
    return _middle(x, np.abs(y), z, 0.865, 0.372, 0.262)


# the dashboard, seen from the side: x, z, corner
_DASH = [(-1.060, 1.020, .02), (-0.980, 1.046, .05), (-0.735, 1.040, .02), (-0.690, 1.012, .012), (-0.712, 0.978, .006), (-0.712, 0.922, .006),
         (-0.672, 0.905, .012), (-0.664, 0.862, .02), (-0.722, 0.780, .06), (-0.860, 0.660, .06), (-1.060, 0.640, .02)]
_dash = C.table([p[:2] for p in _DASH], [p[2] for p in _DASH], 0.002)
VENTS = ((0.600, 0.060), (0.155, 0.056))  # middle and half width of each, on both sides


def _bow(x, y):
    """The dashboard wraps round towards the doors."""
    return x - 0.070 * np.maximum(0, np.abs(y) - 0.30) ** 2 / 0.16


def _vent_at(ay, z):
    d = 9.0
    for c, h in VENTS:
        d = np.minimum(d, box2(ay, z, (c, 0.949), (h, 0.0185), 0.006))
    return d


def dash(x, y, z):
    ay, u = np.abs(y), _bow(x, y)
    d = rmax(_dash(u, z), ay - 0.700, 0.03)
    # a hood over the driver's display
    hood = rmax(box(u, y, z, (-0.745, 0.365, 1.048), (0.075, 0.150, 0.026), 0.018), -(u + 0.90), 0.01)
    d = rmin(d, hood, 0.020)
    vent = np.maximum(_vent_at(ay, z), -(u + 0.752))
    d = C.cut(d, vent, 0.002)
    slats = np.maximum(np.abs(np.mod(z - 0.930, 0.0125) - 0.00625) - 0.0017, np.maximum(_vent_at(ay, z) - 0.002, np.abs(u + 0.728) - 0.009))
    tabs = np.minimum(np.abs(ay - 0.600), np.abs(ay - 0.155)) - 0.0045
    tabs = np.maximum(tabs, np.maximum(np.abs(z - 0.949) - 0.009, np.abs(u + 0.718) - 0.007))
    d = np.minimum(d, np.minimum(slats, tabs))
    # glovebox lid
    lid = np.abs(box2(y, z, (-0.400, 0.795), (0.210, 0.062), 0.016)) - 0.0022
    d = np.maximum(d, -np.maximum(lid, -(d + 0.008)))
    # climate panel, leaning back below the middle vents
    p, q = rot(x + 0.685, z - 0.850, -28)
    panel = box(p, y, q, (0.0, 0, 0), (0.045, 0.118, 0.045), 0.012)
    return rmin(d, panel, 0.012)


def controls(x, y, z):
    """Knobs, keys and the trim that runs the width of the dashboard."""
    ay, u = np.abs(y), _bow(x, y)
    strip = rmax(np.abs(u + 0.7055) - 0.0060, np.maximum(np.abs(z - 0.9195 + 0.03 * np.maximum(0, 0.10 - ay)) - 0.0052, ay - 0.690), 0.003)
    p, q = rot(x + 0.685, z - 0.850, -28)
    knobs = np.maximum(np.hypot(ay - 0.086, q) - 0.0200, np.abs(p - 0.053) - 0.011)
    keys = 9.0
    for k in range(-2, 3):
        keys = np.minimum(keys, box(p, y, q, (0.046, k * 0.0235, 0.0), (0.0030, 0.0088, 0.0100), 0.0022))
    gear = capsule(x, y, z, (-0.315, 0, 0.742), (-0.330, 0, 0.838), 0.0075)
    knob = rmax(np.sqrt(((x + 0.334) / 1.05) ** 2 + y ** 2 + ((z - 0.858) / 1.15) ** 2) - 0.0270, z - 0.884, 0.006)
    ring = np.abs(box2(x, y, (-0.315, 0), (0.090, 0.056), 0.030)) - 0.0042
    ring = rmax(ring, np.abs(z - 0.7265 - 0.10 * (-0.315 - x)) - 0.0060, 0.002)
    return np.minimum(np.minimum(np.minimum(strip, knobs), keys), np.minimum(np.minimum(gear, knob), ring))


def console(x, y, z):
    """Between the seats: gear gaiter, two cup holders and an armrest."""
    top = 0.724 + 0.10 * np.maximum(0, -0.315 - x) - 0.03 * smoothstep(-0.20, -0.12, x)
    d = rmax(rmax(z - top, box2(x, y, (-0.250, 0), (0.470, 0.104), 0.03), 0.014), 0.50 - z, 0.01)
    for cx in (-0.150, -0.052):
        d = C.cut(d, np.maximum(np.hypot(x - cx, y) - 0.0375, 0.630 - z), 0.004)
    gaiter = np.hypot(x + 0.315, y * 1.25) - (0.058 - 0.42 * (z - 0.722) + 0.0030 * np.cos((z - 0.7) * 520))
    gaiter = np.maximum(gaiter * 0.85, np.maximum(0.70 - z, z - 0.800))
    arm = box(x, y, z, (0.150, 0, 0.785), (0.150, 0.090, 0.030), 0.024)
    under = box(x, y, z, (0.160, 0, 0.730), (0.120, 0.074, 0.040), 0.02)
    return np.minimum(np.minimum(d, gaiter), np.minimum(arm, under))


def steering(x, y, z):
    u, v = rot(x + 0.505, z - 0.965, 24)
    w = y - 0.365
    # flat at the bottom, thicker where the hands go
    ang = np.arctan2(v, w)
    rho = np.sqrt(w ** 2 + v ** 2)
    ring = np.maximum(rho - 0.181, -0.150 - v)
    grip = 0.0145 + 0.0030 * np.exp(-((np.abs(np.abs(ang) - 0.45)) / 0.30) ** 2) * (np.abs(ang) < 1.3)
    ring = np.hypot(np.where(ring > -0.03, ring, -0.03), u) - grip
    aw = np.abs(w)
    hub = rmax(box2(aw, v, (0, -0.004), (0.074 - 0.25 * np.maximum(0, -v), 0.050), 0.024), np.abs(u - 0.010) - 0.026, 0.012)
    arms = rmax(np.abs(v + 0.006 + 0.10 * aw) - (0.021 - 0.03 * (aw - 0.06)), np.maximum(np.abs(u) - 0.010, np.abs(aw - 0.120) - 0.062), 0.006)
    foot = rmax(np.abs(aw - 0.020) - 0.0090, np.maximum(np.abs(u) - 0.009, np.abs(v + 0.098) - 0.056), 0.005)
    d = rmin(rmin(ring, np.minimum(arms, foot), 0.008), hub, 0.008)
    line = np.abs(box2(aw, v, (0, -0.004), (0.074 - 0.25 * np.maximum(0, -v), 0.050), 0.024) + 0.009) - 0.0014
    d = np.maximum(d, -np.maximum(line, 0.030 - u))
    col = capsule(x, y, z, (-0.530, 0.365, 0.950), (-0.720, 0.365, 0.880), 0.034)
    stalks = np.minimum(capsule(x, y, z, (-0.575, 0.38, 0.945), (-0.560, 0.515, 0.985), 0.0085), capsule(x, y, z, (-0.575, 0.35, 0.945), (-0.560, 0.215, 0.985), 0.0085))
    return np.minimum(d, np.minimum(col, stalks))


def _inner(x, y, z):
    """How far inside the lining a point is."""
    return -(C.skin(x, y, z) + 0.030)


def door_cards(x, y, z):
    """Armrest, pocket and a speaker on each door."""
    q = _inner(x, y, z)
    d = 9.0
    for a, b in ((-0.760, 0.080), (0.260, 0.980)):
        mid, half = (a + b) / 2, (b - a) / 2
        rise = 0.030 * smoothstep(b - 0.05, a, x)
        shelf = rmax(np.abs(z - 0.790 - rise) - 0.040, np.abs(x - mid) - half, 0.03)
        shelf = rmax(shelf, q - 0.056, 0.020)
        pad = rmax(rmax(np.abs(z - 0.945) - 0.075, np.abs(x - mid) - half - 0.01, 0.03), q - 0.014, 0.010)
        pocket = rmax(rmax(np.abs(z - 0.560) - 0.055, np.abs(x - mid - 0.04) - half * 0.70, 0.03), q - 0.040, 0.014)
        d = np.minimum(d, np.minimum(np.minimum(shelf, pad), pocket))
    return np.maximum(np.maximum(d, -q - 0.004), -(C.wells(x, y, z) - 0.030))


def door_trim(x, y, z):
    """Bright pulls and a line along each door, and the speakers' rings."""
    q = _inner(x, y, z)
    d = 9.0
    for a, b in ((-0.760, 0.080), (0.260, 0.980)):
        mid = (a + b) / 2
        line = np.maximum(np.abs(z - 0.862 - 0.030 * smoothstep(b - 0.05, a, x)) - 0.0045, np.abs(x - mid) - (b - a) / 2 + 0.02)
        pull = np.abs(box2(x, z, (a + 0.150, 0.945), (0.062, 0.021), 0.018)) - 0.0050
        d = np.minimum(d, np.maximum(np.minimum(line, pull), np.abs(q - 0.013) - 0.0060))
    ring = np.abs(np.hypot(x + 0.620, z - 0.590) - 0.076) - 0.0040
    d = np.minimum(d, np.maximum(ring, np.abs(q - 0.012) - 0.010))
    return np.maximum(d, 0.4 - np.abs(y))


def speaker(x, y, z):
    q = _inner(x, y, z)
    r = np.hypot(x + 0.620, z - 0.590)
    ribs = 0.0020 * np.cos(r * 560)
    return np.maximum(np.maximum(r - 0.074, np.abs(q - 0.006 - ribs) - 0.0065), 0.4 - np.abs(y))


def overhead(x, y, z):
    """The mirror on its stalk."""
    m = rmax(np.hypot(np.maximum(np.abs(y) - 0.095, 0), z - 1.405) - 0.031, np.abs(x + 0.350 + 0.10 * y) - 0.013, 0.010)
    stalk = capsule(x, y, z, (-0.352, 0, 1.425), (-0.440, 0, 1.475), 0.0085)
    return np.minimum(m, stalk)


# ---------- wheels ----------

PITCHES = 62
_DARK_NUTS = getattr(C, 'DARK_NUTS', True)


def tyre(x, y, z, rim):
    """Five ribs, angled cuts and a shoulder that bulges past the rim."""
    R = C.WHEEL_R
    rho, ang, ay = np.hypot(x, z), np.arctan2(z, x), np.abs(y)
    t = np.clip((rho - rim) / (R - rim), 0, 1)
    wide = 0.099 + 0.0155 * np.sin(np.pi * np.clip(t, 0, 1) ** 0.85) ** 0.8  # the bulge
    crown = R - 0.010 * (ay / 0.095) ** 3.2
    d = rmax(rmax(rho - crown, (ay - wide) * 0.97, 0.016), rim + 0.004 - rho, 0.004)
    # a ridge that guards the rim from kerbs
    d = rmin(d, np.hypot(rho - rim - 0.017, ay - 0.1045) - 0.0042, 0.006)
    grooves = np.minimum(np.abs(ay - 0.016) - 0.0042, np.abs(ay - 0.049) - 0.0046)
    lay = ang * PITCHES / (2 * np.pi)
    step = 2 * np.pi * R / PITCHES
    cell = lambda s: np.abs(np.mod(lay + s, 1) - 0.5) * step
    mid = np.maximum(cell(np.sign(y) * ay * 9.0) - 0.0014, np.abs(ay - 0.0325) - 0.013)
    outer = np.maximum(cell(np.sign(y) * 0.25 + ay * 3.0) - 0.0023, 0.052 - ay)
    deep = np.maximum(grooves, R - 0.0085 - rho)
    cuts = np.maximum(np.minimum(mid, outer), R - 0.0070 - rho - 0.35 * np.maximum(0, ay - 0.085))
    return np.maximum(d, -np.minimum(deep, cuts))


def brake(x, y, z):
    """A vented disc on its hub."""
    rho = np.hypot(x, z)
    disc = C._ring2(rho, y, 0.111, 0.045, 0.010, 0.0125, 0.0015)
    a, b = C._fold(x, z, 30)
    vent = np.maximum(np.maximum(np.abs(y - 0.010) - 0.0040, np.abs(b) - 0.0085), 0.120 - rho)
    hat = C._ring2(rho, y, 0, 0.068, 0.022, 0.022, 0.006)
    a, b = C._fold(x, z, 5, np.pi / 2)
    studs = np.maximum(np.hypot(a - 0.048, b) - 0.0065, np.abs(y - 0.045) - 0.012)
    return np.minimum(np.minimum(np.maximum(disc, -vent), hat), studs)


def caliper(x, y, z):
    """Two pistons and a bridge over the disc."""
    ang, rho = np.arctan2(z, x), np.hypot(x, z)
    d = rmax(C._ring2(rho, y, 0.134, 0.036, 0.014, 0.040, 0.010), np.abs(ang) * 0.14 - 0.064, 0.010)
    d = C.cut(d, C._ring2(rho, y, 0.110, 0.050, 0.010, 0.0155, 0.002), 0.002)
    window = np.maximum(np.maximum(np.abs(ang) * 0.14 - 0.014, np.abs(rho - 0.134) - 0.017), 0.030 - y)
    d = C.cut(d, window, 0.004)
    for a in (-0.27, 0.27):
        cx, cz = 0.134 * np.cos(a), 0.134 * np.sin(a)
        d = rmin(d, np.maximum(np.hypot(x - cx, z - cz) - 0.0190, np.abs(y - 0.044) - 0.013), 0.005)
    return d


def nuts(x, y, z, r=0.055, face=0.071):
    """Five wheel nuts and a valve."""
    a, b = C._fold(x, z, 5, np.pi / 2 + np.pi / 5)
    p, q = np.abs(a - r), np.abs(b)
    hexa = np.maximum(p, p * 0.5 + q * 0.866) - 0.0078
    d = rmax(hexa, np.abs(y - face) - 0.012, 0.003)
    return np.minimum(d, capsule(x, y, z, (0, 0.082, -0.196), (0, 0.098, -0.188), 0.0035))


# ---------- how each car's lists change ----------

# the Duster's own triangle budgets for the parts refined below; other cars bring theirs
OLD = {'bumper_frame': ('silver', 5000), 'rear_frame': ('silver', 3600), 'vents': ('gloss', 6500), 'lamp_panel': ('gloss', 5500), 'lower_grille': ('plastic', 13000),
       'spoiler': ('roof', 9000), 'rails': ('plastic', 3400), 'handles': ('paint', 1500), 'wheel_alloy17': ('alloy', 8000), 'wheel_alloy18': ('alloy_dark', 11000), 'wheel_facets18': ('alloy', 3600)}


def recipes(parts, panels, look):
    C.body_area, C.seams = body_area, seams
    parts.pop('liner', None)
    if 'handles' in parts:
        C.skin = skin
        panels.pop('handle_cups', None)

    def part(name, shape, area, step, mirrored, keep, material, budget, split=None):
        parts[name] = (shape, area, step, mirrored, keep, split) if split else (shape, area, step, mirrored, keep)
        look[name] = (material, budget)

    def sheet(name, up, outline, area, step, edge, material, budget, mirrored=True):
        panels[name] = (up, outline, area, step, mirrored, edge)
        look[name] = (material, budget)

    up, _, area, step, m, e = panels['body_paint']
    panels['body_paint'] = (up, body_area, area, step, m, e)
    look['body_paint'] = ('paint', 24000)
    for n, p in _DOORS.items():
        lo, hi = p[:, 0].min(), p[:, 0].max()
        sheet(n, 0, door(n), ((lo - 0.02, 0.60, 0.25), (hi + 0.02, 0.96, 1.26)), 0.0085, 0.006, 'paint', 7000)
    fx, fz = _FLAP[:, 0], _FLAP[:, 1]
    ys = (0.6, 0.96) if _side > 0 else (-0.96, -0.6)
    sheet('fuel_flap', 0, flap_area, ((fx.min() - 0.03, ys[0], fz.min() - 0.03), (fx.max() + 0.03, ys[1], fz.max() + 0.03)), 0.0070, 0.006, 'paint', 900, False)

    sink, fold = getattr(C, 'LINING', (-0.030, 0.027))  # how deep it sits, and how far its edge folds back out
    sheet('lining', sink, lining_area, ((-1.02, 0, 0.40), (2.12, 0.94, 1.70)), 0.0140, fold, 'lining', 9000)
    sheet('baffle', -0.066, baffle_area, ((-2.20, 0, 0.32), (-1.70, 0.76, 0.98)), 0.0160, 0, 'seam', 500)
    sheet('frit', -0.0070, frit_area, ((-1.14, 0, 1.10), (0.08, 0.82, 1.62)), 0.0090, 0, 'mask', 2600)
    sheet('gate_frit', -0.0092, gate_frit_area, ((1.56, 0, 1.14), (2.20, 0.70, 1.60)), 0.0090, 0, 'mask', 1200)
    sheet('side_frit', -0.0045, side_frit_area, ((-0.80, 0.45, 1.06), (1.80, 0.95, 1.56)), 0.0080, 0.003, 'mask', 5000)

    SF, SR = ((-0.36, 0.08, 0.50), (0.56, 0.66, 1.52)), ((0.54, 0, 0.54), (1.48, 0.68, 1.50))
    part('seats_front', front_seats, SF, 0.0088, True, None, 'seat', 11000, lambda x, y, z: -front_middle(x, y, z))
    part('seats_front_mid', front_seats, SF, 0.0088, True, None, 'seat_mid', 3400, front_middle)
    part('seats_rear', rear_bench, SR, 0.0095, True, None, 'seat', 9000, lambda x, y, z: -rear_middle(x, y, z))
    part('seats_rear_mid', rear_bench, SR, 0.0095, True, None, 'seat_mid', 2600, rear_middle)
    part('dash', dash, ((-1.08, -0.72, 0.62), (-0.60, 0.72, 1.09)), 0.0066, False, None, 'dash', 15000)
    part('controls', controls, ((-0.76, -0.71, 0.70), (-0.20, 0.71, 0.93)), 0.0036, False, None, 'accent', 6500)
    part('console', console, ((-0.74, -0.12, 0.49), (0.32, 0.12, 0.84)), 0.0066, False, None, 'dash', 5500)
    part('steering', steering, ((-0.74, 0.15, 0.74), (-0.38, 0.58, 1.18)), 0.0052, False, None, 'dash', 6500)
    part('door_cards', door_cards, ((-0.82, 0.55, 0.48), (1.04, 0.92, 1.05)), 0.0085, True, None, 'dash', 7000)
    part('door_trim', door_trim, ((-0.78, 0.55, 0.49), (1.00, 0.92, 0.99)), 0.0045, True, None, 'accent', 3600)
    part('speakers', speaker, ((-0.72, 0.60, 0.49), (-0.52, 0.92, 0.69)), 0.0045, True, None, 'dash', 1800)
    part('overhead', overhead, ((-0.47, -0.15, 1.36), (-0.30, 0.15, 1.50)), 0.0040, False, None, 'dash', 1200)
    parts['cabin_floor'] = (C.cabin_floor, *parts['cabin_floor'][1:])

    T = C.WHEEL_R + 0.012
    for size, rim in ((17, 0.222), (18, 0.236), (19, 0.248)):
        if f'tyre{size}' in parts:
            part(f'tyre{size}', TYRES[size], ((-T, -0.125, -T), (T, 0.125, T)), 0.0046, False, None, 'rubber', 15000)
    part('brake', brake, ((-0.17, -0.02, -0.17), (0.17, 0.062, 0.17)), 0.0038, False, None, 'disc', 3600)
    part('caliper', caliper, ((0.05, -0.04, -0.11), (0.20, 0.064, 0.11)), 0.0042, False, None, 'drive', 2200)
    part('wheel_nuts', nuts, ((-0.07, 0.055, -0.21), (0.07, 0.106, 0.07)), 0.0026, False, None, 'steel_black' if _DARK_NUTS else 'accent', 1500)

    if 'cladding' in parts:
        f, area, _, m, k = parts['cladding'][:5]

        def trimmed(x, y, z, f=f):
            # inside the wheel wells only a lip of it shows; behind that is the dark liner
            return cut(f(x, y, z), np.maximum(C.arch_in(x, z) - 0.011, C.skin(x, y, z) + 0.024))
        f = trimmed
        parts['cladding'] = (f, area, 0.0064, m, k)
        look['cladding'] = (look.get('cladding', ('plastic',))[0], 26000)
    look['well_liner'] = ('seam', 3000)
    for n in ('engine', 'motor', 'cable'):
        if n in parts:  # nothing under the bonnet pokes through into a wheel well
            f, *rest = parts[n]
            parts[n] = ((lambda x, y, z, f=f: cut(f(x, y, z), np.maximum(C.arch_in(x, z) - 0.030, 0.430 - np.abs(y)))), *rest)
    if 'grille_teeth' in parts and 'grille_teeth' not in look:
        look['grille_teeth'] = ('plastic', 6000)
    # trim with crisp edges needs a finer grid than the body
    for n, step, budget in (('bumper_frame', 0.0040, 1.5), ('rear_frame', 0.0046, 1.6), ('vents', 0.0024, 2.6), ('lamp_panel', 0.0044, 1.2), ('lower_grille', 0.0038, 1.1),
                            ('spoiler', 0.0042, 1.1), ('rails', 0.0050, 1.2), ('handles', 0.0036, 1.4), ('upper_bar', 0.0038, 1.1)):
        if n in parts:
            f, area, h, *rest = parts[n]
            parts[n] = (f, area, min(h, step), *rest)
            m, b = look.get(n) or OLD[n]
            look[n] = (m, int(b * budget))
    for n in parts:
        if n.startswith('wheel_alloy') or n.startswith('wheel_facets'):
            f, area, h, *rest = parts[n]
            parts[n] = (f, area, 0.0032 if 'alloy' in n else 0.0026, *rest)
            m, b = look.get(n) or OLD[n]
            look[n] = (m, int(b * 1.4))
    # what each big panel is thinned to
    for n, budget in (('body_paint', 38000), ('door_front', 11000), ('door_rear', 11000), ('bonnet', 20000), ('roof_paint', 16000), ('gate_paint', 11000),
                      ('glass_front', 3000), ('glass_side', 3000), ('gate_glass', 1500), ('frame_black', 9000), ('fuel_flap', 1200)):
        if n in panels:
            old = {'glass_front': 'glass', 'glass_side': 'glass', 'gate_glass': 'glass', 'frame_black': 'gloss', 'roof_paint': 'roof'}
            look[n] = (look[n][0] if n in look else old.get(n, 'paint'), budget)
    for n in ('mirror', 'mirror_lower'):
        f, area, step, m, k = parts[n][:5]
        parts[n] = (f, area, min(step, 0.0044), m, k)


def tyre17(x, y, z): return tyre(x, y, z, 0.222)
def tyre18(x, y, z): return tyre(x, y, z, 0.236)
def tyre19(x, y, z): return tyre(x, y, z, 0.248)


TYRES = {17: tyre17, 18: tyre18, 19: tyre19}
INNER = ('gate_inner', 'lining')  # sheets seen from inside the car
