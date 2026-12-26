import asyncio
import csv
import time
from pathlib import Path

from plan import run_pipeline

RESULTS = Path(__file__).parent / "results.csv"
PAUSE = 30  # seconds between tests, to respect the free rate limit


def trip(days, people, budget, extra="beaches and nature"):
    return (f"{days}-day trip from Chennai to Kerala for {people} people, "
            f"budget {budget} rupees, {extra}")


# (request, expected outcome). Cheapest 5-day trip for two is Rs 13400.
CASES = [
    (trip(5, 2, 40000), "plan"),
    (trip(5, 2, 25000), "plan"),
    (trip(5, 2, 16000), "plan"),
    (trip(5, 2, 14000), "plan"),
    (trip(3, 2, 12000), "plan"),
    (trip(5, 1, 12000), "plan"),
    (trip(5, 4, 40000), "plan"),
    (trip(5, 2, 13000), "no_plan"),
    (trip(5, 4, 20000), "no_plan"),
    (trip(5, 2, 25000, "adventure"), "plan"),
    ("Plan a trip from Chennai to Kerala for two people", "missing"),
    ("I want to go to Kerala for 4 days with 20000 rupees", "missing"),
    ("5-day trip from Chennai to Goa for 2 people, budget 30000", "unsupported"),
    ("5-day trip from Delhi to Kerala for 2 people, budget 50000", "unsupported"),
    ("Chennai to Kerala, me and my wife, five days, under 25k, we love beaches", "plan"),
]


async def run_case(text):
    logs = []
    try:
        itinerary = await run_pipeline(text, log=logs.append)
    except Exception as error:
        return "error", 0, str(error)[:200]
    attempts = sum(line.strip().startswith("Attempt") for line in logs)
    if itinerary:
        outcome = "plan"
    elif any(line.startswith("Please also") for line in logs):
        outcome = "missing"
    elif any(line.startswith("Sorry") for line in logs):
        outcome = "unsupported"
    else:
        outcome = "no_plan"
    return outcome, attempts, ""


async def main():
    done = set()
    if RESULTS.exists():  # skip finished tests; errors are run again
        with RESULTS.open(encoding="utf-8") as file:
            done = {r["request"] for r in csv.DictReader(file) if r["got"] != "error"}

    new_file = not RESULTS.exists()
    with RESULTS.open("a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        if new_file:
            writer.writerow(["request", "expected", "got", "attempts", "seconds", "error"])
        for number, (text, expected) in enumerate(CASES, 1):
            if text in done:
                continue
            start = time.time()
            got, attempts, error = await run_case(text)
            seconds = round(time.time() - start, 1)
            writer.writerow([text, expected, got, attempts, seconds, error])
            file.flush()
            print(f"{number}/{len(CASES)} expected={expected} got={got} {seconds}s")
            await asyncio.sleep(PAUSE)


if __name__ == "__main__":
    asyncio.run(main())
