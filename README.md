# Synthetic evidence lookup

A standalone FastMCP integration that looks up two invented widget observations from a local SQLite fixture. The `get_evidence(record_id)` tool accepts one strict string ID. It returns a structured `found` result with the excerpt and source label, or a `not_found` result with the requested ID. The application binds the fixture path at creation, opens it read-only and uses a fixed query. Missing and invalid fixtures have distinct error codes.

## Run locally

Use Python 3.10 or later in an environment provisioned from `requirements.lock`. Run the checks from the repository root.

```sh
python -B offline_checks.py
```

The checks generate and remove temporary synthetic fixtures. On Windows the runner checks the fixture and lookup directly. On Linux it also checks the in-memory client, including discovery, structured results and teardown. Windows skips those client checks because its asyncio runtime creates an internal TCP listener.

On Linux the following example uses the in-memory client and looks up `demo-001`.

```sh
python -B offline_checks.py example
```

```json
{"result":{"status":"found","record_id":"demo-001","excerpt":"Synthetic trial recorded twelve blue widgets.","source":"synthetic:widgets"}}
```

## Provenance and notices

Originally created for Roy Harden’s Open Source Impact study 01 in October 2026. The integration uses FastMCP 3.0.2 from PyPI. The study reviewed a separate FastMCP source snapshot as a reference. [Reference commit](https://github.com/PrefectHQ/fastmcp/commit/189ed54a2dff3084baef683608edb4ca004786bd)

FastMCP is Apache-2.0. Other dependencies retain the notices and licenses in their own distributions, including MPL-2.0 for certifi. The project contains original study files and does not bundle third-party source or distributions. Publication grants no additional reuse license for the original study files.
