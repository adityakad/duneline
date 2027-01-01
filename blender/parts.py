"""Step 1: turn every shape in car.py into a mesh, several at a time. Needs only numpy.

    python blender/parts.py [name,name...]     (no names = everything)

CAR=victoris, CAR=sierra or CAR=creta in front of any step builds that car instead of the Duster.
"""
import importlib
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor

for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ.setdefault(v, '1')

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import car as C
import sdf

CAR = os.environ.get('CAR', 'duster')
other = importlib.import_module(CAR) if CAR != 'duster' else None
OUT = os.path.join(HERE, '.cache', '' if CAR == 'duster' else CAR)
W = C.WHEEL_R + 0.012


def outer(depth):
    """Keep only faces near the skin: nobody can see the backs."""
    return lambda x, y, z: C.skin(x, y, z) > -depth


def liner_keep(x, y, z):
    return C.skin(x, y, z) < -0.014


def tyre17(x, y, z):
    return C.tyre(x, y, z, 0.222)


def tyre18(x, y, z):
    return C.tyre(x, y, z, 0.236)


def wiper_a(x, y, z):
    return C.wiper(x, y, z, -0.56)


def wiper_b(x, y, z):
    return C.wiper(x, y, z, 0.02)


BODY = ((-2.22, 0, 0.22), (2.22, 0.96, 1.72))
NOSE = ((-2.23, 0, 0.25), (-1.62, 0.92, 1.00))
TAIL = ((1.60, 0, 0.34), (2.22, 0.92, 1.68))

