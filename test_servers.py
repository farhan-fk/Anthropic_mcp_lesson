"""Test script to verify individual MCP server connections"""
import asyncio
import json
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def test_server(server_name: str, server_config: dict):
    """Test connection to a single MCP server"""
    print(f"\n{'='*60}")
    print(f"Testing: {server_name}")
    print(f"{'='*60}")

    try:
        server_params = StdioServerParameters(**server_config)
        print(f"Command: {server_params.command}")
        print(f"Args: {server_params.args}")

        async with stdio_client(server_params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()

                # List available tools
                response = await session.list_tools()
                tools = response.tools

                print(f"[SUCCESS] Connected to {server_name}")
                print(f"Available tools ({len(tools)}):")
                for tool in tools:
                    print(f"  - {tool.name}: {tool.description}")

    except Exception as e:
        print(f"[FAILED] Error connecting to {server_name}")
        print(f"Error: {str(e)}")
        import traceback
        traceback.print_exc()

async def main():
    """Test all servers from config"""
    try:
        with open("server_config.json", "r") as file:
            data = json.load(file)

        servers = data.get("mcpServers", {})

        print(f"\nTesting {len(servers)} MCP servers...")

        for server_name, server_config in servers.items():
            await test_server(server_name, server_config)

        print(f"\n{'='*60}")
        print("Testing complete!")
        print(f"{'='*60}\n")

    except Exception as e:
        print(f"Error loading server configuration: {e}")
        raise

if __name__ == "__main__":
    asyncio.run(main())
