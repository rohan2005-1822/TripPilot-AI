import asyncio
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main() -> None:
    server = StdioServerParameters(command=sys.executable, args=["server.py"])
    async with stdio_client(server) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await session.list_tools()
            print("Tools:", [tool.name for tool in tools.tools])

            for name, args in [
                ("get_places", {"destination": "Kerala"}),
                ("get_transport", {"origin": "Chennai", "destination": "Kerala"}),
                ("get_weather", {"city": "Munnar"}),
            ]:
                result = await session.call_tool(name, args)
                print(f"\n{name}:\n{result.content[0].text}")


if __name__ == "__main__":
    asyncio.run(main())
