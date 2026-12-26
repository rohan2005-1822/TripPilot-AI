# TripPilot AI (MVP)

A multi-agent travel planner that turns a plain-English request into a day-wise itinerary that fits a budget.

Built with Microsoft Agent Framework, the Model Context Protocol (MCP), Gemini and Streamlit.

> **Note:** transport, stay and activity prices are made-up sample data. Only Chennai to Kerala is covered. Nothing is booked.

## Screenshots

![TripPilot AI screen](Screenshot1.png)
![TripPilot AI screen](Screenshot2.png)

## The problem

Planning a trip means comparing transport, stays, attractions and weather separately, then checking that the total fits the budget. TripPilot does these steps from one request and replans when the first choice is too expensive.

## Features

- Understands requests written in everyday language
- Asks for missing details instead of guessing them
- Calls tools through an MCP server to get places, stays, transport and weather
- Calculates the budget in code, with a cost breakdown
- Replans up to 2 times when a plan fails the checks
- Checks names, prices and locations against the source data
- Warns when an interest could not be covered
- Retries when the model service is busy or rate limited

## Architecture

```mermaid
flowchart TD
    U[User request] --> P[Planner agent]
    P --> C{Details complete and route supported?}
    C -- no --> X[Tell the user what is wrong]
    C -- yes --> R[Research agent]
    R <--> M[MCP server]
    M <--> D[(Sample data)]
    M <--> W[Open-Meteo weather]
    R --> V{Verify data and budget}
    V -- rejected, max 2 replans --> R
    V -- approved --> I[Itinerary agent]
    I --> O[Day-wise plan]
```

### Agents

| Agent | Input | Output |
|---|---|---|
| Planner | User's text | Origin, destination, days, travellers, budget, interests |
| Researcher | Trip details and any rejection reason | Transport, stay, activities, weather summary |
| Itinerary writer | Approved plan and warnings | Day-wise itinerary |

### MCP tools

| Tool | Returns |
|---|---|
| `get_places` | Attractions with area, type and cost |
| `get_stays` | Stays with price per room per night |
| `get_transport` | One-way fare per person |
| `get_weather` | 7-day forecast from Open-Meteo |

## Budget calculation

| Item | Formula |
|---|---|
| Transport | fare x 2 x travellers |
| Stay | room price x rooms x (days - 1), two people per room |
| Activities | total activity cost x travellers |
| Food (assumed) | Rs 500 x days x travellers |
| Local travel (assumed) | Rs 300 x days x travellers |

## Example

Request:

> Five-day trip from Chennai to Kerala for two people, budget 16000 rupees, beaches, nature and adventure

| Attempt | Choice | Total | Result |
|---|---|---|---|
| 1 | Beach hotel, 3 activities | Rs 23,400 | Rejected: Rs 7,400 over |
| 2 | Hostel, 2 activities | Rs 14,000 | Approved |

The app also warned that adventure was not covered, because the surfing lesson did not fit the budget.

## Design decisions

- **Code does the arithmetic and checks.** The model makes choices; Python verifies them.
- **First plan ignores the budget.** It is chosen on interests, then made cheaper if needed.
- **One base area per trip.** This avoids staying in one town with activities far away.
- **Plain Python orchestration.** The flow is small and fixed, so Agent Framework workflows are not used.
- **Limited replanning.** The system stops after three attempts, so it cannot loop forever.

## Challenges and fixes

| Problem found | Fix |
|---|---|
| Stay and activities were in distant towns | Single base area, checked in code |
| Weather was requested for a whole state | Researcher is told to use a town |
| Replanning did not trigger | Budget is withheld from the first research request |
| Itinerary titles mentioned uncovered interests | Warnings are passed to the writer |
| Gemini returned 503 errors | Retries after 5, 15 and 30 seconds |

## Setup

Requires Python 3.11+ and a Gemini API key from Google AI Studio.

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

## Usage

```
streamlit run app.py                 # web app
python plan.py "your trip request"   # terminal
python test_tools.py                 # test the MCP tools
python evaluate.py                   # run the 15 test requests
```

`evaluate.py` skips tests already recorded in `results.csv`. Delete that file for a fresh run.

## Project structure

| File | Purpose |
|---|---|
| `app.py` | Streamlit screen |
| `plan.py` | Pipeline and replanning loop |
| `agent.py` | Planner agent |
| `research.py` | Research agent |
| `itinerary.py` | Itinerary agent |
| `server.py` | MCP server |
| `data.json` | Sample data |
| `budget.py` | Cost calculation |
| `verify.py` | Data and location checks |
| `retry.py` | Retry logic |
| `evaluate.py` | Test runner |
| `test_tools.py` | MCP tool test |

## Test results

One run of 15 requests: **15/15 produced the expected outcome.**

| # | Scenario | Expected and got | Seconds |
|---|---|---|---|
| 1 | 5 days, 2 people, Rs 40,000 | Plan | 174.0 |
| 2 | 5 days, 2 people, Rs 25,000 | Plan | 59.7 |
| 3 | 5 days, 2 people, Rs 16,000 | Plan | 186.2 |
| 4 | 5 days, 2 people, Rs 14,000 | Plan | 151.0 |
| 5 | 3 days, 2 people, Rs 12,000 | Plan | 30.4 |
| 6 | 5 days, 1 person, Rs 12,000 | Plan | 18.6 |
| 7 | 5 days, 4 people, Rs 40,000 | Plan | 18.8 |
| 8 | 5 days, 2 people, Rs 13,000 | No valid plan | 344.6 |
| 9 | 5 days, 4 people, Rs 20,000 | No valid plan | 47.3 |
| 10 | Adventure only, Rs 25,000 | Plan | 14.8 |
| 11 | No days or budget | Missing details | 4.7 |
| 12 | No origin or travellers | Missing details | 0.9 |
| 13 | Destination Goa | Unsupported | 1.0 |
| 14 | Origin Delhi | Unsupported | 2.2 |
| 15 | Casual wording ("under 25k") | Plan | 91.9 |

The test checks the type of outcome, not the quality of the itinerary text.

## Limitations

- Sample prices and a single route
- Food and local travel costs are fixed assumptions
- The final itinerary text is not checked by code
- Weather covers the next 7 days, not chosen travel dates
- No saved preferences or trip history
- Response time varies widely

## Future work

Real price APIs, travel dates, more routes, persistent memory, a local model option, and a single-agent versus multi-agent comparison.
