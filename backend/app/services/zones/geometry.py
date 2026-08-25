"""
Zone geometry utilities for point-in-polygon and line crossing detection.
"""
import numpy as np
from typing import List, Tuple, Optional


def point_in_polygon(point: Tuple[float, float], polygon: List[List[int]]) -> bool:
    """
    Check if a point is inside a polygon using ray casting algorithm.

    Args:
        point: (x, y) coordinates of the point
        polygon: List of [x, y] vertices of the polygon

    Returns:
        True if point is inside polygon, False otherwise
    """
    if len(polygon) < 3:
        return False

    x, y = point
    n = len(polygon)
    inside = False

    p1x, p1y = polygon[0]
    for i in range(1, n + 1):
        p2x, p2y = polygon[i % n]
        if y > min(p1y, p2y):
            if y <= max(p1y, p2y):
                if x <= max(p1x, p2x):
                    if p1y != p2y:
                        xinters = (y - p1y) * (p2x - p1x) / (p2y - p1y) + p1x
                    if p1x == p2x or x <= xinters:
                        inside = not inside
        p1x, p1y = p2x, p2y

    return inside


def line_segment_intersection(
    p1: Tuple[float, float],
    p2: Tuple[float, float],
    p3: Tuple[float, float],
    p4: Tuple[float, float]
) -> Optional[Tuple[float, float]]:
    """
    Check if two line segments intersect.

    Args:
        p1, p2: First line segment endpoints
        p3, p4: Second line segment endpoints

    Returns:
        Intersection point if segments intersect, None otherwise
    """
    x1, y1 = p1
    x2, y2 = p2
    x3, y3 = p3
    x4, y4 = p4

    denom = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)

    if abs(denom) < 1e-10:
        return None  # Lines are parallel

    t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / denom
    u = -((x1 - x2) * (y1 - y3) - (y1 - y2) * (x1 - x3)) / denom

    if 0 <= t <= 1 and 0 <= u <= 1:
        ix = x1 + t * (x2 - x1)
        iy = y1 + t * (y2 - y1)
        return (ix, iy)

    return None


def line_crosses_polygon(
    p1: Tuple[float, float],
    p2: Tuple[float, float],
    polygon: List[List[int]]
) -> bool:
    """
    Check if a line segment crosses a polygon boundary.

    Args:
        p1: Start point of line segment
        p2: End point of line segment
        polygon: List of polygon vertices

    Returns:
        True if line segment crosses polygon boundary
    """
    if len(polygon) < 3:
        return False

    n = len(polygon)
    for i in range(n):
        p3 = tuple(polygon[i])
        p4 = tuple(polygon[(i + 1) % n])

        if line_segment_intersection(p1, p2, p3, p4):
            return True

    return False


def bbox_center(bbox: dict) -> Tuple[float, float]:
    """Get the center point of a bounding box."""
    x = (bbox["x1"] + bbox["x2"]) / 2
    y = (bbox["y1"] + bbox["y2"]) / 2
    return (x, y)


def bbox_bottom_center(bbox: dict) -> Tuple[float, float]:
    """Get the bottom center point of a bounding box (feet position)."""
    x = (bbox["x1"] + bbox["x2"]) / 2
    y = bbox["y2"]
    return (x, y)


def compute_zone_area(polygon: List[List[int]]) -> float:
    """
    Compute the area of a polygon using Shoelace formula.

    Args:
        polygon: List of [x, y] vertices

    Returns:
        Area of the polygon
    """
    if len(polygon) < 3:
        return 0

    n = len(polygon)
    area = 0

    for i in range(n):
        j = (i + 1) % n
        area += polygon[i][0] * polygon[j][1]
        area -= polygon[j][0] * polygon[i][1]

    return abs(area) / 2


def polygon_bounds(polygon: List[List[int]]) -> Tuple[int, int, int, int]:
    """
    Get the bounding box of a polygon.

    Args:
        polygon: List of [x, y] vertices

    Returns:
        Tuple of (min_x, min_y, max_x, max_y)
    """
    if not polygon:
        return (0, 0, 0, 0)

    xs = [p[0] for p in polygon]
    ys = [p[1] for p in polygon]

    return (min(xs), min(ys), max(xs), max(ys))


def point_to_polygon_distance(
    point: Tuple[float, float],
    polygon: List[List[int]]
) -> float:
    """
    Compute the minimum distance from a point to a polygon.

    Args:
        point: (x, y) coordinates
        polygon: List of polygon vertices

    Returns:
        Minimum distance to polygon boundary
    """
    if len(polygon) < 3:
        return float('inf')

    x, y = point
    min_dist = float('inf')

    n = len(polygon)
    for i in range(n):
        x1, y1 = polygon[i]
        x2, y2 = polygon[(i + 1) % n]

        # Distance to line segment
        dist = point_to_segment_distance(point, (x1, y1), (x2, y2))
        min_dist = min(min_dist, dist)

    return min_dist


def point_to_segment_distance(
    point: Tuple[float, float],
    seg_start: Tuple[float, float],
    seg_end: Tuple[float, float]
) -> float:
    """
    Compute distance from a point to a line segment.

    Args:
        point: Query point
        seg_start: Segment start point
        seg_end: Segment end point

    Returns:
        Minimum distance to segment
    """
    px, py = point
    x1, y1 = seg_start
    x2, y2 = seg_end

    dx = x2 - x1
    dy = y2 - y1

    if dx == 0 and dy == 0:
        return np.sqrt((px - x1) ** 2 + (py - y1) ** 2)

    t = max(0, min(1, ((px - x1) * dx + (py - y1) * dy) / (dx * dx + dy * dy)))

    proj_x = x1 + t * dx
    proj_y = y1 + t * dy

    return np.sqrt((px - proj_x) ** 2 + (py - proj_y) ** 2)