# name: (shape, box, grid step, symmetric, faces to keep)
PARTS = {
    'cladding': (C.cladding, ((-2.22, 0, 0.22), (2.22, 0.96, 0.90)), 0.0105, True, None),
    'well_liner': (C.well_liner, ((-1.80, 0.42, 0.02), (1.80, 0.92, 0.80)), 0.0120, True, None),
    'liner': (C.liner, ((-1.00, 0, 0.40), (2.12, 0.90, 1.66)), 0.015, True, liner_keep),
    'lamp_panel': (C.lamp_panel, NOSE, 0.0062, True, outer(0.050)),
    'grille_teeth': (C.grille_teeth, ((-2.20, 0, 0.82), (-1.85, 0.47, 0.95)), 0.0046, True, outer(0.026)),
    'bumper_frame': (C.bumper_frame, NOSE, 0.0070, True, outer(0.034)),
    'lower_grille': (C.lower_grille, ((-2.23, 0, 0.27), (-1.76, 0.72, 0.78)), 0.0050, True, outer(0.050)),
    'vents': (C.vents, ((-2.15, 0.60, 0.52), (-1.70, 0.90, 0.77)), 0.0040, True, outer(0.036)),
    'plate_front': (C.plate_front, ((-2.20, -0.27, 0.55), (-2.14, 0.27, 0.70)), 0.0060, False, None),
    'plate_rear': (C.plate_rear, ((2.03, -0.27, 0.90), (2.13, 0.27, 1.06)), 0.0060, False, None),
    'under_spoiler': (C.under_spoiler, ((1.54, 0, 1.40), (1.84, 0.60, 1.58)), 0.0050, True, None),
    'rear_tread': (C.rear_tread, ((2.02, -0.57, 0.64), (2.17, 0.57, 0.69)), 0.0034, False, outer(0.0)),
    'bumper_ribs': (C.bumper_ribs, ((1.98, -0.66, 0.49), (2.20, 0.66, 0.61)), 0.0040, False, outer(0.010)),
    'mudflaps': (C.mudflaps, ((-0.95, 0.64, 0.20), (1.80, 0.90, 0.44)), 0.0050, True, None),
    'stop_lamp': (C.stop_lamp, ((1.67, -0.21, 1.46), (1.75, 0.21, 1.50)), 0.0030, False, None),
    'rear_frame': (C.rear_frame, ((1.95, 0, 0.42), (2.22, 0.74, 0.67)), 0.0065, True, outer(0.012)),
    'door_grips': (C.door_grips, ((0.95, 0.55, 1.19), (1.08, 0.88, 1.37)), 0.0040, True, None),
    'rails': (C.rails, ((-0.34, 0.50, 1.55), (1.46, 0.68, 1.73)), 0.0075, True, None),
    'mirror': (C.mirror, ((-0.76, 0.76, 1.06), (-0.43, 1.12, 1.28)), 0.0028, False, None),
    'mirror_lower': (C.mirror_lower, ((-0.76, 0.72, 1.06), (-0.43, 1.12, 1.28)), 0.0030, False, None),
    'mirror_lamp': (C.mirror_lamp, ((-0.76, 0.90, 1.13), (-0.43, 1.12, 1.17)), 0.0020, False, None),
    'mirror_glass': (C.mirror_glass, ((-0.66, 0.78, 1.06), (-0.43, 1.12, 1.28)), 0.0030, False, None),
    'handles': (C.handles, ((-0.15, 0.80, 0.92), (0.16, 0.95, 0.99)), 0.0055, True, None),
    'fin': (C.fin, ((1.30, -0.04, 1.57), (1.62, 0.04, 1.71)), 0.0060, False, None),
    'wiper_a': (wiper_a, ((-1.02, -0.60, 1.14), (-0.86, 0.04, 1.23)), 0.0042, False, None),
    'wiper_b': (wiper_b, ((-1.02, -0.02, 1.14), (-0.86, 0.62, 1.23)), 0.0042, False, None),
    'rear_wiper': (C.rear_wiper, ((1.93, -0.10, 1.22), (2.03, 0.31, 1.29)), 0.0048, False, None),
    'seats_front': (C.front_seats, ((-0.36, 0.08, 0.52), (0.62, 0.66, 1.52)), 0.0115, True, None),
    'seats_rear': (C.rear_bench, ((0.56, 0, 0.52), (1.52, 0.68, 1.48)), 0.0130, True, None),
    'dash': (C.dash, ((-1.06, 0, 0.48), (0.22, 0.74, 1.10)), 0.0110, True, None),
    'cabin_floor': (C.cabin_floor, ((-1.00, 0, 0.39), (2.02, 0.78, 0.56)), 0.0200, True, None),
    'steering': (C.steering, ((-0.72, 0.15, 0.74), (-0.38, 0.58, 1.18)), 0.0070, False, None),
    'engine': (C.engine, ((-1.80, -0.70, 0.30), (-1.10, 0.70, 0.96)), 0.0100, False, None),
    'motor': (C.motor, ((-1.44, 0.26, 0.62), (-1.16, 0.51, 0.90)), 0.0062, False, None),
    'battery': (C.battery, ((0.58, -0.53, 0.39), (1.14, 0.53, 0.61)), 0.0100, False, None),
    'cable': (C.cable, ((-1.30, 0.06, 0.37), (0.70, 0.46, 0.70)), 0.0080, False, None),
    'tyre17': (tyre17, ((-W, -0.125, -W), (W, 0.125, W)), 0.0070, False, None),
    'tyre18': (tyre18, ((-W, -0.125, -W), (W, 0.125, W)), 0.0070, False, None),
    'wheel_steel17': (C.wheel_steel17, ((-0.25, -0.11, -0.25), (0.25, 0.115, 0.25)), 0.0038, False, None),
    'wheel_alloy17': (C.wheel_alloy17, ((-0.25, -0.11, -0.25), (0.25, 0.115, 0.25)), 0.0052, False, None),
    'wheel_alloy18': (C.wheel_alloy18, ((-0.26, -0.11, -0.26), (0.26, 0.115, 0.26)), 0.0044, False, None),
    'wheel_facets18': (C.wheel_facets18, ((-0.24, 0.055, -0.24), (0.24, 0.100, 0.24)), 0.0026, False, None),
    'brake': (C.brake, ((-0.17, -0.02, -0.17), (0.17, 0.05, 0.17)), 0.0060, False, None),
    'caliper': (C.caliper, ((0.06, -0.04, -0.10), (0.20, 0.06, 0.10)), 0.0060, False, None),
}

