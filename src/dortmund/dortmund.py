"""Asynchronous Dortmund open data client."""

from typing import Any, Self

from aiohttp import ClientError, ClientSession, ClientTimeout

from .const import DATASET, MAX_RECORDS, PAGE_SIZE
from .exceptions import ODPDortmundConnectionError, ODPDortmundError
from .models import AccessType, ParkingCollection, ParkingSpot


class ODPDortmund:
    """Read the city API using an optional caller-owned session."""

    def __init__(self, session: ClientSession | None = None) -> None:
        """Reuse an optional caller-managed session."""
        self._session = session
        self._owned = session is None

    async def __aenter__(self) -> Self:
        """Enter the client context."""
        return self

    async def __aexit__(self, *_exc: object) -> None:
        """Release owned resources."""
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
            msg = "Dortmund request failed"
            raise ODPDortmundConnectionError(msg) from exc
        if not isinstance(payload, dict):
            msg = "Expected a JSON object"
            raise ODPDortmundError(msg)
        return payload

    async def _version(self) -> str:
        metadata = await self._get()
        try:
            version = metadata["metas"]["default"]["data_processed"]
        except (KeyError, TypeError) as exc:
            msg = "Missing dataset processing time"
            raise ODPDortmundError(msg) from exc
        if not isinstance(version, str) or not version.strip():
            msg = "Invalid dataset processing time"
            raise ODPDortmundError(msg)
        return version

    async def parking_collection(
        self,
        *,
        access_type: AccessType = AccessType.PUBLIC,
        max_records: int = MAX_RECORDS,
    ) -> ParkingCollection:
        """Fetch all public points, failing closed on count or revision changes."""
        if not isinstance(access_type, AccessType):
            msg = "Unsupported access type"
            raise ODPDortmundError(msg)
        if type(max_records) is not int or not 1 <= max_records <= MAX_RECORDS:
            msg = "Invalid record ceiling"
            raise ODPDortmundError(msg)
        version = await self._version()
        records: list[ParkingSpot] = []
        seen: set[str] = set()
        total = None
        pages = 0
        while total is None or len(records) < total:
            page = await self._get(
                "/records",
                select="*,recordid",
                where=f"zugang='{access_type.value}'",
                order_by="recordid",
                limit=PAGE_SIZE,
                offset=len(records),
            )
            count = page.get("total_count")
            if type(count) is not int or not 0 <= count <= max_records:
                msg = "Invalid or excessive total_count"
                raise ODPDortmundError(msg)
            if total is not None and total != count:
                msg = "Selection count changed"
                raise ODPDortmundError(msg)
            total = count
            rows = page.get("results")
            if not isinstance(rows, list) or len(rows) != min(
                PAGE_SIZE, total - len(records)
            ):
                msg = "Unexpected page size"
                raise ODPDortmundError(msg)
            for row in rows:
                record = ParkingSpot.parse(row, access_type)
                if record.id in seen:
                    msg = "Duplicate recordid"
                    raise ODPDortmundError(msg)
                seen.add(record.id)
                records.append(record)
            pages += 1
        if await self._version() != version:
            msg = "Dataset changed during collection"
            raise ODPDortmundError(msg)
        return ParkingCollection(records, total, pages, version)
