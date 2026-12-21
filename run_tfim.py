"""Four-layer TFIM replay kernels used in Table 5(b)."""

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import json
import math
import os
from pathlib import Path
from time import perf_counter

for name in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np

HERE = Path(__file__).resolve().parent
CONFIG = json.loads((HERE / "protocol.json").read_text(encoding="utf-8"))["tfim"]


def rotations(params):
    a, b, c = np.moveaxis(params, -1, 0)
    phase = np.exp(0.5j * np.stack([-(a+c), a-c, -a+c, a+c], axis=-1))
    cosine, sine = np.cos(b / 2), np.sin(b / 2)
    matrix = phase * np.stack([cosine, -sine, sine, cosine], axis=-1)
    db = 0.5 * phase * np.stack([-sine, -cosine, cosine, -sine], axis=-1)
    return matrix, db


class Ring:
    """Exact local-gate state-vector simulation, applying CNOTs in circuit order."""

    def __init__(self, n, depth):
        self.n, self.depth = n, depth
        self.ids = tuple((layer * 2*n + wire) for layer in range(depth) for wire in range(n))
        basis = np.arange(2**n)
        masks = 1 << np.arange(n-1, -1, -1)
        self.pairs = [(basis[(basis & mask) == 0], basis[(basis & mask) != 0]) for mask in masks]
        self.ring = basis
        for wire, mask in enumerate(masks):
            self.ring = self.ring[np.where(basis & mask, basis ^ masks[(wire+1) % n], basis)]
        self.ring_inverse = np.argsort(self.ring)
        signs = 1 - 2 * ((basis[:, None] & masks) != 0)
        self.diag = -CONFIG["J"] * (signs * np.roll(signs, -1, axis=1)).sum(axis=1)
        self.flips = basis[None, :] ^ masks[:, None]
        self.initial = np.zeros(2**n, dtype=np.complex128)
        self.initial[0] = 1

    def apply(self, state, matrix, wire):
        u, v = self.pairs[wire]
        a, b = state[u], state[v]
        out = np.empty_like(state)
        out[u] = matrix[0]*a + matrix[1]*b
        out[v] = matrix[2]*a + matrix[3]*b
        return out

    def hamiltonian(self, state):
        return self.diag * state - CONFIG["h"] * state[self.flips].sum(axis=0)

    def energy(self, state):
        return float(np.vdot(state, self.hamiltonian(state)).real)

    def forward(self, matrices, mask, backward=False):
        state = self.initial
        before = []
        for layer in range(self.depth):
            for wire in range(self.n):
                if backward:
                    before.append(state)
                if mask[layer, wire]:
                    state = self.apply(state, matrices[layer, wire], wire)
            state = state[self.ring]
        return state, before

    def gradient(self, params, mask):
        matrix, db = rotations(params)
        state, before = self.forward(matrix, mask, backward=True)
        adjoint = self.hamiltonian(state)
        result = np.zeros_like(params)
        da_factors = np.array([-0.5j, 0.5j, -0.5j, 0.5j])
        dc_factors = np.array([-0.5j, -0.5j, 0.5j, 0.5j])
        for layer in range(self.depth-1, -1, -1):
            adjoint = adjoint[self.ring_inverse]
            for wire in range(self.n-1, -1, -1):
                if not mask[layer, wire]:
                    continue
                u, v = self.pairs[wire]
                saved = before[layer*self.n + wire]
                x, y, adj_x, adj_y = saved[u], saved[v], adjoint[u], adjoint[v]
                evals = np.array([np.vdot(adj_x, x), np.vdot(adj_x, y), np.vdot(adj_y, x), np.vdot(adj_y, y)])
                gate = matrix[layer, wire]
                result[layer, wire] = 2 * np.real([
                    np.dot(da_factors * gate, evals),
                    np.dot(db[layer, wire], evals),
                    np.dot(dc_factors * gate, evals),
                ])
                adjoint = self.apply(adjoint, gate.conj()[[0, 2, 1, 3]], wire)
        return result

    def mask(self, deleted):
        return np.array([i not in deleted for i in self.ids]).reshape(self.depth, self.n)

    def output(self, matrices, deleted):
        return self.forward(matrices, self.mask(deleted))[0]

    def q1_scan(self, matrices, delta, count):
        state, deleted, distances, inspected = self.initial, [], [], 0
        for d in range(self.depth):
            for w in range(self.n):
                if len(deleted) == count:
                    return deleted, distances, inspected
                advanced = self.apply(state, matrices[d, w], w)
                distance = trace_distance(state, advanced)
                inspected += 1
                if distance <= delta / 2 + 1e-12:
                    deleted.append(2*self.n*d+w)
                    distances.append(distance)
                else:
                    state = advanced
            state = state[self.ring]
        return deleted, distances, inspected


def trace_distance(a, b):
    return math.sqrt(max(0.0, 1.0 - min(1.0, abs(np.vdot(a, b)))**2))


def audit(ring, matrices, deleted, original):
    """Use ordered hybrid endpoints for each certificate, including probe circuits."""
    ordered = sorted(deleted)
    states = [original] + [ring.output(matrices, ordered[:k]) for k in range(1, len(ordered)+1)]
    single = [trace_distance(a, b) for a,b in zip(states[:-1], states[1:])]
    pair = [trace_distance(states[k], states[min(k+2, len(ordered))]) for k in range(0, len(ordered), 2)]
    endpoint = trace_distance(original, states[-1])
    gate_bound = min(1.0, sum(single))
    pair_bound = math.sin(min(math.pi/2, sum(math.asin(min(1.0, d)) for d in pair)))
    assert endpoint <= pair_bound + 1e-7 and pair_bound <= gate_bound + 1e-7
    return dict(trace_distance=endpoint, gate_bound=gate_bound, pair_angle_bound=pair_bound,
                single_distances=single, pair_distances=pair, energy_immediate=ring.energy(states[-1]))


