"""3D membranes: kernel driver and geometry audit for the m-series studies.

The observers here only read stored frames. Nothing in the kernel knows what a membrane,
an inside or a boundary is; those are measured afterwards.
"""
import json
import shutil
import subprocess
import tempfile
from functools import lru_cache
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

SRC = Path(__file__).with_name('membrane3d.cpp')


@lru_cache
def solver():
    folder = Path(tempfile.mkdtemp(prefix='membrane3d-'))
    exe = folder / 'membrane3d'
    for cxx in ('g++', 'clang++', 'c++'):
        if shutil.which(cxx):
            subprocess.run([cxx, '-O3', '-march=native', '-ffast-math', '-fopenmp-simd', '-std=c++17',
                            str(SRC), '-o', str(exe)], check=True)
            return exe
    raise RuntimeError('a C++17 compiler is required')


def simulate(path, **params):
    """Run the kernel, writing raw frames to `path`."""
    resume = 'ckpt' in params and Path(path).exists() and Path(params['ckpt']).exists()
    with open(path, 'r+b' if resume else 'wb') as fh:
        subprocess.run([str(solver())] + [f'{k}={v}' for k, v in params.items()], stdout=fh, check=True)
    return read(path)


def read(path):
    raw, o, out = Path(path).read_bytes(), 0, []
    while o + 64 <= len(raw):
        nl, ns, fuel, _ = np.frombuffer(raw, 'i4', 4, o)
        d = np.frombuffer(raw, 'f8', 6, o + 16)
        o += 64
        if o + 8 * nl + 12 * (3 * nl + ns) > len(raw):
            break
        ids = np.frombuffer(raw, 'i8', nl, o)
        o += 8 * nl
        x = np.frombuffer(raw, 'f4', 3 * (3 * nl + ns), o).reshape(-1, 3)
        o += 12 * (3 * nl + ns)
        out.append(dict(t=d[0], energy=d[1], fuel=int(fuel), flux=d[2:].copy(), ids=ids.copy(),
                        lip=x[:3 * nl].reshape(-1, 3, 3).copy(), sol=x[3 * nl:].copy()))
    return out


def image(d, L):
    return d - L * np.rint(d / L)


def aggregates(lip, L, reach=1.6):
    """Cluster labels from tail-tail contacts."""
    n = len(lip)
    pairs = cKDTree(lip[:, 1:].reshape(-1, 3) % L, boxsize=L).query_pairs(reach, output_type='ndarray') // 2
    g = csr_matrix((np.ones(len(pairs)), tuple(pairs.T)), shape=(n, n))
    return connected_components(g, directed=False)[1]


def cavity(lip, L, probe=1.3, h=.8):
    """Volume of space cut off from the outside by this aggregate, and a mask of it.

    A voxel is free if a probe of radius `probe` centred there touches no bead. Free voxels are
    joined through the periodic faces; every free region except the largest is enclosed.
    """
    m = int(np.ceil(L / h))
    grid = (np.indices((m,) * 3).reshape(3, -1).T + .5) * L / m
    free = (cKDTree(lip.reshape(-1, 3) % L, boxsize=L).query(grid, distance_upper_bound=probe)[0] > probe).reshape((m,) * 3)
    lab, k = ndi.label(free)
    edges = []
    for ax in range(3):
        a, b = np.take(lab, 0, ax).ravel(), np.take(lab, -1, ax).ravel()
        edges.append(np.c_[a, b][(a > 0) & (b > 0)])
    e = np.concatenate(edges) if edges else np.zeros((0, 2), int)
    root = connected_components(csr_matrix((np.ones(len(e)), tuple(e.T)), shape=(k + 1,) * 2), directed=False)[1]
    lab = np.where(lab > 0, root[lab] + 1, 0)
    size = np.bincount(lab.ravel())
    size[0] = 0
    outer = size.argmax()
    inner = size.copy()
    inner[outer] = 0
    best = inner.argmax() if inner.max() else -1
    return inner.max() * (L / m) ** 3, lab == best


