# TripPilot AI (MVP)

A multi-agent travel planner that turns a plain-English request into a budget-checked itinerary.

Built with Microsoft Agent Framework, the Model Context Protocol (MCP), Gemini and Streamlit.

> Prices are made-up sample data. Only Chennai to Kerala is covered.

## How it works

```mermaid
flowchart LR
    U[User request] --> P[Planner agent]
    P --> R[Research agent]
    R <--> M[MCP server: places, stays, transport, weather]
    R --> V{Verify data and budget}
    V -- rejected, max 2 replans --> R
    V -- approved --> W[Itinerary agent]
    W --> O[Day-wise plan]
```

- **Agents:** Planner extracts trip details, Researcher chooses options using tools, Writer creates the itinerary.
- **Plain Python:** budget totals, price and location checks, and the replan limit.
- **Retries:** busy (503) and rate-limit (429) errors are retried with increasing delays.

## Run it

Requires Python 3.11+ and a Gemini API key.

```
python -m venv .venv
.venv\Scripts\activate          # Mac/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

Create a `.env` file:

```
GOOGLE_API_KEY=your_key
GOOGLE_MODEL=gemini-3.5-flash-lite
```

Then run `streamlit run app.py`.

## Test results

One run of 15 requests (`python evaluate.py`): **15/15 produced the expected outcome.**

| Expected outcome | Cases | Matched |
|---|---|---|
| Plan produced | 9 | 9 |
| No valid plan within budget | 2 | 2 |
| Missing details | 2 | 2 |
| Unsupported route | 2 | 2 |

For the 11 requests that reached research, the median time was about 60 seconds (range 15 to 345).

This checks the type of outcome, not the quality of the itinerary text.

## Known limitations

- Sample prices and a single route; food and local travel costs are fixed assumptions.
- Two travellers share a room, and the whole trip uses one base area.
- The final itinerary text is not checked by code.
- Weather covers the next 7 days, not chosen travel dates.
- Response time varies widely.

## Possible next steps

Real price APIs, travel dates, more routes, saved preferences and a local model option.
