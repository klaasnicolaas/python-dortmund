"""Collect Dortmund's municipal Behindertenstellplätze selection."""

from dataclasses import dataclass
from enum import StrEnum
from typing import Any, Self

from aiohttp import ClientError, ClientSession, ClientTimeout

DATASET = "https://open-data.dortmund.de/api/explore/v2.1/catalog/datasets/fb66-behindertenstellplaetze"
PAGE_SIZE = 100
MAX_RECORDS = 10000


class DortmundError(Exception):
    """The source could not provide a complete, consistent collection."""


class ParkingType(StrEnum):
    """Supported source access classifications."""

    PUBLIC = "öffentlich"


@dataclass(frozen=True, slots=True)
class ParkingRecord:
    """Original portal ID, GeoJSON point and unmodified source row."""

    id: str
    geometry: dict[str, Any]
    source_attributes: dict[str, Any]

    @classmethod
    def parse(cls, row: dict[str, Any], selection: ParkingType) -> Self:
        """Reject unexpected access, identifiers and malformed positions."""
        if not isinstance(row, dict) or row.get("zugang") != selection.value:
            raise DortmundError("Record outside requested access selection")
        identity = row.get("recordid")
        if (
            not isinstance(identity, str)
            or not identity
            or identity.strip() != identity
        ):
            raise DortmundError("Invalid recordid")
        point = row.get("geo_point_2d")
        if not isinstance(point, dict):
            raise DortmundError("Missing geo_point_2d")
        lon, lat = point.get("lon"), point.get("lat")
        if (
            type(lon) not in (int, float)
            or type(lat) not in (int, float)
            or not -180 <= lon <= 180
            or not -90 <= lat <= 90
        ):
            raise DortmundError("Invalid coordinates")
        if row.get("strassenname") is not None and not isinstance(
            row["strassenname"], str
        ):
            raise DortmundError("Invalid strassenname")
        return cls(identity, {"type": "Point", "coordinates": [lon, lat]}, row.copy())


@dataclass(frozen=True, slots=True)
class ParkingCollection:
    """Evidence for a complete read of the selected records."""

    records: list[ParkingRecord]
    total_count: int
    pages_fetched: int
    source_version: str
    complete: bool = True


class StadtDortmund:
    """Read the city API using an optional caller-owned session."""

    def __init__(self, session: ClientSession | None = None) -> None:
        self._session = session
        self._owned = session is None

    async def __aenter__(self) -> Self:
        return self

    async def __aexit__(self, *_exc: object) -> None:
        await self.close()

    async def close(self) -> None:
        """Release only sessions created by the client."""
        if self._owned and self._session is not None:
            await self._session.close()
            self._session = None

    async def _get(self, path: str = "", **params: str | int) -> dict[str, Any]:
        if self._session is None:
            self._session = ClientSession(trust_env=True)
        try:
            async with self._session.get(
                DATASET + path, params=params, timeout=ClientTimeout(total=30)
            ) as response:
                response.raise_for_status()
                payload = await response.json()
        except (ClientError, TimeoutError, ValueError) as exc:
            raise DortmundError("Dortmund request failed") from exc
        if not isinstance(payload, dict):
            raise DortmundError("Expected a JSON object")
        return payload

    async def _version(self) -> str:
        metadata = await self._get()
        try:
            version = metadata["metas"]["default"]["data_processed"]
        except (KeyError, TypeError) as exc:
            raise DortmundError("Missing dataset processing time") from exc
        if not isinstance(version, str) or not version.strip():
            raise DortmundError("Invalid dataset processing time")
        return version

    async def parking_collection(
        self,
        *,
        parking_type: ParkingType = ParkingType.PUBLIC,
        max_records: int = MAX_RECORDS,
    ) -> ParkingCollection:
        """Fetch all public points, failing closed on count or revision changes."""
        if not isinstance(parking_type, ParkingType):
            raise DortmundError("Unsupported parking type")
        if type(max_records) is not int or not 1 <= max_records <= MAX_RECORDS:
            raise DortmundError("Invalid record ceiling")
        version = await self._version()
        records: list[ParkingRecord] = []
        seen: set[str] = set()
        total = None
        pages = 0
        while total is None or len(records) < total:
            page = await self._get(
                "/records",
                select="*,recordid",
                where=f"zugang='{parking_type.value}'",
                order_by="recordid",
                limit=PAGE_SIZE,
                offset=len(records),
            )
            count = page.get("total_count")
            if type(count) is not int or not 0 <= count <= max_records:
                raise DortmundError("Invalid or excessive total_count")
            if total is not None and total != count:
                raise DortmundError("Selection count changed")
            total = count
            rows = page.get("results")
            if not isinstance(rows, list) or len(rows) != min(
                PAGE_SIZE, total - len(records)
            ):
                raise DortmundError("Unexpected page size")
            for row in rows:
                record = ParkingRecord.parse(row, parking_type)
                if record.id in seen:
                    raise DortmundError("Duplicate recordid")
                seen.add(record.id)
                records.append(record)
            pages += 1
        if await self._version() != version:
            raise DortmundError("Dataset changed during collection")
        return ParkingCollection(records, total, pages, version)