def describe(frame, L):
    lab = aggregates(frame['lip'], L)
    size = np.bincount(lab)
    big = lab == size.argmax()
    vol, _ = cavity(frame['lip'][big], L)
    return dict(t=frame['t'], n=len(lab), largest=size.max() / len(lab), aggregates=int((size >= 20).sum()), lumen=vol)


def clean_lumen(n):
    """Lumen volume of a clean vesicle of n lipids (fit to unreacted vesicles of 700-3700 lipids, T = 1.2)."""
    return max(1., .3521 * np.sqrt(n) - 5.990) ** 3


def centres(lip, L):
    return lip[:, :1] [:, 0] + image(lip[:, 1:] - lip[:, :1], L).sum(1) / 3


def neighbours_kept(a, b, L, k=6):
    """Share of each lipid's k nearest lipids that are still among its k nearest later on."""
    common, ia, ib = np.intersect1d(a['ids'], b['ids'], return_indices=True)
    if len(common) < k + 2:
        return np.nan
    near = []
    for f, i in ((a, ia), (b, ib)):
        c = centres(f['lip'][i], L) % L
        near.append(cKDTree(c, boxsize=L).query(c, k + 1)[1][:, 1:])
    return float(np.mean([len(set(p) & set(q)) / k for p, q in zip(*near)]))


def directions(n=200):
    i = np.arange(n) + .5
    z, p = 1 - 2 * i / n, i * np.pi * (3 - np.sqrt(5))
    s = np.sqrt(1 - z * z)
    return np.c_[s * np.cos(p), s * np.sin(p), z]


def enclosed(points, lip, L, reach=14., width=1.3, need=.97):
    """Is each point surrounded? Looks out along 200 directions for a tail bead of this aggregate."""
    tails, dirs = lip[:, 1:].reshape(-1, 3), directions()
    out = []
    for p in points:
        d = image(tails - p, L)
        r = np.linalg.norm(d, axis=1)
        d, r = d[(r < reach) & (r > .5)], r[(r < reach) & (r > .5)]
        if len(r) < 50:
            out.append(False)
            continue
        along = d @ dirs.T
        off2 = r[:, None] ** 2 - along ** 2
        out.append(((along > 0) & (off2 < width ** 2)).any(0).mean() >= need)
    return np.array(out, bool)


def state(frame, L):
    """Everything the studies read off one frame."""
    lab = aggregates(frame['lip'], L)
    big = lab == np.bincount(lab).argmax()
    body = frame['lip'][big]
    return dict(t=float(frame['t']), lipids=len(lab), body=int(big.sum()), lumen=float(cavity(body, L)[0]),
                solutes_in=int(enclosed(frame["sol"], body, L, reach=L / 2).sum()) if len(frame['sol']) else 0,
                solutes=len(frame['sol']), made=float(frame['flux'][0]), unmade=float(frame['flux'][1]),
                waste_in=float(frame['flux'][2]), waste_out=float(frame['flux'][3]),
                original=int((frame['ids'] < frame.get('n0', len(lab))).sum()))


# ---- process-bigraph adapter --------------------------------------------------------------
from process_bigraph import Composite, Process  # noqa: E402

BASE = dict(wc=1.6, T=1.1, dt=.01, every=5000)


def initial(path='', **params):
    """A one-step composite: the batch kernel writes frames to `path` and returns the final state."""
    return {'summary': {}, 'run': {'_type': 'process', 'address': 'local:Membrane3D',
                                   'config': {'path': str(path), 'params': json.dumps({**BASE, **params})},
                                   'inputs': {}, 'outputs': {'summary': ['summary']}}}


class Membrane3D(Process):
    config_schema = {'path': 'string', 'params': 'string'}  # params is JSON

    def inputs(self):
        return {}

    def outputs(self):
        return {'summary': 'map[float]'}

    def update(self, state_in, interval):
        p = json.loads(self.config['params'])
        frames = simulate(self.config['path'], **p)
        return {'summary': {k: float(v) for k, v in state(frames[-1], p['box']).items()}}


def run(path, core, **params):
    """Run through the Composite; return every stored frame."""
    Composite({'state': initial(path, **params)}, core=core).run(1)
    return read(path)
