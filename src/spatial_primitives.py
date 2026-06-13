"""
spatial_primitives.py — Spatial Cognitive Substrate v0.1

Declarative layout engine: LLM picks strategy, algorithm computes coordinates.
Single file. Zero external API dependencies. Requires: shapely.

Usage:
    python spatial_primitives.py --strategy grid --cols 3 --rows 2 --width 40 --height 30
    python spatial_primitives.py --strategy circle --radius 8
    python spatial_primitives.py --strategy random --min-dist 4

Tests:
    python spatial_primitives.py --test
"""

import math
import random
import argparse
from dataclasses import dataclass, field

try:
    from shapely.geometry import Point
except ImportError:
    Point = None


@dataclass
class Rectangle:
    x: float = 0.0
    z: float = 0.0
    w: float = 1.0
    h: float = 1.0

    @property
    def center(self):
        return (self.x + self.w / 2, self.z + self.h / 2)


@dataclass
class LayoutStrategy:
    type: str = "grid"
    params: dict = field(default_factory=dict)


# ─── Layout algorithms ───

def layout_grid(objects, bounds, cols=3, rows=1, spacing=1.5, margin=1.0):
    """Grid layout: evenly distribute objects in a grid."""
    n = len(objects)
    if n == 0: return []
    cols = min(cols, n)
    rows = (n + cols - 1) // cols
    bw, bh = bounds.w - 2 * margin, bounds.h - 2 * margin
    step_x = min(bw / cols, max(spacing + 3, bw / cols))
    step_z = min(bh / rows, max(spacing + 3, bh / rows))
    positions = []
    for i, name in enumerate(objects):
        col, row = i % cols, i // cols
        x = bounds.x + margin + col * step_x + step_x / 2
        z = bounds.z + margin + row * step_z + step_z / 2
        positions.append((name, round(x, 1), round(z, 1)))
    return positions


def layout_circle(objects, bounds, radius=None, start_angle=0):
    """Circle layout: distribute objects evenly along an arc."""
    n = len(objects)
    if n == 0: return []
    cx, cz = bounds.center
    if radius is None:
        radius = min(bounds.w, bounds.h) * 0.3
    positions = []
    for i, name in enumerate(objects):
        angle = start_angle + (360.0 / n) * i
        rad = math.radians(angle)
        x = cx + radius * math.cos(rad)
        z = cz + radius * math.sin(rad)
        positions.append((name, round(x, 1), round(z, 1)))
    return positions


def layout_random(objects, bounds, min_dist=3.0, max_attempts=100):
    """Random layout: rejection sampling with minimum distance."""
    n = len(objects)
    if n == 0: return []
    random.seed(42)
    placed = []
    positions = []
    for i, name in enumerate(objects):
        for _ in range(max_attempts):
            x = random.uniform(bounds.x + 1.5, bounds.x + bounds.w - 1.5)
            z = random.uniform(bounds.z + 1.5, bounds.z + bounds.h - 1.5)
            if Point:
                ok = all(Point(x, z).distance(Point(px, pz)) >= min_dist for px, pz in placed)
            else:
                ok = all(math.hypot(x - px, z - pz) >= min_dist for px, pz in placed)
            if ok:
                placed.append((x, z))
                positions.append((name, round(x, 1), round(z, 1)))
                break
        else:
            x = bounds.x + bounds.w * (i + 1) / (n + 1)
            z = bounds.z + bounds.h * (i + 1) / (n + 1)
            placed.append((x, z))
            positions.append((name, round(x, 1), round(z, 1)))
    return positions


def execute_strategy(strategy_type, params, objects, bounds):
    """Execute a declarative layout strategy, return [(name, x, z)]."""
    if strategy_type == "grid":
        return layout_grid(objects, bounds,
                          cols=params.get('cols', 3), rows=params.get('rows', 1),
                          spacing=params.get('spacing', 1.5), margin=params.get('margin', 1.0))
    elif strategy_type == "circle":
        return layout_circle(objects, bounds,
                            radius=params.get('radius'), start_angle=params.get('start_angle', 0))
    elif strategy_type == "random":
        return layout_random(objects, bounds,
                            min_dist=params.get('min_dist', 3.0),
                            max_attempts=params.get('max_attempts', 100))
    return []


