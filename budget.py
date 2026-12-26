import math

# Assumed daily costs per person. These are estimates, not looked-up prices.
FOOD_PER_DAY = 500
LOCAL_TRAVEL_PER_DAY = 300


def estimate(days: int, travellers: int, plan) -> dict[str, int]:
    rooms = math.ceil(travellers / 2)  # two people share a room
    nights = max(days - 1, 0)
    costs = {
        "transport (return)": plan.one_way_per_person * 2 * travellers,
        "stay": plan.price_per_room_night * rooms * nights,
        "activities": sum(a.cost_per_person for a in plan.activities) * travellers,
        "food": FOOD_PER_DAY * days * travellers,
        "local travel": LOCAL_TRAVEL_PER_DAY * days * travellers,
    }
    costs["total"] = sum(costs.values())
    return costs
