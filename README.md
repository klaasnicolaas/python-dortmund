# Dortmund

An asynchronous Python 3.13+ client for the [municipal disabled parking dataset](https://open-data.dortmund.de/explore/dataset/fb66-behindertenstellplaetze/), published by Stadt Dortmund, Tiefbauamt under [DL-DE-Zero 2.0](https://www.govdata.de/dl-de/zero-2-0).

```python
import asyncio
from dortmund import StadtDortmund, ParkingType

async def main():
    async with StadtDortmund() as client:
        result = await client.parking_collection(parking_type=ParkingType.PUBLIC)
    print(result.total_count, result.pages_fetched, result.source_version)

asyncio.run(main())
```

The client explicitly requests `recordid`, selects `zugang='öffentlich'` and orders pages of 100 by ID. Each record retains the raw row and a GeoJSON point in longitude, latitude order. Portal IDs may change after reprocessing. The processing timestamp describes the dataset, not an individual observation. Public access says nothing about occupancy or capacity.

Pass an existing aiohttp session to manage your own connection settings. The client closes only its own session. A complete empty result is valid. Invalid responses, changed processing timestamps or counts, duplicate IDs and totals over `max_records` (1–10,000, default 10,000) raise `DortmundError`. These checks cannot guarantee a transactional snapshot.

Run `uv run python -m unittest discover -s tests` for offline tests and `uv build` for distributions.
