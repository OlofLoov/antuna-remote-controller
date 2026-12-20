"""Check that each part prints without supports.

    scripts/build-mockup.sh            # runs this after building

Each part is cut into layers. Two things fail the build:

- a region with nothing under it at all, which would start in mid-air;
- a cantilever: a region over air that sticks out more than REACH past
  the span of the places where it is held.

A bridge passes, since it lies between its anchors, and so does a ceiling
closed in by walls.
"""

import sys
from pathlib import Path

from build123d import Box, Pos, Vertex, import_step

LAYER = 0.2  # mm
THIN = 0.02  # thickness of the slice taken from each layer
# How far a region may stick out past the span of its anchors. Bambu
# Studio flagged the front half when the floor under Power stuck out
# 4.1 mm.
REACH = 3.0  # mm
STEP = 1.0   # mm between the points tried along an edge
SMALL = 1.0  # mm2, overhangs below this are rounding at curved walls


def solids(shape):
    return list(shape.solids()) if shape else []


def hull(points):
    """Convex hull of 2D points, counter-clockwise."""
    points = sorted(set(points))
    if len(points) < 3:
        return points

    def half(seq):
        out = []
        for p in seq:
            while len(out) >= 2 and ((out[-1][0] - out[-2][0]) * (p[1] - out[-2][1])
                                     - (out[-1][1] - out[-2][1]) * (p[0] - out[-2][0])) <= 0:
                out.pop()
            out.append(p)
        return out[:-1]

    return half(points) + half(reversed(points))


def outside(p, ring):
    """Distance from p to the hull, 0 inside it."""
    def to_segment(a, b):
        dx, dy = b[0] - a[0], b[1] - a[1]
        length = dx * dx + dy * dy
        t = 0.0 if length == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / length))
        return ((p[0] - a[0] - t * dx) ** 2 + (p[1] - a[1] - t * dy) ** 2) ** 0.5

    if len(ring) == 1:
        return to_segment(ring[0], ring[0])
    pairs = list(zip(ring, ring[1:] + ring[:1]))
    if len(ring) >= 3 and all((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= 0
                              for a, b in pairs):
        return 0.0
    return min(to_segment(a, b) for a, b in pairs)


def overhang(region, held):
    """How far the region sticks out past the span of its anchors."""
    top = region.bounding_box().max.Z
    anchored, free = [], []
    for edge in region.edges():
        if edge.bounding_box().min.Z < top - 1e-6:
            continue
        count = max(2, int(edge.length / STEP) + 1)
        for i in range(count + 1):
            at = edge.position_at(i / count)
            point = Vertex(*at)
            touching = min(point.distance_to(h) for h in held) < 1e-3
            (anchored if touching else free).append((at.X, at.Y))
    ring = hull(anchored)
    return max((outside(p, ring) for p in free), default=0.0)


def faults(part):
    """(height, bounding box, area, what is wrong) for each bad region."""
    found, below = [], None
    z = LAYER / 2
    while z < part.bounding_box().max.Z:
        layer = part & (Pos(0, 0, z) * Box(500, 500, THIN))
        if below is not None and layer:
            lifted = Pos(0, 0, LAYER) * below
            held = solids(layer & lifted)
            for region in solids(layer - lifted):
                area = region.volume / THIN
                if area < SMALL:
                    continue
                near = [h for h in held if region.distance_to(h) < 1e-3]
                if not near:
                    # Part of an island that has plastic under it elsewhere?
                    island = next(s for s in solids(layer) if region.distance_to(s) < 1e-3
                                  and (region & s) and (region & s).volume > 0)
                    if any((island & h) for h in held):
                        continue
                    found.append((z, region.bounding_box(), area, "starts in mid-air"))
                    continue
                reach = overhang(region, near)
                if reach > REACH:
                    found.append((z, region.bounding_box(), area,
                                  f"sticks out {reach:.1f} mm past its anchors"))
        below = layer
        z += LAYER
    return found


def main():
    out = Path(sys.argv[1])
    bad = False
    files = [f"mockup-{name}" for name in ("front", "back", "door")]
    files += sorted(path.stem for path in out.glob("cap-*.step"))
    for name in files:
        for z, at, area, what in faults(import_step(str(out / f"{name}.step"))):
            print(f"{name}: {area:.0f} mm2 {what}, {z:.1f} mm above the bed, "
                  f"x {at.min.X:.1f} to {at.max.X:.1f}, y {at.min.Y:.1f} to {at.max.Y:.1f}")
            bad = True
    if bad:
        sys.exit("a part needs supports")
    print(f"every part prints without supports: nothing starts in mid-air "
          f"or sticks out more than {REACH} mm past its anchors")


if __name__ == "__main__":
    main()
