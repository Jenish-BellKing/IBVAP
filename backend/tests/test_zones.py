"""
Unit tests for zone geometry functions.
"""
import pytest
from app.services.zones.geometry import (
    point_in_polygon,
    line_segment_intersection,
    line_crosses_polygon,
    bbox_center,
    bbox_bottom_center,
    compute_zone_area,
    polygon_bounds,
    point_to_polygon_distance,
    point_to_segment_distance
)


class TestPointInPolygon:
    """Tests for point_in_polygon function."""

    def test_point_inside_square(self):
        """Test point inside a square polygon."""
        polygon = [[0, 0], [100, 0], [100, 100], [0, 100]]
        point = (50, 50)
        assert point_in_polygon(point, polygon) is True

    def test_point_outside_square(self):
        """Test point outside a square polygon."""
        polygon = [[0, 0], [100, 0], [100, 100], [0, 100]]
        point = (150, 50)
        assert point_in_polygon(point, polygon) is False

    def test_point_on_boundary(self):
        """Test point on polygon boundary."""
        polygon = [[0, 0], [100, 0], [100, 100], [0, 100]]
        point = (100, 50)  # On right edge
        assert point_in_polygon(point, polygon) is True

    def test_point_in_triangle(self):
        """Test point inside a triangle."""
        polygon = [[0, 0], [100, 0], [50, 100]]
        point = (50, 30)
        assert point_in_polygon(point, polygon) is True

    def test_point_outside_triangle(self):
        """Test point outside a triangle."""
        polygon = [[0, 0], [100, 0], [50, 100]]
        point = (10, 50)
        assert point_in_polygon(point, polygon) is False

    def test_empty_polygon(self):
        """Test with empty polygon."""
        polygon = []
        point = (50, 50)
        assert point_in_polygon(point, polygon) is False

    def test_invalid_polygon(self):
        """Test with invalid polygon (less than 3 points)."""
        polygon = [[0, 0], [100, 0]]
        point = (50, 50)
        assert point_in_polygon(point, polygon) is False

    def test_complex_polygon(self):
        """Test with a complex L-shaped polygon."""
        polygon = [[0, 0], [200, 0], [200, 100], [100, 100], [100, 200], [0, 200]]
        # Point in main area
        assert point_in_polygon((50, 50), polygon) is True
        # Point in L extension
        assert point_in_polygon((150, 50), polygon) is True
        # Point outside
        assert point_in_polygon((150, 150), polygon) is False


class TestLineSegmentIntersection:
    """Tests for line_segment_intersection function."""

    def test_intersecting_segments(self):
        """Test segments that intersect."""
        p1, p2 = (0, 0), (10, 10)
        p3, p4 = (0, 10), (10, 0)
        result = line_segment_intersection(p1, p2, p3, p4)
        assert result is not None
        assert result == (5.0, 5.0)

    def test_non_intersecting_segments(self):
        """Test segments that don't intersect."""
        p1, p2 = (0, 0), (5, 5)
        p3, p4 = (10, 10), (15, 15)
        result = line_segment_intersection(p1, p2, p3, p4)
        assert result is None

    def test_parallel_segments(self):
        """Test parallel segments."""
        p1, p2 = (0, 0), (10, 0)
        p3, p4 = (0, 5), (10, 5)
        result = line_segment_intersection(p1, p2, p3, p4)
        assert result is None


class TestLineCrossesPolygon:
    """Tests for line_crosses_polygon function."""

    def test_line_crosses_polygon(self):
        """Test line that crosses polygon."""
        polygon = [[0, 0], [100, 0], [100, 100], [0, 100]]
        p1, p2 = (-10, 50), (110, 50)
        assert line_crosses_polygon(p1, p2, polygon) is True

    def test_line_outside_polygon(self):
        """Test line that doesn't cross polygon."""
        polygon = [[0, 0], [100, 0], [100, 100], [0, 100]]
        p1, p2 = (110, 0), (110, 100)
        assert line_crosses_polygon(p1, p2, polygon) is False


class TestBoundingBoxFunctions:
    """Tests for bounding box utility functions."""

    def test_bbox_center(self):
        """Test bbox_center calculation."""
        bbox = {"x1": 0, "y1": 0, "x2": 100, "y2": 100}
        center = bbox_center(bbox)
        assert center == (50.0, 50.0)

    def test_bbox_bottom_center(self):
        """Test bbox_bottom_center calculation."""
        bbox = {"x1": 0, "y1": 0, "x2": 100, "y2": 100}
        bottom = bbox_bottom_center(bbox)
        assert bottom == (50.0, 100.0)

    def test_bbox_center_asymmetric(self):
        """Test center with asymmetric bbox."""
        bbox = {"x1": 10, "y1": 20, "x2": 110, "y2": 120}
        center = bbox_center(bbox)
        assert center == (60.0, 70.0)


class TestPolygonUtilities:
    """Tests for polygon utility functions."""

    def test_compute_zone_area_square(self):
        """Test area calculation for square."""
        polygon = [[0, 0], [100, 0], [100, 100], [0, 100]]
        area = compute_zone_area(polygon)
        assert area == 10000.0

    def test_compute_zone_area_triangle(self):
        """Test area calculation for triangle."""
        polygon = [[0, 0], [100, 0], [50, 100]]
        area = compute_zone_area(polygon)
        assert area == 5000.0

    def test_polygon_bounds(self):
        """Test polygon bounding box."""
        polygon = [[10, 20], [100, 10], [90, 80], [5, 90]]
        bounds = polygon_bounds(polygon)
        assert bounds == (5, 10, 100, 90)

    def test_point_to_segment_distance_on_segment(self):
        """Test distance to point on segment."""
        point = (50, 0)
        seg_start = (0, 0)
        seg_end = (100, 0)
        distance = point_to_segment_distance(point, seg_start, seg_end)
        assert distance == 0.0

    def test_point_to_segment_distance_perpendicular(self):
        """Test perpendicular distance to segment."""
        point = (50, 50)
        seg_start = (0, 0)
        seg_end = (100, 0)
        distance = point_to_segment_distance(point, seg_start, seg_end)
        assert distance == 50.0

    def test_point_to_polygon_distance_inside(self):
        """Test distance from point inside polygon."""
        polygon = [[0, 0], [100, 0], [100, 100], [0, 100]]
        point = (50, 50)
        distance = point_to_polygon_distance(point, polygon)
        # Distance to nearest edge (50 units)
        assert 0 < distance <= 50