# Panels cut out of the skin: (height above the skin, outline, box, grid step, symmetric, edge depth)
FRONT = ((-2.23, 0, 0.36), (-1.66, 0.92, 1.00))
PANELS = {
    'body_paint': (0, C.body_area, BODY, 0.0105, True, 0.007),
    'bonnet': (0, C.bonnet_area, ((-2.20, 0, 0.90), (-0.86, 0.82, 1.24)), 0.0060, True, 0.007),
    'cowl': (-0.006, C.cowl_area, ((-1.06, 0, 1.06), (-0.70, 0.80, 1.24)), 0.0080, True, 0),
    'roof_paint': (0, C.roof_area, ((-1.05, 0, 1.08), (1.80, 0.86, 1.70)), 0.0105, True, 0.007),
    'frame_black': (-0.003, C.frame_area, ((-0.92, 0.5, 1.05), (1.52, 0.95, 1.60)), 0.009, True, 0.008),
    'glass_side': (-0.008, C.side_glass_area, ((-0.75, 0.5, 1.10), (1.45, 0.90, 1.56)), 0.012, True, 0),
    'glass_front': (-0.004, C.front_glass_area, ((-1.12, 0, 1.10), (0.08, 0.80, 1.62)), 0.012, True, 0),
    'gate_glass': (-0.006, C.rear_glass_area, ((1.60, 0, 1.18), (2.05, 0.66, 1.58)), 0.012, True, 0),
    'sunroof_front': (-0.001, C.sunroof_front_area, ((-0.10, 0, 1.50), (0.62, 0.52, 1.68)), 0.012, True, 0.014),
    'sunroof_rear': (-0.001, C.sunroof_rear_area, ((0.48, 0, 1.50), (1.20, 0.52, 1.68)), 0.012, True, 0.014),
    'gate_paint': (0, C.gate_area, TAIL, 0.0095, True, 0.007),
    'gate_inner': (-0.034, C.gate_inner_area, TAIL, 0.018, True, 0),
    'gate_rim': (-0.003, C.gate_rim_area, ((1.60, 0, 1.18), (2.06, 0.72, 1.64)), 0.009, True, 0.008),
    'gate_band': (0.001, C.gate_band_area, ((1.93, 0, 0.86), (2.16, 0.70, 1.18)), 0.007, True, 0.030),
    'gate_recess': (C.gate_dip, C.gate_recess_area, ((1.93, 0, 0.86), (2.16, 0.70, 1.14)), 0.008, True, 0),
    'drl': (-0.002, C.drl_area, FRONT, 0.0060, True, 0.006),
    'lamp_trim': (-0.004, C.lamp_trim_area, FRONT, 0.0060, True, 0.010),
    'grip_pocket': (-0.0125, C.grip_pocket_area, ((0.93, 0.5, 1.18), (1.15, 0.9, 1.37)), 0.0060, True, 0),
    'lamp_cells': (-0.014, C.cells_area, FRONT, 0.0055, True, 0.010),
    'lamp_cover': (0.0032, C.lamp_cover_area, FRONT, 0.0090, True, 0),
    'name_front': (0.002, C.name_front_area, ((-2.20, -0.43, 0.87), (-1.90, 0.43, 0.94)), 0.0040, False, 0.010),
    'name_rear': (0.005, C.name_rear_area, ((1.98, -0.25, 0.80), (2.16, 0.25, 0.87)), 0.0036, False, 0.006),
    'under_panel': (-0.004, C.under_area, FRONT, 0.010, True, 0),
    'fog_lamps': (-0.006, C.fog_area, FRONT, 0.0070, True, 0.008),
    'fog_back': (-0.018, C.fog_back_area, FRONT, 0.010, True, 0),
    'light_bar': (0.003, C.light_bar_area, ((1.95, 0, 1.10), (2.16, 0.60, 1.16)), 0.0050, True, 0.006),
    'tail_housing': (C.tail_facets, C.tail_housing_area, ((1.62, 0.50, 0.90), (2.16, 0.94, 1.19)), 0.0060, True, 0),
    'tail_lamps': (0.001, C.tail_lamp_area, ((1.78, 0.56, 0.91), (2.16, 0.94, 1.16)), 0.0050, True, 0.007),
    'tail_white': (0.002, C.tail_white_area, ((1.68, 0, 0.99), (2.16, 0.94, 1.13)), 0.0045, True, 0.006),
    'reflectors': (0.010, C.reflector_area, ((1.85, 0.43, 0.39), (2.22, 0.56, 0.45)), 0.0060, True, 0.006),
    'spoiler': ((C.spoiler,), C.spoiler_area, ((1.38, 0, 1.38), (1.86, 0.72, 1.68)), 0.0060, True, 0.014),
    'fins': ((C.fins,), C.fins_area, ((1.58, 0.44, 1.19), (1.99, 0.72, 1.54)), 0.0050, True, 0.085),
    'door_badge': (0.004, C.badge_area, ((-0.92, 0.70, 0.84), (-0.57, 0.95, 1.01)), 0.0080, True, 0.006),
    'handle_cups': (0.0012, C.cup_area, ((-0.08, 0.80, 0.89), (0.10, 0.92, 1.00)), 0.0070, True, 0),
}

