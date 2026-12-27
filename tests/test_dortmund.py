"""Check pagination, identity, error handling and session ownership."""

from typing import Any
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from aiohttp import ClientConnectionError

from dortmund import (
    AccessType,
    ODPDortmund,
    ODPDortmundConnectionError,
    ODPDortmundError,
    ParkingSpot,
)

META = {"metas": {"default": {"data_processed": "revision-1"}}}


def row(index: int = 0) -> dict[str, Any]:
    """Build a portal row with nullable fields and leading zeros."""
    return {
        "recordid": f"{index:040x}",
        "geo_point_2d": {"lon": 7.45, "lat": 51.51},
        "zugang": "öffentlich",
        "strassenname": None,
        "extra": "original",
    }


def page(total: int, start: int = 0) -> dict[str, Any]:
    """Return one page including the selection-wide count."""
    return {
        "total_count": total,
        "results": [row(i) for i in range(start, min(start + 100, total))],
    }


def session_for(*payloads: object) -> MagicMock:
    """Respond at the aiohttp boundary, exercising the real parser."""
    session = MagicMock()
    response = MagicMock()
    response.json = AsyncMock(side_effect=payloads)
    session.get.return_value.__aenter__.return_value = response
    return session


@pytest.mark.parametrize("total", [0, 100, 101, 368])
async def test_complete(total: int) -> None:
    """Include an empty read, exact page, and short final pages."""
    offsets = list(range(0, total, 100)) or [0]
    session = session_for(META, *(page(total, i) for i in offsets), META)
    async with ODPDortmund(session) as client:
        result = await client.parking_collection(access_type=AccessType.PUBLIC)
    assert result.complete
    assert result.total_count == len(result.records) == total
    assert result.pages_fetched == len(offsets)
    assert result.source_version == "revision-1"
    if total:
        assert isinstance(result.records[0], ParkingSpot)
        assert result.records[0].source_attributes == row()
        assert result.records[0].id == row()["recordid"]
        assert result.records[0].geometry == {
            "type": "Point",
            "coordinates": [7.45, 51.51],
        }
    for i, offset in enumerate(offsets, 1):
        assert session.get.call_args_list[i].kwargs["params"] == {
            "select": "*,recordid",
            "where": "zugang='öffentlich'",
            "order_by": "recordid",
            "limit": 100,
            "offset": offset,
        }
    session.close.assert_not_called()


@pytest.mark.parametrize(
    "responses",
    [
        [{}],
        [{"metas": {"default": {"data_processed": ""}}}],
        [META, page(1), {"metas": {"default": {"data_processed": "revision-2"}}}],
        [META, page(101), page(102, 100)],
        [META, page(101), {"total_count": 101, "results": [row()]}],
        [META, {"total_count": 2, "results": [row()]}],
        [META, {"total_count": 1, "results": [row(), row(1)]}],
        [META, {"total_count": True, "results": [row()]}],
        [META, {"total_count": 10001, "results": []}],
        [META, {"total_count": 0, "results": None}],
    ],
)
async def test_inconsistent(responses: list[object]) -> None:
    """No partial or mixed revision may pass."""
    client = ODPDortmund(session_for(*responses))
    with pytest.raises(ODPDortmundError):
        await client.parking_collection()


@pytest.mark.parametrize("limit", [True, 0, 1, 10001])
async def test_ceiling(limit: int) -> None:
    """Never truncate a collection to a caller limit."""
    client = ODPDortmund(session_for(META, page(2)))
    with pytest.raises(ODPDortmundError):
        await client.parking_collection(max_records=limit)


@pytest.mark.parametrize(
    "fields",
    [
        *[{"recordid": bad} for bad in (None, 1, "", " abc")],
        {"zugang": "privat"},
        {"strassenname": 42},
        {"geo_point_2d": None},
        *[
            {"geo_point_2d": {"lon": x, "lat": y}}
            for x, y in [(True, 51), (7, None), (7, 91), (181, 51), (float("nan"), 51)]
        ],
    ],
)
async def test_invalid_claims(fields: dict[str, Any]) -> None:
    """Reject malformed identity, access or point values."""
    client = ODPDortmund(
        session_for(META, {"total_count": 1, "results": [row() | fields]})
    )
    with pytest.raises(ODPDortmundError):
        await client.parking_collection()


@pytest.mark.parametrize(
    "payload", [ClientConnectionError(), TimeoutError(), ValueError(), []]
)
async def test_owned_session_closed(payload: object) -> None:
    """Release connections even when transport or parsing fails."""
    expected = (
        ODPDortmundConnectionError
        if isinstance(payload, Exception)
        else ODPDortmundError
    )
    session = session_for(payload)
    session.close = AsyncMock()
    with (
        patch("dortmund.dortmund.ClientSession", return_value=session),
        pytest.raises(expected),
    ):
        async with ODPDortmund() as client:
            await client.parking_collection()
    session.close.assert_awaited_once()


async def test_invalid_selection() -> None:
    """Reject unsupported selections before contacting the city."""
    session = session_for()
    client = ODPDortmund(session)
    with pytest.raises(ODPDortmundError, match="Unsupported access type"):
        await client.parking_collection(access_type=MagicMock())
    session.get.assert_not_called()
