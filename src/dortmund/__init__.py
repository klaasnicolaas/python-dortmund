"""Public interface for Dortmund open data."""

from .client import (
    DortmundError,
    ParkingCollection,
    ParkingRecord,
    ParkingType,
    StadtDortmund,
)

__all__ = [
    "DortmundError",
    "ParkingCollection",
    "ParkingRecord",
    "ParkingType",
    "StadtDortmund",
]
