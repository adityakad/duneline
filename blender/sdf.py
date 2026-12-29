"""Small signed-distance toolkit and a dual-contouring mesher, in plain numpy.

A shape is a function f(x, y, z) that is negative inside. Meshing places each vertex from the
surface's own slope, so curves stay smooth and cut edges stay sharp.
"""
import hashlib
import os

import numpy as np

# ---------- 2D and 3D pieces ----------

def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def rmax(a, b, r):
    """Intersection with a rounded edge of radius r."""
    return np.minimum(np.maximum(a, b), -r) + np.hypot(np.maximum(a + r, 0), np.maximum(b + r, 0))


def rmin(a, b, r):
    """Union with a filleted inside corner of radius r."""
    return -rmax(-a, -b, r)


def cut(a, b, r=0.0):
    """a with b removed."""
    return rmax(a, -b, r) if r else np.maximum(a, -b)


def box(x, y, z, c, h, r=0.0):
    qx, qy, qz = np.abs(x - c[0]) - h[0] + r, np.abs(y - c[1]) - h[1] + r, np.abs(z - c[2]) - h[2] + r
    out = np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2 + np.maximum(qz, 0) ** 2)
    return out + np.minimum(np.maximum(np.maximum(qx, qy), qz), 0) - r


def box2(u, v, c, h, r=0.0):
    qu, qv = np.abs(u - c[0]) - h[0] + r, np.abs(v - c[1]) - h[1] + r
    return np.hypot(np.maximum(qu, 0), np.maximum(qv, 0)) + np.minimum(np.maximum(qu, qv), 0) - r


def capsule(x, y, z, a, b, r):
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b - a
    t = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1] + (z - a[2]) * d[2]) / d.dot(d), 0, 1)
    return np.sqrt((x - a[0] - t * d[0]) ** 2 + (y - a[1] - t * d[1]) ** 2 + (z - a[2] - t * d[2]) ** 2) - r


def rot(u, v, deg):
    c, s = np.cos(np.radians(deg)), np.sin(np.radians(deg))
    return c * u + s * v, -s * u + c * v


def fillet(points, radii, steps=7):
    """Round each corner of a closed polygon."""
    p = np.asarray(points, float)
    n = len(p)
    radii = np.broadcast_to(np.asarray(radii, float), (n,))
    out = []
    for i in range(n):
        a, b, c = p[i - 1], p[i], p[(i + 1) % n]
        u, v = a - b, c - b
        lu, lv = np.linalg.norm(u), np.linalg.norm(v)
        u, v = u / lu, v / lv
        half = np.arccos(np.clip(u.dot(v), -1, 1)) / 2
        if radii[i] <= 0 or half > np.pi / 2 - 0.01:
            out.append(b)
            continue
        t = min(radii[i] / np.tan(half), lu * 0.48, lv * 0.48)
        for s in np.linspace(0, 1, steps):
            out.append((1 - s) ** 2 * (b + u * t) + 2 * s * (1 - s) * b + s * s * (b + v * t))
    return np.array(out)


def polygon(px, pz, poly):
    """Exact distance to a closed polygon."""
    px, pz = np.broadcast_arrays(px, pz)
    shape = px.shape
    x, z = px.ravel(), pz.ravel()
    best = np.full(x.shape, 1e9)
    inside = np.zeros(x.shape, bool)
    for (ax, az), (bx, bz) in zip(poly, np.roll(poly, -1, axis=0)):
        ex, ez = bx - ax, bz - az
        wx, wz = x - ax, z - az
        t = np.clip((wx * ex + wz * ez) / (ex * ex + ez * ez + 1e-12), 0, 1)
        best = np.minimum(best, (wx - ex * t) ** 2 + (wz - ez * t) ** 2)
        crosses = (az > z) != (bz > z)
        if ez != 0:
            inside ^= crosses & (x < ex * (z - az) / ez + ax)
    d = np.sqrt(best)
    return np.where(inside, -d, d).reshape(shape)


