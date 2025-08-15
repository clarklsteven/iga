from __future__ import annotations
from typing import List
from data_types import Point, Segment
import math

def ring_points(cx: float, cy: float, r: float, n: int, phase: float = -math.pi/2) -> List[Point]:
    """n equally spaced points on a circle (CCW). phase rotates (radians)."""
    step = 2 * math.pi / n
    return [(cx + r * math.cos(phase + i * step),
             cy + r * math.sin(phase + i * step)) for i in range(n)]

def star_paths(n: int, k: int) -> List[List[int]]:
    """
    Return index cycles for the {n,k} star.
    If gcd(n,k)=1 -> one cycle visiting all n vertices.
    Else returns multiple disjoint cycles.
    """
    if not (1 <= k <= n // 2):
        raise ValueError("k should be in [1, floor(n/2)]. k=1 is the regular polygon.")
    paths: List[List[int]] = []
    seen = [False] * n
    for start in range(n):
        if seen[start]:
            continue
        path = []
        i = start
        while not seen[i]:
            path.append(i)
            seen[i] = True
            i = (i + k) % n
        paths.append(path)
    return paths

def star_segments(cx: float, cy: float, r: float, n: int, k: int, phase: float=-math.pi/2) -> list[Segment]:
    """Return the straight segments that make up the {n,k} star."""
    pts = ring_points(cx, cy, r, n, phase)
    segs: list[Segment] = []
    for cyc in star_paths(n, k):
        for a, b in zip(cyc, cyc[1:]+cyc[:1]):  # close the loop
            segs.append((pts[a], pts[b]))
    return segs

