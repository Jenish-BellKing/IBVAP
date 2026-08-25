"""
Rule engine for intrusion detection.
"""
from typing import List, Dict, Optional
from datetime import datetime, time
import logging
from sqlalchemy.orm import Session

from app.models.rule import Rule
from app.models.zone import Zone
from app.services.zones.geometry import point_in_polygon, bbox_bottom_center

logger = logging.getLogger(__name__)


class RuleEngine:
    """
    Rule engine for evaluating intrusion detection rules.
    """

    def __init__(self):
        """Initialize rule engine."""
        self.rules: Dict[str, Dict] = {}  # rule_id -> rule_data
        self.zone_rules: Dict[str, List[str]] = {}  # zone_id -> list of rule_ids

    def load_rules_from_db(self, db: Session):
        """Load rules from database."""
        rules = db.query(Rule).filter(Rule.is_active == 1).all()

        self.rules.clear()
        self.zone_rules.clear()

        for rule in rules:
            rule_data = {
                "id": rule.id,
                "name": rule.name,
                "zone_id": rule.zone_id,
                "object_type": rule.object_type,
                "severity": rule.severity,
                "time_start": rule.time_start,
                "time_end": rule.time_end,
                "action": rule.action,
                "is_active": bool(rule.is_active)
            }

            self.rules[rule.id] = rule_data

            if rule.zone_id not in self.zone_rules:
                self.zone_rules[rule.zone_id] = []
            self.zone_rules[rule.zone_id].append(rule.id)

        logger.info(f"Loaded {len(self.rules)} rules from database")

    def add_rule(self, rule_data: dict):
        """Add a new rule."""
        rule_id = rule_data.get('id')
        if not rule_id:
            raise ValueError("Rule ID is required")

        self.rules[rule_id] = rule_data

        zone_id = rule_data.get('zone_id')
        if zone_id:
            if zone_id not in self.zone_rules:
                self.zone_rules[zone_id] = []
            if rule_id not in self.zone_rules[zone_id]:
                self.zone_rules[zone_id].append(rule_id)

        logger.info(f"Added rule: {rule_id}")

    def remove_rule(self, rule_id: str):
        """Remove a rule."""
        if rule_id in self.rules:
            zone_id = self.rules[rule_id].get('zone_id')
            if zone_id and zone_id in self.zone_rules:
                if rule_id in self.zone_rules[zone_id]:
                    self.zone_rules[zone_id].remove(rule_id)
            del self.rules[rule_id]
            logger.info(f"Removed rule: {rule_id}")

    def get_zone_rules(self, zone_id: str) -> List[dict]:
        """Get all rules for a zone."""
        rule_ids = self.zone_rules.get(zone_id, [])
        return [self.rules[rid] for rid in rule_ids if rid in self.rules]

    def is_rule_active(self, rule: dict) -> bool:
        """
        Check if a rule is currently active based on time range.

        Args:
            rule: Rule dictionary

        Returns:
            True if rule is active at current time
        """
        if not rule.get('is_active', True):
            return False

        time_start = rule.get('time_start')
        time_end = rule.get('time_end')

        # If no time range specified, rule is always active
        if time_start is None or time_end is None:
            return True

        current_time = datetime.now().time()

        # Handle overnight time range (e.g., 22:00 - 05:00)
        if time_start > time_end:
            return current_time >= time_start or current_time <= time_end
        else:
            return time_start <= current_time <= time_end

    def evaluate(
        self,
        zone_id: str,
        object_type: str,
        camera_id: str
    ) -> Optional[dict]:
        """
        Evaluate rules for a zone intrusion.

        Args:
            zone_id: Zone ID
            object_type: Type of object (person, car, etc.)
            camera_id: Camera ID

        Returns:
            Matched rule or None
        """
        zone_rules = self.get_zone_rules(zone_id)

        for rule in zone_rules:
            # Check if rule is active at current time
            if not self.is_rule_active(rule):
                continue

            # Check object type match
            rule_object = rule.get('object_type', '').lower()
            if rule_object != 'any' and rule_object != object_type.lower():
                continue

            # Rule matches
            return rule

        return None

    def get_all_rules(self) -> List[dict]:
        """Get all rules."""
        return list(self.rules.values())

    def clear(self):
        """Clear all rules."""
        self.rules.clear()
        self.zone_rules.clear()
