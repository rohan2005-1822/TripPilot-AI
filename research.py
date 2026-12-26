import asyncio
import sys
from pathlib import Path

from agent_framework import Agent, MCPStdioTool
from agent_framework.gemini import GeminiChatClient
from pydantic import BaseModel

from agent import TripRequest, planner  # reuses day 1; also loads .env

SERVER = str(Path(__file__).parent / "server.py")


class Activity(BaseModel):
    name: str
    cost_per_person: int


class Research(BaseModel):
    transport_mode: str
    one_way_per_person: int
    stay_name: str
    price_per_room_night: int
    activities: list[Activity]
    weather_summary: str


INSTRUCTIONS = """You research trips using the tools.
Call the tools for places, stays, transport and weather.
For weather, use a town from the places results (the area field), not a state name.
Choose one transport option, one stay and activities that match the interests and budget.
Pick ONE base area. The stay and every activity must be in that same area.
Use only names and prices returned by the tools. Never invent them.
If weather is unavailable, say so in weather_summary."""


async def research(trip: TripRequest, feedback: str = "", log=print) -> Research:
    async with MCPStdioTool(name="trippilot", command=sys.executable, args=[SERVER]) as tools:
        researcher = Agent(
            client=GeminiChatClient(),
            name="Researcher",
            instructions=INSTRUCTIONS,
            tools=tools,
        )
        response = await researcher.run(
            f"Research this trip: {trip.model_dump_json(exclude={'budget_inr'})}\n{feedback}",
            options={"response_format": Research},
        )

    for message in response.messages:
        for content in message.contents:
            if content.type == "function_call":
                log(f"  tool call: {content.name}({content.arguments})")
    return response.value


async def main() -> None:
    text = " ".join(sys.argv[1:]) or (
        "Plan a five-day trip from Chennai to Kerala for two people. "
        "My maximum budget is 25000 rupees. I like beaches, nature and adventure."
    )
    print("Planner is reading the request...")
    trip = (await planner.run(text, options={"response_format": TripRequest})).value
    print(trip.model_dump_json(indent=2))

    if not (trip.origin and trip.destination):
        print("Please give both a starting city and a destination.")
        return

    print("\nResearcher is working...")
    result = await research(trip)
    print(result.model_dump_json(indent=2))


if __name__ == "__main__":
    asyncio.run(main())