EXTRA = {}
if other:
    other.recipes(PARTS, PANELS, EXTRA)
import shared
shared.recipes(PARTS, PANELS, EXTRA)


def surface_of(name):
    """The shape whose slope gives this part its shading."""
    if name in PANELS:
        up = PANELS[name][0]
        if isinstance(up, tuple):  # a surface of its own, not the skin
            return up[0]
        return (lambda x, y, z: C.skin(x, y, z) - up(x, y, z)) if callable(up) else (lambda x, y, z: C.skin(x, y, z) - up)
    return PARTS[name][0]


def build(name):
    t = time.time()
    if name in PANELS:
        _, area, (lo, hi), h, mirror, _ = PANELS[name]
        f = surface_of(name)
        v, q = sdf.mesh(f, lo, hi, h, mirror)
        q = sdf.clip(v, np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]), area, f)
        v, q = q
        if name in shared.INNER:
            q = q[:, ::-1]
    else:
        f, (lo, hi), h, mirror, keep, *split = PARTS[name]
        v, q = sdf.mesh(f, lo, hi, h, mirror, keep)
        if split:  # one shape in two materials: this is the side where split[0] is negative
            v, q = sdf.clip(v, np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]), split[0], f)
    np.savez(os.path.join(OUT, name + '.npz'), v=v.astype(np.float32), q=q.astype(np.int32))
    return name, len(q), round(time.time() - t, 1)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    names = sys.argv[1].split(',') if len(sys.argv) > 1 else list(PARTS) + list(PANELS)
    # biggest jobs first, so the workers finish together
    spec = {n: PANELS[n][2:4] if n in PANELS else PARTS[n][1:3] for n in names}
    size = {n: np.prod((np.array(b[1]) - b[0]) / h) for n, (b, h) in spec.items()}
    names.sort(key=lambda n: -size[n])
    t0 = time.time()
    bad = []
    with ProcessPoolExecutor(4) as ex:
        jobs = {n: ex.submit(build, n) for n in names}
        done = []
        for n, j in jobs.items():
            try:
                done.append(j.result())
            except Exception as e:
                bad.append(n)
                print('FAILED', n, repr(e))
    v, q = C.seams()
    np.savez(os.path.join(OUT, 'seams.npz'), v=v.astype(np.float32), q=q.astype(np.int32))
    done.sort(key=lambda d: -d[2])
    print('slowest', done[:5])
    print('quads', sum(d[1] for d in done), 'parts', len(done), 'in', round(time.time() - t0, 1), 's')
    sys.exit(bool(bad))
