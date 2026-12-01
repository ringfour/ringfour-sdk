# Ringfour SDK

Pure Python client for the Ringfour agent. Installable distribution: `ringfour-sdk`; Python import: `ringfour`. The core needs websockets, NumPy and Pydantic, with no ROS installation.

## Versioned local wheels

The Apps preview uses a self-contained local wheel bundle, built with `uv` and
consumed without sibling repositories, Runner's wheelhouse, or a package-feed
account. Platform owns the bundle builder and optional runtime; the SDK remains
an independent Python package with no Platform service/configuration dependency.

Build instructions and the bundle contract live in
`../ringfour-platform/docs/python-distribution.md`. An integrator provides the
versioned bundle containing `wheels/`, hash-locked requirements and a manifest.
From the extracted bundle's `linux-amd64` directory:

```sh
uv venv --python 3.13 .venv
uv pip install --python .venv/bin/python --no-index --find-links wheels \
  --require-hashes --only-binary=:all: -r requirements-sdk.txt
.venv/bin/python -c "from ringfour import Robot; print(Robot.imu)"
```

The SDK wheel is pure Python and declares Python >=3.10 support. The bundled
complete dependency locks target CPython 3.13 on glibc Linux amd64/arm64.
Distribution version `1.0.0` and Agent wire protocol `1` are independent. The older Platform wheel bundle retains its original SDK pin.
Identify this preview's exact bytes by the bundle's checksum manifest; earlier
local development wheels are not interchangeable. Never replace a distributed
bundle: changed package contents require a new distribution version. The SDK GitHub Actions workflow publishes wheels, source distributions and SHA256 checksums for matching `v1.0.0` tags after local tests and artifact installation checks.

## Build from source

From this repository:

```sh
uv pip install -e '.[dev]'
SOURCE_DATE_EPOCH=$(git show -s --format=%ct HEAD) uv build --wheel --build-constraints build-constraints.txt
```

```python
from ringfour import Robot

with Robot("ws://127.0.0.1:10101") as robot:
    print(robot.name, robot.capabilities)
```

Use a running agent configured by the robot integrator. Network operation permission is a deployment policy; a connection alone does not grant motion authority. TCP arrays use NET, allowing the SDK to run natively on macOS.

- [API reference](docs/api-reference.md)
- [Generated types](docs/types-reference.md) and [wire schema](protocol.json)
- [Examples, recipes and course](../ringfour-missions/README.md)
- [Platform tests and dashboard](../ringfour-testing/README.md)
- [Current hardening contracts](../ringfour-testing/docs/milestone-c.md) and [migration notes](../ringfour-testing/MIGRATION.md)

Teaching and mission code live in `../ringfour-missions`, hardening acceptance records in `../ringfour-testing`. This repository owns the client, shared models, protocol/schema generators and current API reference. Optional client-side solvers are available through `ringfour-sdk[kinematics]`.


## Public Python SDK documentation

The authored pages are in [public-docs/sdk](public-docs/sdk/index.md).
The tagged release workflow validates them against the built wheel and ships
`ringfour-sdk-docs.tar.gz` alongside the package and `SHA256SUMS`.
The bundle includes generated reference material and a manifest identifying the
component version, release tag, and source commit.
