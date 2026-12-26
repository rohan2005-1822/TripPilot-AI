import json
from pathlib import Path

import httpx
from mcp.server import MCPServer

mcp = MCPServer("trippilot")
DATA = json.loads((Path(__file__).parent / "data.json").read_text(encoding="utf-8"))


def lookup(destination: str, key: str) -> dict:
    region = DATA.get(destination.strip().lower())
    if not isinstance(region, dict) or key not in region:
        return {"error": f"No sample data for '{destination}'. Only Kerala is covered."}
    return {"note": DATA["note"], "results": region[key]}


@mcp.tool()
def get_places(destination: str) -> dict:
    """List attractions in a destination, with cost per person in rupees."""
    return lookup(destination, "places")


@mcp.tool()
def get_stays(destination: str) -> dict:
    """List places to stay, with price per room per night in rupees."""
    return lookup(destination, "stays")


@mcp.tool()
def get_transport(origin: str, destination: str) -> dict:
    """List transport options, with one-way price per person in rupees."""
    return lookup(destination, f"transport_from_{origin.strip().lower()}")


@mcp.tool()
async def get_weather(city: str) -> dict:
    """Get the daily weather forecast for the next 7 days in a city."""
    try:
        async with httpx.AsyncClient(timeout=15) as client:
            geo = await client.get(
                "https://geocoding-api.open-meteo.com/v1/search",
                params={"name": city, "count": 1, "countryCode": "IN"},
            )
            geo.raise_for_status()
            found = geo.json().get("results")
            if not found:
                return {"error": f"City '{city}' not found."}
            forecast = await client.get(
                "https://api.open-meteo.com/v1/forecast",
                params={
                    "latitude": found[0]["latitude"],
                    "longitude": found[0]["longitude"],
                    "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max",
                    "timezone": "Asia/Kolkata",
                    "forecast_days": 7,
                },
            )
            forecast.raise_for_status()
            return {"city": found[0]["name"], "daily": forecast.json()["daily"]}
    except httpx.HTTPError as error:
        return {"error": f"Weather service failed: {error}"}


if __name__ == "__main__":
    mcp.run()  # talks over stdio, so never print() in this file
