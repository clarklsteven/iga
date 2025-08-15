from __future__ import annotations
from typing import List
import math
from data_types import Canvas, SubSeg, Point, Segment
from geom import line_endpoints_in_rect, scale_about
from stars import ring_points, star_paths

def draw_circle(
    canvas: Canvas,
    cx: int,
    cy: int,
    radius: int
) -> None:
    """Draw a circle onto an existing Canvas."""
    s = canvas.aa_scale
    CX, CY = cx * s, cy * s
    R = radius * s
    T = max(1, canvas.thickness * s)

    bbox = [CX - R, CY - R, CX + R, CY + R]
    canvas.draw.ellipse(bbox, outline=canvas.stroke, width=T)

def draw_line_through(canvas, x0, y0, x1, y1):
    (xa, ya), (xb, yb) = line_endpoints_in_rect(
        x0, y0, x1, y1, canvas.width, canvas.height
    )
    s = canvas.aa_scale
    canvas.draw.line(
        [xa * s, ya * s, xb * s, yb * s],
        fill=canvas.stroke,
        width=max(1, canvas.thickness * s),
    )

def draw_polygon(canvas, points: List[Point]):
    """Render a closed polygon on your Canvas (Pillow)."""
    s = canvas.aa_scale
    xy = [(x * s, y * s) for (x, y) in points]
    # Outline (close the loop)
    xy_closed = xy + [xy[0]]
    canvas.draw.line(xy_closed, fill=canvas.stroke, width=max(1, canvas.thickness * s))

def draw_path(canvas, pts: List[Point], close: bool = True):
    """Draw a polyline (optionally closed) on your Canvas."""
    s = canvas.aa_scale
    path = [(x * s, y * s) for (x, y) in pts]
    if close and pts:
        path = path + [path[0]]
    canvas.draw.line(path, fill=canvas.stroke, width=max(1, canvas.thickness * s))

def draw_star(canvas, cx: float, cy: float, r: float, n: int, k: int,
              phase: float = -math.pi/2):
    pts = ring_points(cx, cy, r, n, phase)
    for cycle in star_paths(n, k):
        draw_path(canvas, [pts[i] for i in cycle], close=True)

def draw_star_with_inner(canvas, cx, cy, r, n, k, inner_scale=0.62,
                         phase=-math.pi/2, outer_col=(40,40,40), inner_col=(90,90,90)):
    pts = ring_points(cx, cy, r, n, phase)
    inner = scale_about(pts, (cx, cy), inner_scale)
    for cycle in star_paths(n, k):
        draw_path(canvas, [pts[i] for i in cycle], close=True)
        draw_path(canvas, [inner[i] for i in cycle], close=True)

def draw_segments(canvas, segs: list[Segment], thickness: int=4, stroke=(30,30,30)):
    s = canvas.aa_scale
    for (a,b) in segs:
        canvas.draw.line([a[0]*s, a[1]*s, b[0]*s, b[1]*s], fill=stroke, width=max(1, thickness*s))

def draw_subsegments(canvas, pieces: list[SubSeg], thickness: int = 6, stroke=(20,20,20)):
    s = canvas.aa_scale
    for seg in pieces:
        ax, ay = seg.a; bx, by = seg.b
        canvas.draw.line([ax*s, ay*s, bx*s, by*s], fill=stroke, width=max(1, thickness*s))

