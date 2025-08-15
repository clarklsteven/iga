from __future__ import annotations
from data_types import Point, Segment, SubSeg

def _q(p: Point, q: float=1e-6) -> tuple[int,int]:
    # quantise for stable hashing
    return (int(round(p[0]/q)), int(round(p[1]/q)))

def dedupe_segments(segs: list[Segment], tol: float=1e-6) -> list[Segment]:
    """Drop exact/near-duplicate segments regardless of direction."""
    seen = set()
    out: list[Segment] = []
    for a,b in segs:
        key = tuple(sorted((_q(a,tol), _q(b,tol))))
        if key in seen: 
            continue
        seen.add(key)
        out.append((a,b))
    return out

# ---- segment ⟂ segment (proper, bounded segments) ----
def seg_intersection(a: Point, b: Point, c: Point, d: Point, eps: float = 1e-9):
    """Return (x,y, ta, tb) where ta,tb are parameters along AB and CD in [0,1], or None if no proper hit.
       Collinear overlaps are ignored (treated as no single intersection)."""
    ax, ay = a; bx, by = b; cx, cy = c; dx, dy = d
    r_x, r_y = bx - ax, by - ay
    s_x, s_y = dx - cx, dy - cy
    rxs = r_x * s_y - r_y * s_x
    qmpx, qmpy = cx - ax, cy - ay
    if abs(rxs) < eps:
        # parallel or collinear -> skip (you can special-case if you want to split at shared endpoints)
        return None
    t = (qmpx * s_y - qmpy * s_x) / rxs
    u = (qmpx * r_y - qmpy * r_x) / rxs
    if -eps <= t <= 1 + eps and -eps <= u <= 1 + eps:
        x = ax + t * r_x
        y = ay + t * r_y
        # clamp to [0,1]
        t = max(0.0, min(1.0, t))
        u = max(0.0, min(1.0, u))
        return (x, y, t, u)
    return None

# ---- split a set of segments at all pairwise intersections ----
from dataclasses import dataclass

def split_segments_at_intersections(segs: list[Segment], eps: float = 1e-9,
                                    min_len: float = 1e-3) -> list[SubSeg]:
    """Return sub-segments obtained by cutting every segment at all intersections with others."""
    N = len(segs)
    # collect t-cuts per segment, always include endpoints 0 and 1
    cuts: list[list[tuple[float, Point]]] = [[(0.0, segs[i][0]), (1.0, segs[i][1])] for i in range(N)]

    for i in range(N):
        ai, bi = segs[i]
        for j in range(i + 1, N):
            aj, bj = segs[j]
            hit = seg_intersection(ai, bi, aj, bj, eps=eps)
            if hit is None:
                continue
            x, y, ti, tj = hit
            # record this cut point on both parents
            cuts[i].append((ti, (x, y)))
            cuts[j].append((tj, (x, y)))

    # de-dup t values per segment, sort, then emit subsegments
    out: list[SubSeg] = []
    for idx in range(N):
        a, b = segs[idx]
        cx, cy = cuts[idx], []
        # merge near-duplicate t's
        cx = sorted(cx, key=lambda tP: tP[0])
        merged: list[tuple[float, Point]] = []
        for t, P in cx:
            if not merged or abs(t - merged[-1][0]) > 1e-6:
                merged.append((t, P))
            else:
                merged[-1] = (0.5 * (t + merged[-1][0]), P)  # average t; point difference is tiny anyway
        # make pieces
        for (t0, P0), (t1, P1) in zip(merged, merged[1:]):
            # skip microscopic fragments
            if ( (P1[0]-P0[0])**2 + (P1[1]-P0[1])**2 ) ** 0.5 >= min_len:
                out.append(SubSeg(parent=idx, a=P0, b=P1, ta=t0, tb=t1))
    return out

def keep_ends(subsegs: list[SubSeg], m: int = 1) -> list[SubSeg]:
    from collections import defaultdict
    by_parent: dict[int, list[SubSeg]] = defaultdict(list)
    for s in subsegs:
        by_parent[s.parent].append(s)
    kept: list[SubSeg] = []
    for pid, lst in by_parent.items():
        lst.sort(key=lambda s: (s.ta, s.tb))  # order along the parent
        kept.extend(lst[:m])
        if m > 0:
            kept.extend(lst[-m:])
    return kept

def mid(p: Point, q: Point) -> Point:
    return ((p[0]+q[0])*0.5, (p[1]+q[1])*0.5)

def keep_in_radial_bands(subsegs: list[SubSeg],
                         centres: list[tuple[Point, float]],   # [(centre, radius_for_norm), ...]
                         bands: list[tuple[float, float]]      # e.g. [(0.80, 1.05)]
                         ) -> list[SubSeg]:
    out = []
    for s in subsegs:
        m = mid(s.a, s.b)
        keep = False
        for (c, R) in centres:
            d = ((m[0]-c[0])**2 + (m[1]-c[1])**2)**0.5
            r = d / R
            if any(lo <= r <= hi for (lo, hi) in bands):
                keep = True; break
        if keep:
            out.append(s)
    return out