class Table2D:
    """A 2D distance field sampled once, then looked up. Keeps big shapes quick."""

    def __init__(self, fn, u0, u1, v0, v1, step, key=None):
        """key: the outline fn is made from. With it, the table is kept on disk for the next run."""
        self.u0, self.v0, self.step = u0, v0, step
        kept = None
        if key is not None:
            name = hashlib.sha1(np.asarray(key, float).tobytes() + repr((u0, u1, v0, v1, step)).encode()).hexdigest()
            kept = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.cache', 'tables', name + '.npy')
            if os.path.exists(kept):
                self.t = np.load(kept)
                return
        u = np.arange(u0, u1 + step, step)
        v = np.arange(v0, v1 + step, step)
        self.t = np.concatenate([fn(c[:, None], v[None, :]) for c in np.array_split(u, 24)]).astype(np.float32)
        if kept:
            os.makedirs(os.path.dirname(kept), exist_ok=True)
            np.save(f'{kept}.{os.getpid()}.npy', self.t)
            os.replace(f'{kept}.{os.getpid()}.npy', kept)

    def __call__(self, u, v):
        a, b = (u - self.u0) / self.step, (v - self.v0) / self.step
        a = np.clip(a, 0, self.t.shape[0] - 1.001)
        b = np.clip(b, 0, self.t.shape[1] - 1.001)
        i, j = a.astype(np.int32), b.astype(np.int32)
        fa, fb = a - i, b - j
        t = self.t
        return ((t[i, j] * (1 - fa) + t[i + 1, j] * fa) * (1 - fb)
                + (t[i, j + 1] * (1 - fa) + t[i + 1, j + 1] * fa) * fb)


def spline(p, step=0.012):
    """A curve with no sudden change of bend, through every point (first column rising or falling)."""
    p = np.asarray(p, float)
    t = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
    h, n = np.diff(t), len(t)
    A, b = np.eye(n), np.zeros((n, p.shape[1]))
    for i in range(1, n - 1):
        A[i, i - 1:i + 2] = h[i - 1], 2 * (h[i - 1] + h[i]), h[i]
        b[i] = 6 * ((p[i + 1] - p[i]) / h[i] - (p[i] - p[i - 1]) / h[i - 1])
    # the bend at each end carries on from its neighbour
    A[0, 1] = A[-1, -2] = -1
    m = np.linalg.solve(A, b)
    u = np.linspace(0, t[-1], int(t[-1] / step) + 2)
    i = np.clip(np.searchsorted(t, u, side='right') - 1, 0, n - 2)
    a, c, k = (t[i + 1] - u)[:, None], (u - t[i])[:, None], h[i][:, None]
    return (m[i] * a ** 3 + m[i + 1] * c ** 3) / (6 * k) + (p[i] / k - m[i] * k / 6) * a + (p[i + 1] / k - m[i + 1] * k / 6) * c


