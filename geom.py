from __future__ import annotations
from typing import List, Tuple, Optional, Iterable
from data_types import Point, Circle, Line
import math

def line_endpoints_in_rect(x0, y0, x1, y1, width, height):
    """Return the two intersection points of the infinite line through (x0,y0)-(x1,y1)
    with the rectangle [0,width]×[0,height]."""
    dx, dy = x1 - x0, y1 - y0
    pts = []

    if dx != 0:
        # Intersections with x = 0 and x = width
        t = (0 - x0) / dx
        y = y0 + t * dy
        if 0 <= y <= height: pts.append((0.0, y))

        t = (width - x0) / dx
        y = y0 + t * dy
        if 0 <= y <= height: pts.append((float(width), y))

    if dy != 0:
        # Intersections with y = 0 and y = height
        t = (0 - y0) / dy
        x = x0 + t * dx
        if 0 <= x <= width: pts.append((x, 0.0))

        t = (height - y0) / dy
        x = x0 + t * dx
        if 0 <= x <= width: pts.append((x, float(height)))

    # Choose the farthest pair (robust if we gathered >2 due to corner hits)
    if len(pts) < 2:
        # Degenerate (points identical) — just return the originals
        return (x0, y0), (x1, y1)

    max_d2, a, b = -1.0, pts[0], pts[1]
    for i in range(len(pts)):
        for j in range(i + 1, len(pts)):
            d2 = (pts[i][0] - pts[j][0])**2 + (pts[i][1] - pts[j][1])**2
            if d2 > max_d2:
                max_d2, a, b = d2, pts[i], pts[j]
    return a, b

def scale_about(points: List[Point], centre: Point, s: float) -> List[Point]:
    """Scale a set of points about a centre (for inner stars)."""
    cx, cy = centre
    return [(cx + s * (x - cx), cy + s * (y - cy)) for (x, y) in points]

# ---------- Intersections ----------
def line_line_intersection(a: Line, b: Line, eps: float = 1e-9) -> Optional[Tuple[float, float]]:
    """Intersection point of two infinite lines, or None if parallel/coincident."""
    r_x, r_y = (a.x1 - a.x0), (a.y1 - a.y0)
    s_x, s_y = (b.x1 - b.x0), (b.y1 - b.y0)

    denom = r_x * s_y - r_y * s_x
    if abs(denom) < eps:
        return None  # parallel or coincident

    qmp_x, qmp_y = (b.x0 - a.x0), (b.y0 - a.y0)
    t = (qmp_x * s_y - qmp_y * s_x) / denom
    # u = (qmp_x * r_y - qmp_y * r_x) / denom  # not needed for the point itself
    ix = a.x0 + t * r_x
    iy = a.y0 + t * r_y
    return (ix, iy)

def line_circle_intersections(line: Line, c: Circle, eps: float = 1e-9) -> List[Tuple[float, float]]:
    """0, 1 (tangent), or 2 intersections of an infinite line with a circle."""
    # Parametric line P(t) = P0 + t*d
    dx, dy = (line.x1 - line.x0), (line.y1 - line.y0)
    fx, fy = (line.x0 - c.cx), (line.y0 - c.cy)

    a = dx*dx + dy*dy
    b = 2 * (fx*dx + fy*dy)
    cc = fx*fx + fy*fy - c.r*c.r

    disc = b*b - 4*a*cc
    if disc < -eps:
        return []
    if abs(disc) <= eps:
        t = -b / (2*a)
        return [(line.x0 + t*dx, line.y0 + t*dy)]
    root = math.sqrt(max(0.0, disc))
    t1 = (-b - root) / (2*a)
    t2 = (-b + root) / (2*a)
    return [(line.x0 + t1*dx, line.y0 + t1*dy),
            (line.x0 + t2*dx, line.y0 + t2*dy)]

def circle_circle_intersections(c0: Circle, c1: Circle, eps: float = 1e-9) -> List[Tuple[float, float]]:
    """0, 1 (tangent), or 2 intersections of two circles."""
    dx, dy = (c1.cx - c0.cx), (c1.cy - c0.cy)
    d = math.hypot(dx, dy)
    if d < eps:
        return []  # concentric (ignore coincident radii case here)

    # No intersection if too far apart or contained
    if d > c0.r + c1.r + eps:
        return []
    if d < abs(c0.r - c1.r) - eps:
        return []

    # point along the line C0->C1 where the chord crosses
    a = (c0.r*c0.r - c1.r*c1.r + d*d) / (2*d)
    # height from that point to intersection(s)
    h_sq = c0.r*c0.r - a*a
    if h_sq < 0 and abs(h_sq) <= eps:
        h_sq = 0.0
    if h_sq < 0:
        return []
    h = math.sqrt(h_sq)

    xm = c0.cx + a * dx / d
    ym = c0.cy + a * dy / d

    rx = -dy * (h / d)
    ry =  dx * (h / d)

    if h == 0.0:  # tangent
        return [(xm, ym)]
    return [(xm + rx, ym + ry), (xm - rx, ym - ry)]

# ---------- Utilities ----------
def dedupe_points(points: List[Tuple[float, float]], tol: float = 0.5) -> List[Tuple[float, float]]:
    """Merge points closer than `tol` pixels (simple O(n^2) pass)."""
    out: List[Tuple[float, float]] = []
    tol2 = tol * tol
    for p in points:
        if all((p[0]-q[0])**2 + (p[1]-q[1])**2 > tol2 for q in out):
            out.append(p)
    return out

def all_intersections(
    lines: List[Line],
    circles: List[Circle],
    bounds: Tuple[int, int] | None = None,
    dedupe_tol: float = 0.5,
) -> List[Tuple[float, float]]:
    """Compute all pairwise intersections (L-L, L-C, C-C). Optionally clip to image bounds."""
    pts: List[Tuple[float, float]] = []

    # line-line
    for i in range(len(lines)):
        for j in range(i+1, len(lines)):
            p = line_line_intersection(lines[i], lines[j])
            if p is not None:
                pts.append(p)

    # line-circle
    for ln in lines:
        for c in circles:
            pts.extend(line_circle_intersections(ln, c))

    # circle-circle
    for i in range(len(circles)):
        for j in range(i+1, len(circles)):
            pts.extend(circle_circle_intersections(circles[i], circles[j]))

    # clip (optional)
    if bounds is not None:
        W, H = bounds
        pts = [p for p in pts if -1 <= p[0] <= W+1 and -1 <= p[1] <= H+1]

    return dedupe_points(pts, tol=dedupe_tol)

def sort_by_angle(points: Iterable[Point], centre: Point) -> List[Point]:
    cx, cy = centre
    return sorted(points, key=lambda p: math.atan2(p[1] - cy, p[0] - cx))

def ring_filter(points: Iterable[Point], centre: Point, radius: float, tol: float=1.0) -> List[Point]:
    """Keep points whose distance to `centre` is within `radius ± tol`."""
    cx, cy = centre
    lo, hi = radius - tol, radius + tol
    out = []
    for x, y in points:
        d = math.hypot(x - cx, y - cy)
        if lo <= d <= hi:
            out.append((x, y))
    return out
