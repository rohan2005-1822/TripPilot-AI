from agent_framework import Agent
from agent_framework.gemini import GeminiChatClient

INSTRUCTIONS = """You write short day-by-day itineraries.
Use only the activities, stay and transport you are given.
Do not add places, prices or timings for transport.
Day 1 includes arrival and the last day includes the return journey.
Never label a day with an interest listed as not covered.
Name a day only after what is actually planned on it.
If there is nothing planned for part of a day, call it free time."""


async def write_itinerary(trip, plan, warnings) -> str:
    writer = Agent(client=GeminiChatClient(), name="Writer", instructions=INSTRUCTIONS)
    response = await writer.run(
        f"Trip: {trip.model_dump_json()}\nApproved plan: {plan.model_dump_json()}\n"
        f"Not covered: {warnings}"
    )
    return response.text
