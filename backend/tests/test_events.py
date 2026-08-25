"""
Tests for event management.
"""
import pytest
from datetime import datetime, time
from app.services.rules.engine import RuleEngine
from app.services.events.manager import EventManager


class TestRuleEngine:
    """Tests for rule evaluation."""

    def test_add_rule(self):
        """Test adding a rule."""
        engine = RuleEngine()
        rule = {
            "id": "R001",
            "name": "Person in Restricted Zone",
            "zone_id": "Z001",
            "object_type": "person",
            "severity": "high",
            "is_active": True
        }
        engine.add_rule(rule)
        assert "R001" in engine.rules
        assert "Z001" in engine.zone_rules

    def test_remove_rule(self):
        """Test removing a rule."""
        engine = RuleEngine()
        rule = {
            "id": "R001",
            "zone_id": "Z001",
            "object_type": "person",
            "is_active": True
        }
        engine.add_rule(rule)
        engine.remove_rule("R001")
        assert "R001" not in engine.rules

    def test_get_zone_rules(self):
        """Test getting rules for a zone."""
        engine = RuleEngine()
        engine.add_rule({"id": "R001", "zone_id": "Z001", "object_type": "person", "is_active": True})
        engine.add_rule({"id": "R002", "zone_id": "Z001", "object_type": "car", "is_active": True})
        engine.add_rule({"id": "R003", "zone_id": "Z002", "object_type": "person", "is_active": True})

        rules = engine.get_zone_rules("Z001")
        assert len(rules) == 2

    def test_is_rule_active_no_time_restriction(self):
        """Test rule with no time restriction is always active."""
        engine = RuleEngine()
        rule = {"is_active": True, "time_start": None, "time_end": None}
        assert engine.is_rule_active(rule) is True

    def test_is_rule_active_inactive(self):
        """Test inactive rule."""
        engine = RuleEngine()
        rule = {"is_active": False}
        assert engine.is_rule_active(rule) is False

    def test_evaluate_matching_rule(self):
        """Test rule evaluation with matching criteria."""
        engine = RuleEngine()
        engine.add_rule({
            "id": "R001",
            "zone_id": "Z001",
            "object_type": "person",
            "severity": "critical",
            "is_active": True
        })

        matched = engine.evaluate("Z001", "person", "CAM-001")
        assert matched is not None
        assert matched["severity"] == "critical"

    def test_evaluate_no_matching_object_type(self):
        """Test rule evaluation with non-matching object type."""
        engine = RuleEngine()
        engine.add_rule({
            "id": "R001",
            "zone_id": "Z001",
            "object_type": "person",
            "is_active": True
        })

        matched = engine.evaluate("Z001", "car", "CAM-001")
        assert matched is None

    def test_evaluate_any_object_type(self):
        """Test rule with 'any' object type."""
        engine = RuleEngine()
        engine.add_rule({
            "id": "R001",
            "zone_id": "Z001",
            "object_type": "any",
            "severity": "high",
            "is_active": True
        })

        # Should match person
        matched = engine.evaluate("Z001", "person", "CAM-001")
        assert matched is not None

        # Should also match car
        matched = engine.evaluate("Z001", "car", "CAM-001")
        assert matched is not None


class TestEventManager:
    """Tests for event management."""

    def test_generate_event_id(self, tmp_path):
        """Test event ID generation."""
        manager = EventManager(evidence_dir=str(tmp_path))
        id1 = manager.generate_event_id()
        id2 = manager.generate_event_id()

        assert id1.startswith("EVT-")
        assert id2.startswith("EVT-")
        assert id1 != id2

    def test_cooldown_prevents_duplicates(self, tmp_path):
        """Test that cooldown prevents duplicate events."""
        from unittest.mock import MagicMock

        manager = EventManager(evidence_dir=str(tmp_path))
        manager._cooldown_seconds = 10

        # Mock database session
        mock_db = MagicMock()
        mock_db.add = MagicMock()
        mock_db.commit = MagicMock()
        mock_db.refresh = MagicMock()

        # Create first event
        event1 = manager.create_event(
            db=mock_db,
            event_type="INTRUSION",
            camera_id="CAM-001",
            zone_id="Z001",
            object_type="person",
            tracking_id="P001",
            confidence=0.95,
            severity="high"
        )

        # Try to create duplicate immediately
        event2 = manager.create_event(
            db=mock_db,
            event_type="INTRUSION",
            camera_id="CAM-001",
            zone_id="Z001",
            object_type="person",
            tracking_id="P001",
            confidence=0.95,
            severity="high"
        )

        # Second should be blocked by cooldown
        assert event1 is not None
        assert event2 is None
