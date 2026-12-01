import sys

import pytest
from fastmcp import Client
from fastmcp.exceptions import ToolError

from seed import RECORDS, seed
from server import FixtureError, _lookup, create_server


client_check = pytest.mark.skipif(
    sys.platform == "win32", reason="Windows asyncio creates an internal TCP listener"
)


@pytest.fixture
def database(tmp_path):
    path = tmp_path / "synthetic # fixture.sqlite"
    seed(path)
    return path


def test_lookup_preserves_fixture(database):
    before = database.read_bytes()
    assert create_server(database).name == "Synthetic evidence"
    for record_id, excerpt, source in RECORDS:
        assert _lookup(database, record_id).model_dump() == {
            "status": "found", "record_id": record_id, "excerpt": excerpt, "source": source
        }
    assert _lookup(database, "absent").model_dump() == {
        "status": "not_found", "record_id": "absent"
    }
    assert database.read_bytes() == before


def test_missing_fixture_stays_absent(tmp_path):
    path = tmp_path / "missing.sqlite"
    with pytest.raises(FixtureError, match="^fixture_missing$"):
        create_server(path)
    assert not path.exists()


def test_invalid_fixture_stays_unchanged(tmp_path):
    path = tmp_path / "invalid.sqlite"
    original = b"This is synthetic data, not SQLite."
    path.write_bytes(original)
    with pytest.raises(FixtureError, match="^fixture_invalid$"):
        create_server(path)
    assert path.read_bytes() == original


def test_seed_refuses_overwrite(database):
    before = database.read_bytes()
    with pytest.raises(FileExistsError):
        seed(database)
    assert database.read_bytes() == before


@client_check
async def test_discovery_and_teardown(database):
    client = Client(create_server(database))
    async with client:
        tools = await client.list_tools()
        assert [tool.name for tool in tools] == ["get_evidence"]
        schema = tools[0].inputSchema
        assert schema["required"] == ["record_id"]
        assert set(schema["properties"]) == {"record_id"}
        assert schema["properties"]["record_id"]["type"] == "string"
        assert tools[0].outputSchema is not None
    assert not client.is_connected()


@client_check
async def test_client_found_and_not_found(database):
    before = database.read_bytes()
    async with Client(create_server(database)) as client:
        for record_id, excerpt, source in RECORDS:
            found = await client.call_tool("get_evidence", {"record_id": record_id})
            assert found.structured_content == {
                "result": {"status": "found", "record_id": record_id, "excerpt": excerpt, "source": source}
            }
        missing = await client.call_tool("get_evidence", {"record_id": "absent"})
        assert missing.structured_content == {"result": {"status": "not_found", "record_id": "absent"}}
    assert database.read_bytes() == before


@client_check
async def test_client_rejects_non_string_id(database):
    async with Client(create_server(database)) as client:
        with pytest.raises(ToolError):
            await client.call_tool("get_evidence", {"record_id": 1})
