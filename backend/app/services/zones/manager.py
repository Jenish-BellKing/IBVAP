"""
Zone manager for handling multiple surveillance zones.
"""
import yaml
from typing import List, Dict, Optional
from pathlib import Path
import logging
from sqlalchemy.orm import Session

from app.models.zone import Zone
from app.services.zones.geometry import point_in_polygon, bbox_center, bbox_bottom_center

logger = logging.getLogger(__name__)


class ZoneManager:
    """
    Manages surveillance zones for cameras.
    """

    def __init__(self):
        """Initialize zone manager."""
        self.zones: Dict[str, Dict] = {}  # zone_id -> zone_data
        self.camera_zones: Dict[str, List[str]] = {}  # camera_id -> list of zone_ids

    def load_zones_from_db(self, db: Session):
        """Load zones from database."""
        zones = db.query(Zone).filter(Zone.is_active == 1).all()

        self.zones.clear()
        self.camera_zones.clear()

        for zone in zones:
            zone_data = {
                "id": zone.id,
                "name": zone.name,
                "camera_id": zone.camera_id,
                "zone_type": zone.zone_type,
                "polygon": zone.polygon,
                "is_active": bool(zone.is_active)
            }

            self.zones[zone.id] = zone_data

            if zone.camera_id not in self.camera_zones:
                self.camera_zones[zone.camera_id] = []
            self.camera_zones[zone.camera_id].append(zone.id)

        logger.info(f"Loaded {len(self.zones)} zones from database")

    def load_zones_from_yaml(self, config_path: str):
        """Load zones from YAML configuration file."""
        path = Path(config_path)
        if not path.exists():
            logger.warning(f"Zones config file not found: {config_path}")
            return

        with open(path, 'r') as f:
            config = yaml.safe_load(f)

        zones = config.get('zones', [])

        for zone_config in zones:
            zone_id = zone_config.get('id')
            if not zone_id:
                continue

            self.zones[zone_id] = {
                "id": zone_id,
                "name": zone_config.get('name', f'Zone {zone_id}'),
                "camera_id": zone_config.get('camera_id', 'default'),
                "zone_type": zone_config.get('type', 'restricted'),
                "polygon": zone_config.get('polygon', []),
                "is_active": zone_config.get('is_active', True)
            }

            camera_id = self.zones[zone_id]["camera_id"]
            if camera_id not in self.camera_zones:
                self.camera_zones[camera_id] = []
            self.camera_zones[camera_id].append(zone_id)

        logger.info(f"Loaded {len(zones)} zones from {config_path}")

    def add_zone(self, zone_data: dict):
        """Add a new zone."""
        zone_id = zone_data.get('id')
        if not zone_id:
            raise ValueError("Zone ID is required")

        self.zones[zone_id] = zone_data

        camera_id = zone_data.get('camera_id', 'default')
        if camera_id not in self.camera_zones:
            self.camera_zones[camera_id] = []
        if zone_id not in self.camera_zones[camera_id]:
            self.camera_zones[camera_id].append(zone_id)

        logger.info(f"Added zone: {zone_id}")

    def remove_zone(self, zone_id: str):
        """Remove a zone."""
        if zone_id in self.zones:
            camera_id = self.zones[zone_id].get('camera_id')
            if camera_id in self.camera_zones:
                if zone_id in self.camera_zones[camera_id]:
                    self.camera_zones[camera_id].remove(zone_id)
            del self.zones[zone_id]
            logger.info(f"Removed zone: {zone_id}")

    def get_zone(self, zone_id: str) -> Optional[dict]:
        """Get a specific zone."""
        return self.zones.get(zone_id)

    def get_camera_zones(self, camera_id: str) -> List[dict]:
        """Get all zones for a camera."""
        zone_ids = self.camera_zones.get(camera_id, [])
        return [self.zones[zid] for zid in zone_ids if zid in self.zones]

    def check_point_in_zone(self, point: tuple, zone_id: str) -> bool:
        """Check if a point is inside a specific zone."""
        zone = self.get_zone(zone_id)
        if not zone:
            return False

        polygon = zone.get('polygon', [])
        return point_in_polygon(point, polygon)

    def check_object_in_zones(
        self,
        bbox: dict,
        camera_id: str,
        use_bottom_center: bool = True
    ) -> List[str]:
        """
        Check which zones an object is inside.

        Args:
            bbox: Bounding box dictionary
            camera_id: Camera ID
            use_bottom_center: Use bottom center (feet) for point, else center

        Returns:
            List of zone IDs the object is inside
        """
        if use_bottom_center:
            point = bbox_bottom_center(bbox)
        else:
            point = bbox_center(bbox)

        zones_in = []
        camera_zones = self.get_camera_zones(camera_id)

        for zone in camera_zones:
            polygon = zone.get('polygon', [])
            if point_in_polygon(point, polygon):
                zones_in.append(zone['id'])

        return zones_in

    def get_all_zones(self) -> List[dict]:
        """Get all zones."""
        return list(self.zones.values())

    def clear(self):
        """Clear all zones."""
        self.zones.clear()
        self.camera_zones.clear()
