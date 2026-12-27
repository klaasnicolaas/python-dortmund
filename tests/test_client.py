"""Exercise the API boundary without network access."""

import unittest
from unittest.mock import AsyncMock, MagicMock, patch

from aiohttp import ClientConnectionError

from dortmund import DortmundError, StadtDortmund

META = {"metas": {"default": {"data_processed": "revision-1"}}}


def row(i=0):
    return {
        "recordid": f"{i:040x}",
        "geo_point_2d": {"lon": 7.45, "lat": 51.51},
        "zugang": "öffentlich",
        "strassenname": None,
        "extra": "original",
    }


def page(total, start=0):
    return {
        "total_count": total,
        "results": [row(i) for i in range(start, min(start + 100, total))],
    }


class ClientTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.client = StadtDortmund()
        self.get = AsyncMock()
        self.client._get = self.get

    async def test_complete(self):
        self.get.side_effect = [META, page(101), page(101, 100), META]
        result = await self.client.parking_collection(max_records=101)
        self.assertEqual(
            (result.total_count, result.pages_fetched, result.source_version),
            (101, 2, "revision-1"),
        )
        self.assertTrue(result.complete)
        self.assertEqual(result.records[0].source_attributes, row())
        self.assertEqual(result.records[0].id, row()["recordid"])
        self.assertEqual(
            result.records[0].geometry, {"type": "Point", "coordinates": [7.45, 51.51]}
        )
        for i, offset in enumerate([0, 100], 1):
            self.assertEqual(
                self.get.call_args_list[i].kwargs,
                {
                    "select": "*,recordid",
                    "where": "zugang='öffentlich'",
                    "order_by": "recordid",
                    "limit": 100,
                    "offset": offset,
                },
            )

    async def test_empty_and_exact_page(self):
        for total in (0, 100):
            self.get.side_effect = [META, page(total), META]
            result = await self.client.parking_collection()
            self.assertEqual((result.total_count, result.pages_fetched), (total, 1))

    async def test_inconsistent_responses(self):
        for responses in [
            [{}],
            [{"metas": {"default": {"data_processed": ""}}}],
            [META, page(1), {"metas": {"default": {"data_processed": "revision-2"}}}],
            [META, page(101), page(102, 100)],
            [META, page(101), {"total_count": 101, "results": [row(1)]}],
            [META, {"total_count": 2, "results": [row()]}],
            [META, {"total_count": 1, "results": [row(), row(1)]}],
            [META, {"total_count": True, "results": [row()]}],
            [META, {"total_count": 10001, "results": []}],
            [META, {"total_count": 0, "results": None}],
        ]:
            with self.subTest(responses=responses), self.assertRaises(DortmundError):
                self.get.side_effect = responses
                await self.client.parking_collection()

    async def test_ceiling(self):
        for limit in [True, 0, 1.1, 10001]:
            with self.assertRaises(DortmundError):
                await self.client.parking_collection(max_records=limit)
        self.get.assert_not_called()
        self.get.side_effect = [META, page(2)]
        with self.assertRaises(DortmundError):
            await self.client.parking_collection(max_records=1)

    async def test_invalid_claims(self):
        for fields in [{"recordid": bad} for bad in (None, 1, "", " abc")] + [
            {"zugang": "privat"},
            {"strassenname": 42},
            {"geo_point_2d": None},
            *[
                {"geo_point_2d": {"lon": x, "lat": y}}
                for x, y in [
                    (True, 51),
                    (7, None),
                    (7, 91),
                    (181, 51),
                    (float("nan"), 51),
                ]
            ],
        ]:
            with self.subTest(fields=fields), self.assertRaises(DortmundError):
                self.get.side_effect = [
                    META,
                    {"total_count": 1, "results": [row() | fields]},
                ]
                await self.client.parking_collection()

    async def test_external_session_and_transport_errors(self):
        for error in (ClientConnectionError(), TimeoutError(), ValueError()):
            session = MagicMock()
            session.get.return_value.__aenter__.side_effect = error
            with self.assertRaises(DortmundError):
                async with StadtDortmund(session) as client:
                    await client.parking_collection()
            session.close.assert_not_called()

    async def test_owned_session_closed_on_bad_payload(self):
        with patch("dortmund.client.ClientSession") as factory:
            session = factory.return_value
            session.close = AsyncMock()
            response = session.get.return_value.__aenter__.return_value
            response.raise_for_status = MagicMock()
            response.json = AsyncMock(return_value=[])
            with self.assertRaises(DortmundError):
                async with StadtDortmund() as client:
                    await client.parking_collection()
            session.close.assert_awaited_once()
