"""Dortmund source records."""

from dataclasses import dataclass
from enum import StrEnum
from typing import Any, Self

from .exceptions import ODPDortmundError


class AccessType(StrEnum):
    """Supported source access classifications."""

    PUBLIC = "öffentlich"


@dataclass(frozen=True, slots=True)
class ParkingSpot:
    """Original portal ID, GeoJSON point and unmodified source row."""

    id: str
    geometry: dict[str, Any]
    source_attributes: dict[str, Any]

    @classmethod
    def parse(cls, row: dict[str, Any], selection: AccessType) -> Self:
        """Reject unexpected access, identifiers and malformed positions."""
        if not isinstance(row, dict) or row.get("zugang") != selection.value:
            msg = "Record outside requested access selection"
            raise ODPDortmundError(msg)
        identity = row.get("recordid")
        if (
            not isinstance(identity, str)
            or not identity
            or identity.strip() != identity
        ):
            msg = "Invalid recordid"
            raise ODPDortmundError(msg)
        point = row.get("geo_point_2d")
        if not isinstance(point, dict):
            msg = "Missing geo_point_2d"
            raise ODPDortmundError(msg)
        lon, lat = point.get("lon"), point.get("lat")
        if (
            type(lon) not in (int, float)
            or type(lat) not in (int, float)
            or not -180 <= lon <= 180
            or not -90 <= lat <= 90
        ):
            msg = "Invalid coordinates"
            raise ODPDortmundError(msg)
        if row.get("strassenname") is not None and not isinstance(
            row["strassenname"], str
        ):
            msg = "Invalid strassenname"
            raise ODPDortmundError(msg)
        return cls(identity, {"type": "Point", "coordinates": [lon, lat]}, row.copy())


@dataclass(frozen=True, slots=True)
class ParkingCollection:
    """Evidence for a complete read of the selected records."""

    records: list[ParkingSpot]
    total_count: int
    pages_fetched: int
    source_version: str
    complete: bool = True
