import pytest
from mcp import Client

from mcp_server.server import mcp


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.mark.anyio
async def test_check_plan_tool_returns_missing_resource_addresses():
    async with Client(mcp, raise_exceptions=True) as client:
        tools = await client.list_tools()
        assert [tool.name for tool in tools.tools] == ["check_plan"]

        result = await client.call_tool(
            "check_plan",
            {"plan_path": "fixtures/plan.json"},
        )

    assert result.is_error is False
    assert [content.text for content in result.content] == [
        "aws_s3_bucket.listing_media",
        "aws_lambda_function.mls_feed_sync",
        "aws_s3_bucket.scratch",
    ]


@pytest.mark.anyio
async def test_check_plan_tool_cannot_read_outside_plan_root():
    async with Client(mcp, raise_exceptions=True) as client:
        result = await client.call_tool(
            "check_plan",
            {"plan_path": "/etc/hosts"},
        )

    assert result.is_error is True
