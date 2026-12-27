# Dortmund

<!-- PROJECT SHIELDS -->
[![GitHub Release][releases-shield]][releases]
[![Python Versions][python-versions-shield]][pypi]
![Project Stage][project-stage-shield]
![Project Maintenance][maintenance-shield]
[![License][license-shield]](LICENSE)

[![GitHub Activity][commits-shield]][commits-url]
[![PyPi Downloads][downloads-shield]][downloads-url]
[![GitHub Last Commit][last-commit-shield]][commits-url]
[![Open in Dev Containers][devcontainer-shield]][devcontainer]

[![Build Status][build-shield]][build-url]
[![Typing Status][typing-shield]][typing-url]
[![Code Coverage][codecov-shield]][codecov-url]
[![OpenSSF Scorecard][scorecard-shield]][scorecard-url]

Asynchronous Python client for the open datasets of Dortmund (Germany).

## About

Use `dortmund` to retrieve public disabled parking locations from the
[Open Data Platform of Dortmund][api]. The client handles pagination and
returns each location with its original source fields and coordinates.

## Installation

```bash
pip install dortmund
```

## Datasets

- [Disabled parking spaces / Behindertenstellplätze][parking] · Stadt Dortmund, Tiefbauamt · [DL-DE-Zero 2.0][licence]

<details>
<summary>ParkingSpot fields</summary>

| Field | Type | Description |
| :---- | :--- | :---------- |
| `id` | `str` | Original portal `recordid`, including leading zeros. IDs may change when the city reprocesses the dataset. |
| `geometry` | `dict` | GeoJSON point with WGS84 coordinates in longitude, latitude order. |
| `source_attributes` | `dict` | Original row, including `strassenname`, `zugang` and `geo_point_2d`. |

</details>

## Example

```python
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
```

You can also run the [parking example](examples/parking.py) from a checkout.

## Complete parking collection

`parking_collection()` selects public locations (`zugang='öffentlich'`) by
default. Each point represents a location. The dataset does not report
capacity or live availability.

The returned `ParkingCollection` contains the list of `ParkingSpot` objects
in `records`, the reported `total_count`, `pages_fetched` and `source_version`.
The version is the dataset processing timestamp. Individual observation
dates are unknown.

The client reads pages of 100 ordered by `recordid` and checks the dataset
version before and after retrieval. A successful result has `complete=True`,
even for an empty selection. Set `max_records` to a value from 1 to 10,000
(default 10,000). Exceeding the limit raises `ODPDortmundError`, as do
duplicate IDs, invalid records, incomplete pages and changes in count or
version. Request failures raise `ODPDortmundConnectionError`, a subclass
of `ODPDortmundError`.

Pass an existing `aiohttp.ClientSession` to `ODPDortmund(session=...)` to
reuse connections. The client closes only sessions it creates.

## Contributing

This is an active open-source project. We are always open to people who want to
use the code or contribute to it.

We've set up a separate document for our
[contribution guidelines](CONTRIBUTING.md).

Thank you for being involved! :heart_eyes:

## Setting up development environment

The simplest way to begin is by utilizing the [Dev Container][devcontainer]
feature of Visual Studio Code or by opening a CodeSpace directly on GitHub.
By clicking the button below you immediately start a Dev Container in Visual Studio Code.

[![Open in Dev Containers][devcontainer-shield]][devcontainer]

This Python project relies on [uv][uv] as its dependency manager,
providing comprehensive management and control over project dependencies.

You need at least:

- Python 3.13+
- [uv][uv-install]

### Installation

Install all packages, including all development requirements:

```bash
uv sync --locked
```

_uv creates a project virtual environment in `.venv` and installs the locked dependencies._

### Prek

This repository uses the [prek][prek] framework, all changes
are linted and tested with each commit. To setup the prek check, run:

```bash
uv run prek install
```

And to run all checks and tests manually, use the following command:

```bash
uv run prek run --all-files
```

### Testing

It uses [pytest](https://docs.pytest.org/en/stable/) as the test framework. To run the tests:

```bash
uv run pytest
```

## License

MIT License

Copyright (c) 2026 Klaas Schoute

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.


[api]: https://open-data.dortmund.de/
[parking]: https://open-data.dortmund.de/explore/dataset/fb66-behindertenstellplaetze/
[licence]: https://www.govdata.de/dl-de/zero-2-0


<!-- MARKDOWN LINKS & IMAGES -->
[build-shield]: https://github.com/klaasnicolaas/python-dortmund/actions/workflows/tests.yaml/badge.svg
[build-url]: https://github.com/klaasnicolaas/python-dortmund/actions/workflows/tests.yaml
[codecov-shield]: https://codecov.io/gh/klaasnicolaas/python-dortmund/branch/main/graph/badge.svg
[codecov-url]: https://codecov.io/gh/klaasnicolaas/python-dortmund
[commits-shield]: https://img.shields.io/github/commit-activity/y/klaasnicolaas/python-dortmund.svg
[commits-url]: https://github.com/klaasnicolaas/python-dortmund/commits/main
[devcontainer-shield]: https://img.shields.io/static/v1?label=Dev%20Containers&message=Open&color=blue&logo=visualstudiocode
[devcontainer]: https://vscode.dev/redirect?url=vscode://ms-vscode-remote.remote-containers/cloneInVolume?url=https://github.com/klaasnicolaas/python-dortmund
[downloads-shield]: https://img.shields.io/pypi/dm/dortmund
[downloads-url]: https://pypistats.org/packages/dortmund
[last-commit-shield]: https://img.shields.io/github/last-commit/klaasnicolaas/python-dortmund.svg
[license-shield]: https://img.shields.io/github/license/klaasnicolaas/python-dortmund.svg
[maintenance-shield]: https://img.shields.io/maintenance/yes/2026.svg
[project-stage-shield]: https://img.shields.io/badge/project%20stage-experimental-yellow.svg
[pypi]: https://pypi.org/project/dortmund/
[python-versions-shield]: https://img.shields.io/pypi/pyversions/dortmund
[releases-shield]: https://img.shields.io/github/release/klaasnicolaas/python-dortmund.svg
[releases]: https://github.com/klaasnicolaas/python-dortmund/releases
[scorecard-shield]: https://api.scorecard.dev/projects/github.com/klaasnicolaas/python-dortmund/badge
[scorecard-url]: https://scorecard.dev/viewer/?uri=github.com/klaasnicolaas/python-dortmund
[typing-shield]: https://github.com/klaasnicolaas/python-dortmund/actions/workflows/typing.yaml/badge.svg
[typing-url]: https://github.com/klaasnicolaas/python-dortmund/actions/workflows/typing.yaml

[uv-install]: https://docs.astral.sh/uv/getting-started/installation/
[uv]: https://docs.astral.sh/uv/
[prek]: https://github.com/j178/prek
