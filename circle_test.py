import math
import random
from data_types import Canvas, Circle, Line
from stars import star_segments
from segments import dedupe_segments, split_segments_at_intersections, keep_ends, keep_in_radial_bands
from canvas import draw_circle, draw_line_through, draw_star, draw_subsegments
from geom import all_intersections, ring_filter, sort_by_angle


width = 900
height = 900
radius = 200
cx = None  # Center X, defaults to image center
cy = None  # Center Y, defaults to image center
thickness = 1
bg = (255, 255, 255)  # Background colour (white)
stroke = (191, 191, 191)  # Stroke colour (black)
aa_scale = 4  # Anti-aliasing supersample factor

SYMMETRY_CHOICES = [3, 4, 5, 6, 8, 10, 12]

def pick_symmetry(rng: random.Random | None = None) -> int:
    rng = rng or random
    return rng.choice(SYMMETRY_CHOICES)

def n_fold_centers(cx: float, cy: float, orbit_radius: float,
                   n: int, phase: float = -math.pi/2) -> list[tuple[float, float]]:
    """Equally spaced points on a circle of radius `orbit_radius` around (cx, cy)."""
    step = 2 * math.pi / n
    return [(cx + orbit_radius * math.cos(phase + i * step),
             cy + orbit_radius * math.sin(phase + i * step)) for i in range(n)]


def main():

    canvas = Canvas(width, height, bg=bg, stroke=stroke, thickness=thickness, aa_scale=aa_scale)
    circles = [Circle(width//2, height//2, 200)]
    lines = []
    draw_circle(canvas=canvas, radius=200, cx=width // 2, cy=height // 2)
    symmetry = pick_symmetry()
    k = random.randint(1, math.floor(symmetry/2))
    draw_star(canvas=canvas, cx=width // 2, cy=height // 2, r=200, n=symmetry, k=k, phase=-math.pi/2)

    print(f"Using symmetry: {symmetry}")
    centers = n_fold_centers(cx=width // 2, cy=height // 2, orbit_radius=200, n=symmetry)
    for cx, cy in centers:
        circles.append(Circle(cx, cy, 200))
        draw_circle(canvas=canvas, radius=200, cx=cx, cy=cy)
        lines.append(Line(cx, cy, width // 2, height // 2))
        draw_line_through(canvas=canvas, x0=cx, y0=cy, x1=width // 2, y1=height // 2)
    
    pts = all_intersections(lines, circles, bounds=(width, height), dedupe_tol=0.75)
    ring_pts = ring_filter(pts, (width//2, height//2), radius=200, tol=1.0)
    ring_pts = sort_by_angle(ring_pts, (cx, cy))  # CCW order
    #draw_polygon(canvas=canvas, points=ring_pts)

    #centers.append((width // 2, height // 2))  # Include the center point
    k = random.randint(1, math.floor(symmetry/2))
    for cx, cy in centers:
        #ring_pts = ring_filter(pts, (cx, cy), radius=200, tol=1.0)
        #ring_pts = sort_by_angle(ring_pts, (cx, cy))  # CCW order
        #draw_polygon(canvas=canvas, points=ring_pts)
        draw_star(canvas=canvas, cx=cx, cy=cy, r=200, n=symmetry, k=k, phase=-math.pi/2)

    for cx, cy in centers:
        strong = star_segments(cx, cy, 200, n=symmetry, k=k, phase=-math.pi/2)
        strong = dedupe_segments(strong)
        pieces = split_segments_at_intersections(strong, eps=1e-9, min_len=0.5)
        ends_only = keep_ends(pieces, m=1)
        R = 200
        centres_for_bands = [((cx, cy), R), ((cx, cy), R*0.62)]
        band_pieces = keep_in_radial_bands(ends_only, centres_for_bands, bands=[(0.80, 1.08)])
        draw_subsegments(canvas, ends_only, thickness=6, stroke=(0,0,0))


        #draw_segments(canvas, segs, thickness=5, stroke=(40,40,40))

    canvas.show()

if __name__ == "__main__":
    main()
