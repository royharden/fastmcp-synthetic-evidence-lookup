"""Call the synthetic evidence tool in memory, without an LLM."""

import asyncio
from pathlib import Path
from tempfile import TemporaryDirectory

from fastmcp import Client

from seed import seed
from server import create_server


async def main() -> None:
    with TemporaryDirectory() as directory:
        database = Path(directory) / "synthetic.sqlite"
        seed(database)
        async with Client(create_server(database)) as client:
            result = await client.call_tool("get_evidence", {"record_id": "demo-001"})
            print(result.structured_content)
        assert not client.is_connected()


if __name__ == "__main__":
    asyncio.run(main())