class Curve:
    """A smooth curve through (t, value) points, with its slope."""

    def __init__(self, pts, blur=0.012, step=0.001, smooth=False):
        if smooth:
            pts = spline(pts, 0.004)
        t, v = np.array(pts, float).T
        self.t = np.arange(t[0], t[-1] + step, step)
        raw = np.interp(self.t, t, v)
        n = max(3, int(blur / step) * 2 + 1)
        k = np.hanning(n + 2)[1:-1]
        k /= k.sum()
        pad = np.pad(raw, n // 2, mode='edge')
        self.v = np.convolve(pad, k, 'valid')
        self.d = np.gradient(self.v, step)

    def __call__(self, t):
        return np.interp(t, self.t, self.v)

    def slope(self, t):
        return np.interp(t, self.t, self.d)


# ---------- meshing ----------

def gradient(f, p, e=0.0012):
    g = np.empty_like(p)
    for a in range(3):
        q, r = p.copy(), p.copy()
        q[:, a] += e
        r[:, a] -= e
        g[:, a] = f(q[:, 0], q[:, 1], q[:, 2]) - f(r[:, 0], r[:, 1], r[:, 2])
    return g / (2 * e)


def _unit(v):
    return v / (np.linalg.norm(v, axis=1, keepdims=True) + 1e-12)


def _moved(p, axis, value):
    """Points with one coordinate replaced, each along its own axis."""
    q = p.copy()
    q[np.arange(len(p)), axis] = value
    return q


def _sample(f, xs, ys, zs, block=14):
    """Sample f on a grid, but only finely where the surface could be."""
    F = np.empty((len(xs), len(ys), len(zs)), np.float32)
    h = xs[1] - xs[0]
    reach = 1.5 * h * block * np.sqrt(3) / 2 + h
    for i in range(0, len(xs), block):
        for j in range(0, len(ys), block):
            bx, by = xs[i:i + block], ys[j:j + block]
            zc = np.array([zs[k:k + block].mean() for k in range(0, len(zs), block)])
            mid = f(np.full_like(zc, bx.mean()), np.full_like(zc, by.mean()), zc)
            for n, k in enumerate(range(0, len(zs), block)):
                bz = zs[k:k + block]
                if abs(mid[n]) > reach:
                    F[i:i + block, j:j + block, k:k + block] = mid[n]
                else:
                    X, Y, Z = np.meshgrid(bx, by, bz, indexing='ij')
                    F[i:i + block, j:j + block, k:k + block] = f(X.ravel(), Y.ravel(), Z.ravel()).reshape(X.shape)
    return F


def mesh(f, lo, hi, h, mirror=False, keep=None):
    """Mesh f inside the box lo..hi. Returns (vertices, quads).

    mirror: f is symmetric in y. Only y >= 0 is meshed, then reflected with a welded seam.
    keep:   optional test on face centres, to drop faces nobody can see.
    """
    lo, hi = np.array(lo, float), np.array(hi, float)
    if mirror:
        lo[1] = -h / 2
    axes = [np.arange(lo[a], hi[a] + h, h) for a in range(3)]
    F = _sample(f, *axes)
    inside = F < 0
    count = sum(inside[i:F.shape[0] - 1 + i, j:F.shape[1] - 1 + j, k:F.shape[2] - 1 + k].astype(np.int8)
                for i in (0, 1) for j in (0, 1) for k in (0, 1))
    cells = np.argwhere((count > 0) & (count < 8))
    if not len(cells):
        raise ValueError('nothing to mesh: the shape misses the grid')
    index = np.full(count.shape, -1, np.int32)
    index[tuple(cells.T)] = np.arange(len(cells))

    # Where the surface crosses each cell edge, and which way it faces there
    ata = np.zeros((len(cells), 3, 3))
    atb = np.zeros((len(cells), 3))
    mean = np.zeros((len(cells), 3))
    hits = np.zeros(len(cells))
    origin = lo + cells * h
    crossings = []
    for a in range(3):
        b, c = [d for d in range(3) if d != a]
        for ob in (0, 1):
            for oc in (0, 1):
                s = cells.copy()
                s[:, b] += ob
                s[:, c] += oc
                e = s.copy()
                e[:, a] += 1
                f0, f1 = F[tuple(s.T)], F[tuple(e.T)]
                hit = np.nonzero((f0 < 0) != (f1 < 0))[0]
                t = f0[hit] / (f0[hit] - f1[hit])
                p = lo + s[hit] * h
                p[:, a] += t * h
                crossings.append((hit, p))
    where = np.concatenate([c[0] for c in crossings])
    pts = np.concatenate([c[1] for c in crossings])
    # near a sharp edge the shape doesn't change evenly along the grid line, so close in on the true crossing
    way = np.concatenate([np.full(len(c[0]), i // 4) for i, c in enumerate(crossings)])
    base = origin[where][np.arange(len(where)), way]
    a0, a1 = base.copy(), base + h
    f0 = f(*_moved(pts, way, a0).T)
    f1 = f(*_moved(pts, way, a1).T)
    good, first = (f0 < 0) != (f1 < 0), pts  # a face lying right on a grid line needs no search
    for _ in range(5):
        t = np.clip(f0 / np.where(f0 == f1, 1, f0 - f1), 0.08, 0.92)
        at = a0 + (a1 - a0) * t
        fm = f(*_moved(pts, way, at).T)
        same = (fm < 0) == (f0 < 0)
        a0, f0 = np.where(same, at, a0), np.where(same, fm, f0)
        a1, f1 = np.where(same, a1, at), np.where(same, f1, fm)
    pts = np.where(good[:, None], _moved(pts, way, a0 + (a1 - a0) * np.clip(f0 / np.where(f0 == f1, 1, f0 - f1), 0, 1)), first)
    nor = _unit(gradient(f, pts, 0.0004))
    np.add.at(mean, where, pts)
    np.add.at(hits, where, 1)
    mean /= hits[:, None]
    rel = pts - mean[where]
    np.add.at(ata, where, nor[:, :, None] * nor[:, None, :])
    np.add.at(atb, where, nor * np.sum(nor * rel, axis=1, keepdims=True))
    verts = mean + np.linalg.solve(ata + np.eye(3) * 0.008, atb[:, :, None])[:, :, 0]
    verts = np.clip(verts, origin - h * 0.30, origin + h * 1.30)
    if mirror:
        verts[cells[:, 1] == 0, 1] = 0.0

    quads = []
    for a in range(3):
        b, c = (a + 1) % 3, (a + 2) % 3
        s0 = [slice(None)] * 3
        s1 = [slice(None)] * 3
        s0[a], s1[a] = slice(0, -1), slice(1, None)
        A, B = inside[tuple(s0)], inside[tuple(s1)]
        e = np.argwhere(A != B)
        ok = (e[:, b] > 0) & (e[:, c] > 0) & (e[:, b] < count.shape[b]) & (e[:, c] < count.shape[c])
        e = e[ok]
        ring = []
        for db, dc in ((-1, -1), (0, -1), (0, 0), (-1, 0)):
            q = e.copy()
            q[:, b] += db
            q[:, c] += dc
            ring.append(index[tuple(q.T)])
        q = np.stack(ring, axis=1)
        flip = ~A[tuple(e.T)]
        q[flip] = q[flip][:, ::-1]
        quads.append(q)
    quads = np.concatenate(quads)
    quads = quads[(quads >= 0).all(axis=1)]
    if mirror:
        quads = quads[~(verts[quads][:, :, 1] <= 1e-9).all(axis=1)]
    if keep is not None:
        mid = verts[quads].mean(axis=1)
        quads = quads[keep(mid[:, 0], mid[:, 1], mid[:, 2])]
    if mirror:
        seam = verts[:, 1] <= 1e-9
        other = np.where(seam, np.arange(len(verts)), np.cumsum(~seam) - 1 + len(verts))
        verts = np.concatenate([verts, verts[~seam] * [1, -1, 1]])
        quads = np.concatenate([quads, other[quads][:, ::-1]])
    used = np.unique(quads)
    remap = np.zeros(len(verts), np.int64)
    remap[used] = np.arange(len(used))
    return verts[used], remap[quads]


def corner_normals(f, verts, corners, centres, smooth=False):
    """Normal for each face corner, read just inside its own face so sharp edges stay sharp. On a rounded part the slope right at the point is truer."""
    p = verts[corners]
    d = centres - p
    length = np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
    own = _unit(gradient(f, p + d / length * np.minimum(length * 0.4, 0.004), 0.0012 if smooth else 0.0005))
    if not smooth:
        return own
    here = _unit(gradient(f, verts, 0.0009))[corners]
    return np.where(np.sum(own * here, axis=1, keepdims=True) > 0.90, here, own)


def clip(v, tris, area, surface, rounds=4):
    """Cut a mesh along area = 0 and keep the negative side. The new edge follows the outline exactly."""
    s = area(v[:, 0], v[:, 1], v[:, 2])
    inside = s < 0
    n = inside[tris].sum(1)
    out = [tris[n == 3]]
    cut_ = tris[(n == 1) | (n == 2)]
    if len(cut_):
        odd = np.where(inside[cut_].sum(1) == 1, inside[cut_].argmax(1), (~inside[cut_]).argmax(1))
        a, b, c = (cut_[np.arange(len(cut_)), (odd + k) % 3] for k in range(3))
        edges = np.sort(np.concatenate([np.stack([a, b], 1), np.stack([a, c], 1)]), axis=1)
        uniq, back = np.unique(edges, axis=0, return_inverse=True)
        back = back.ravel()
        p, q = v[uniq[:, 0]].copy(), v[uniq[:, 1]].copy()
        sp, sq = s[uniq[:, 0]].copy(), s[uniq[:, 1]].copy()
        m = p
        for _ in range(rounds):
            t = np.clip(sp / (sp - sq), 0.02, 0.98)[:, None]
            m = p + (q - p) * t
            sm = area(m[:, 0], m[:, 1], m[:, 2])
            same = (sm < 0) == (sp < 0)
            p, sp = np.where(same[:, None], m, p), np.where(same, sm, sp)
            q, sq = np.where(same[:, None], q, m), np.where(same, sq, sm)
        for _ in range(2):
            g = gradient(surface, m)
            m = m - g * (surface(m[:, 0], m[:, 1], m[:, 2]) / (np.sum(g * g, 1) + 1e-9))[:, None]
        seam = (np.abs(v[uniq[:, 0], 1]) < 1e-9) & (np.abs(v[uniq[:, 1], 1]) < 1e-9)
        m[seam, 1] = 0
        base = len(v)
        ab, ac = back[:len(a)] + base, back[len(a):] + base
        v = np.concatenate([v, m])
        one = inside[a]
        out.append(np.stack([a, ab, ac], 1)[one])
        out.append(np.stack([ab, b, c], 1)[~one])
        out.append(np.stack([ab, c, ac], 1)[~one])
    tris = np.concatenate(out)
    x, y, z = v[tris[:, 0]], v[tris[:, 1]], v[tris[:, 2]]
    tris = tris[np.linalg.norm(np.cross(y - x, z - x), axis=1) > 1e-10]
    used = np.unique(tris)
    remap = np.zeros(len(v), np.int64)
    remap[used] = np.arange(len(used))
    return v[used], remap[tris]
