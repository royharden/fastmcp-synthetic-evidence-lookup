"""Run the synthetic lookup checks with external socket operations denied."""

import asyncio
import os
import sys
from pathlib import Path


def deny_network(event: str, args: tuple) -> None:
    if event in {"socket.connect", "socket.bind", "socket.getaddrinfo", "socket.sendto"}:
        raise RuntimeError(f"Offline check forbids {event}")


def main() -> None:
    allowed = ("SYSTEMROOT", "WINDIR", "PATH", "TEMP", "TMP", "TMPDIR", "COMSPEC")
    clean = {key: os.environ[key] for key in allowed if key in os.environ}
    os.environ.clear()
    os.environ.update(clean)
    os.environ.update(
        FASTMCP_ENABLE_RICH_TRACEBACKS="false",
        FASTMCP_CHECK_FOR_UPDATES="off",
        FASTMCP_TELEMETRY_MODE="off",
        OTEL_SDK_DISABLED="true",
        DO_NOT_TRACK="1",
        FASTMCP_ENV_FILE=str(Path(__file__).with_name(".no-dotenv")),
        PYTEST_DISABLE_PLUGIN_AUTOLOAD="1",
    )
    sys.dont_write_bytecode = True
    sys.addaudithook(deny_network)

    if sys.argv[1:] == ["example"]:
        if sys.platform == "win32":
            raise SystemExit("The guarded in-memory example needs a Linux runtime.")
        from example import main as example

        asyncio.run(example())
    elif not sys.argv[1:]:
        import pytest

        raise SystemExit(
            pytest.main(["-q", "-rs", "-p", "no:cacheprovider", "-p", "pytest_asyncio.plugin", "tests"])
        )
    else:
        raise SystemExit("Usage: python -B offline_checks.py [example]")


if __name__ == "__main__":
    main()
