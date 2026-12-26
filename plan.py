import asyncio
import sys

from agent import TripRequest, planner
from budget import estimate
from itinerary import write_itinerary
from research import research
from retry import with_retry
from verify import verify

MAX_REPLANS = 2


async def run_pipeline(text: str, log=print) -> str | None:
    """Plan a trip. Returns the itinerary, or None if no valid plan was made."""
    response = await with_retry(
        lambda: planner.run(text, options={"response_format": TripRequest}), log
    )
    trip = response.value

    required = ["origin", "destination", "days", "travellers", "budget_inr"]
    missing = [field for field in required if not getattr(trip, field)]
    if missing:
        log("Please also tell me: " + ", ".join(missing))
        return None

    if (
        trip.destination.strip().lower() != "kerala"
        or trip.origin.strip().lower() != "chennai"
    ):
        log("Sorry, only Chennai to Kerala is covered so far.")
        return None

    feedback = ""
    for attempt in range(MAX_REPLANS + 1):
        log(f"\nAttempt {attempt + 1}: researching...")
        plan = await with_retry(lambda: research(trip, feedback, log), log)
        costs = estimate(trip.days, trip.travellers, plan)

        log(plan.model_dump_json(indent=2))
        for item, amount in costs.items():
            log(f"  {item}: Rs {amount}")

        problems, warnings = verify(trip, plan)
        over = costs["total"] - trip.budget_inr
        if over > 0:
            problems.append(f"Over budget by Rs {over}. Choose cheaper options.")

        if not problems:
            log(f"\nPlan approved. Rs {-over} left.")
            for warning in warnings:
                log(f"Warning: {warning}")
            log("\nWriting itinerary...\n")
            return await with_retry(lambda: write_itinerary(trip, plan, warnings), log)

        log("\nRejected: " + " ".join(problems))
        feedback = (
            f"Your previous plan was {plan.model_dump_json()}. "
            f"Fix these problems: {' '.join(problems)}"
        )

    log("Could not make a valid plan. Try a higher budget or fewer days.")
    return None


async def main() -> None:
    text = " ".join(sys.argv[1:]) or (
        "Plan a five-day trip from Chennai to Kerala for two people. "
        "My maximum budget is 25000 rupees. I like beaches, nature and adventure."
    )
    itinerary = await run_pipeline(text)
    if itinerary:
        print(itinerary)


if __name__ == "__main__":
    asyncio.run(main())
