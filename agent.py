import asyncio
import sys

from agent_framework import Agent
from agent_framework.gemini import GeminiChatClient
from dotenv import load_dotenv
from pydantic import BaseModel

load_dotenv()  # reads GOOGLE_API_KEY and GOOGLE_MODEL from .env


class TripRequest(BaseModel):
    origin: str | None = None
    destination: str | None = None
    days: int | None = None
    travellers: int | None = None
    budget_inr: int | None = None
    interests: list[str] = []


planner = Agent(
    client=GeminiChatClient(),
    name="Planner",
    instructions=(
        "Extract the trip details from the user's message. "
        "If a detail is not given, leave it empty. Never guess."
    ),
)


async def main() -> None:
    text = " ".join(sys.argv[1:]) or (
        "Plan a three-day trip from Chennai to Kerala for two people. "
        "My maximum budget is 25000 rupees. I like beaches, nature and adventure."
    )
    response = await planner.run(text, options={"response_format": TripRequest})
    print(response.value.model_dump_json(indent=2))


if __name__ == "__main__":
    asyncio.run(main())
