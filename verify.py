import json
from pathlib import Path

DATA = json.loads((Path(__file__).parent / "data.json").read_text(encoding="utf-8"))


def verify(trip, plan) -> tuple[list[str], list[str]]:
    """Check the plan against the data. Returns (problems, warnings)."""
    region = DATA.get(trip.destination.strip().lower())
    if not region:
        return [f"No data for {trip.destination}."], []

    problems, warnings = [], []

    transport = region.get(f"transport_from_{trip.origin.strip().lower()}", [])
    if not any(
        t["mode"] == plan.transport_mode
        and t["one_way_per_person"] == plan.one_way_per_person
        for t in transport
    ):
        problems.append("Transport or its price does not match the data.")

    stay = next((s for s in region["stays"] if s["name"] == plan.stay_name), None)
    if not stay or stay["price_per_room_night"] != plan.price_per_room_night:
        problems.append("Stay or its price does not match the data.")

    places = {p["name"]: p for p in region["places"]}
    covered = set()
    for activity in plan.activities:
        place = places.get(activity.name)
        if not place or place["cost_per_person"] != activity.cost_per_person:
            problems.append(f"'{activity.name}' or its price does not match the data.")
            continue
        covered.add(place["type"])
        if stay and place["area"] != stay["area"]:
            problems.append(f"'{activity.name}' is not in {stay['area']}, where you stay.")

    for interest in trip.interests:
        if interest.lower() not in covered:
            warnings.append(f"No activity covers your interest in {interest}.")

    return problems, warnings
