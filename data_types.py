from __future__ import annotations
from dataclasses import dataclass
from typing import Tuple
from PIL import Image, ImageDraw

type Point = Tuple[float, float]
type Segment = Tuple[Point, Point]
@dataclass
class Circle:
    cx: float
    cy: float
    r: float

@dataclass
class Line:  # infinite line through two points
    x0: float
    y0: float
    x1: float
    y1: float

@dataclass
class SubSeg:
    parent: int            # index of original segment
    a: Point
    b: Point
    ta: float              # parameter on parent [0,1]
    tb: float

@dataclass
class Canvas:
    width: int
    height: int
    bg: Tuple[int, int, int] = (255, 255, 255)
    stroke: Tuple[int, int, int] = (0, 0, 0)
    thickness: int = 3
    aa_scale: int = 4  # supersampling for anti-aliasing

    def __post_init__(self):
        # Work at higher resolution for smoother lines, then downscale on save.
        self.W = self.width * self.aa_scale
        self.H = self.height * self.aa_scale
        self._img_hi = Image.new("RGB", (self.W, self.H), self.bg)
        self._draw = ImageDraw.Draw(self._img_hi)

    @property
    def draw(self) -> ImageDraw.ImageDraw:
        return self._draw
    
    def to_image(self) -> Image.Image:
        """Return a downscaled (anti-aliased) PIL Image."""
        if self.aa_scale > 1:
            return self._img_hi.resize((self.width, self.height), Image.LANCZOS)
        return self._img_hi

    def show(self, title: str | None = None) -> None:
        """Open the image in your OS default image viewer."""
        self.to_image().show(title=title)

    def save(self, path: str) -> None:
        if self.aa_scale > 1:
            img = self._img_hi.resize((self.width, self.height), Image.LANCZOS)
        else:
            img = self._img_hi
        img.save(path)