# ─── CLI demo ───

def demo():
    parser = argparse.ArgumentParser(description='Spatial Cognitive Substrate — Declarative Layout Engine')
    parser.add_argument('--strategy', choices=['grid', 'circle', 'random'], default='grid')
    parser.add_argument('--cols', type=int, default=3)
    parser.add_argument('--rows', type=int, default=2)
    parser.add_argument('--spacing', type=float, default=1.5)
    parser.add_argument('--radius', type=float, default=None)
    parser.add_argument('--min-dist', type=float, default=3.0)
    parser.add_argument('--width', type=float, default=40)
    parser.add_argument('--height', type=float, default=30)
    parser.add_argument('--count', type=int, default=6)
    parser.add_argument('--output', default=None, help='Output SVG file path')
    parser.add_argument('--test', action='store_true', help='Run self-test')
    args = parser.parse_args()

    if args.test:
        test()
        return

    objects = [chr(65 + i) for i in range(args.count)]
    bounds = Rectangle(0, 0, args.width, args.height)

    params = {'cols': args.cols, 'rows': args.rows, 'spacing': args.spacing,
              'radius': args.radius, 'min_dist': getattr(args, 'min_dist')}
    result = execute_strategy(args.strategy, params, objects, bounds)

    print(f"Strategy: {args.strategy}")
    print(f"Objects:  {', '.join(objects)}")
    print(f"Bounds:   {args.width}x{args.height}")
    print(f"Results:")
    for name, x, z in result:
        print(f"  {name}: ({x:.1f}, {z:.1f})")

    if args.output:
        _save_svg(result, args.width, args.height, args.output)
        print(f"\nSVG saved to: {args.output}")


def _save_svg(positions, w, h, path):
    """Simple SVG output for demo purposes."""
    lines = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w*10}" height="{h*10}">',
             f'  <rect x="0" y="0" width="{w}" height="{h}" fill="#f8f8f8" stroke="#ccc" stroke-width="0.5"/>']
    colors = ['#E53935', '#1565C0', '#2E7D32', '#F57F17', '#6A1B9A', '#00838F']
    for i, (name, x, z) in enumerate(positions):
        c = colors[i % len(colors)]
        lines.append(f'  <rect x="{x-1.5}" y="{z-1.5}" width="3" height="3" fill="{c}" opacity="0.7" rx="0.3"/>')
        lines.append(f'  <text x="{x}" y="{z-2.5}" font-size="1.5" text-anchor="middle" fill="#333">{name}</text>')
    lines.append('</svg>')
    with open(path, 'w') as f:
        f.write('\n'.join(lines))


# ─── Self-test ───

def test():
    bounds = Rectangle(0, 0, 20, 30)
    objects = ['A', 'B', 'C']

    r1 = layout_grid(objects, bounds, cols=3)
    assert len(r1) == 3, "grid: should return 3 positions"
    print(f"  ✅ grid: {r1}")

    r2 = layout_circle(objects, bounds)
    assert len(r2) == 3, "circle: should return 3 positions"
    print(f"  ✅ circle: {r2}")

    r3 = layout_random(objects, bounds)
    assert len(r3) == 3, "random: should return 3 positions"
    x_coords = [p[1] for p in r3]
    assert len(set(round(x, 1) for x in x_coords)) > 1, "random: positions should differ"
    print(f"  ✅ random: {r3}")

    r4 = execute_strategy('grid', {'cols': 2, 'rows': 2}, ['A', 'B', 'C', 'D'], bounds)
    assert len(r4) == 4, "execute_strategy: should return 4 positions"
    print(f"  ✅ execute_strategy: {r4}")

    print(f"\n  All tests passed ✅")


if __name__ == '__main__':
    demo()
