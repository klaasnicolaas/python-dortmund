"""Read public disabled parking locations from the Dortmund Open Data Platform."""

import asyncio

from dortmund import AccessType, ODPDortmund


async def main() -> None:
    """List public disabled parking locations in Dortmund."""
    async with ODPDortmund() as client:
        collection = await client.parking_collection(access_type=AccessType.PUBLIC)

    print(f"Found {collection.total_count} locations")
    for spot in collection.records:
        longitude, latitude = spot.geometry["coordinates"]
        print(spot.id, spot.source_attributes.get("strassenname"), longitude, latitude)


if __name__ == "__main__":
    asyncio.run(main())
