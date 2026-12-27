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

Asynchronous Python client for Dortmund.

## About

An asynchronous Python 3.13+ client for the [municipal disabled parking dataset](https://open-data.dortmund.de/explore/dataset/fb66-behindertenstellplaetze/), published by Stadt Dortmund, Tiefbauamt under [DL-DE-Zero 2.0](https://www.govdata.de/dl-de/zero-2-0).

## Installation

From a checkout, run `uv sync --locked`.

## Datasets

The client explicitly requests `recordid`, selects `zugang='öffentlich'` and orders pages of 100 by ID. Each record retains the raw row and a GeoJSON point in longitude, latitude order. Portal IDs may change after reprocessing. The processing timestamp describes the dataset, not an individual observation. Public access says nothing about occupancy or capacity.

Pass an existing aiohttp session to manage your own connection settings. The client closes only its own session. A complete empty result is valid. Invalid responses, changed processing timestamps or counts, duplicate IDs and totals over `max_records` (1–10,000, default 10,000) raise `DortmundError`. These checks cannot guarantee a transactional snapshot.

### Example

```python
import asyncio
from dortmund import StadtDortmund, ParkingType


async def main():
    async with StadtDortmund() as client:
        result = await client.parking_collection(parking_type=ParkingType.PUBLIC)
    print(result.total_count, result.pages_fetched, result.source_version)


asyncio.run(main())
```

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

Generated packages use `uv_build` for builds. The GPL/LGPL choices use the current SPDX identifiers `GPL-3.0-only` and `LGPL-3.0-only`.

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

To update the [syrupy](https://github.com/tophat/syrupy) snapshot tests:

```bash
uv run pytest --snapshot-update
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


<!-- LINKS FROM PLATFORM -->


<!-- MARKDOWN LINKS & IMAGES -->
[build-shield]: https://github.com/klaasnicolaas/python-dortmund/actions/workflows/tests.yaml/badge.svg
[build-url]: https://github.com/klaasnicolaas/python-dortmund/actions/workflows/tests.yaml
[codecov-shield]: https://codecov.io/gh/klaasnicolaas/python-dortmund/branch/main/graph/badge.svg?token=TOKEN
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
