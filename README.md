# Waypoint — Multi-Agent Travel Planner

Waypoint is a travel-planning application built with LangGraph. A user describes
their trip in natural language, then a sequence of agents gathers flight and
hotel research, drafts an itinerary, and produces a consolidated travel plan.
The project includes both a command-line runner and a Streamlit web interface.

## What it does

- Accepts a free-form travel request, such as a destination, trip length, budget,
  interests, and traveler count.
- Searches flight listings through Aviationstack.
- Searches for hotel and destination information through Tavily.
- Uses a Groq-hosted language model to draft a day-by-day itinerary and final
  response.
- Saves LangGraph checkpoints to PostgreSQL by thread ID.
- Shows agent progress and separates the result into plan, flights, hotels,
  and itinerary tabs in the Streamlit interface.
- Lets the user download the complete result as a Markdown file.

The Streamlit page also provides sample prompts and travel-inspiration photos.
The sample prompts only fill the prompt box; the agents run after the user
submits a prompt.

## How the agents work

The graph in `main.py` runs these nodes sequentially:

```text
START
  -> flight_agent
  -> hotel_agent
  -> itinerary_agent
  -> final_agent
  -> END
```

1. **`flight_agent`** calls `tools/flight_tool.py` and adds the results to the
   shared graph state.
2. **`hotel_agent`** searches Tavily for hotels and other information related to
   the request using `tools/tavily_tool.py`.
3. **`itinerary_agent`** asks the configured Groq model to draft an itinerary
   using the request and the flight and hotel results.
4. **`final_agent`** creates a consolidated response from the gathered data and
   itinerary.

The graph state contains the original user request, message history, flight
results, hotel results, itinerary, and LLM call count. `PostgresSaver` persists
graph checkpoints in PostgreSQL so each run can be associated with a thread ID.
The command-line runner currently uses a fixed thread ID; the Streamlit app
creates one for the browser session.

## Project layout

```text
.
├── main.py                 # LangGraph state, agents, graph, and CLI runner
├── frontend.py             # Streamlit trip-planning interface
└── tools/
    ├── flight_tool.py      # Aviationstack flight lookup
    └── tavily_tool.py      # Tavily web search for hotels and travel details
```

## Requirements

- Python 3.10 or newer
- PostgreSQL server
- API keys for Groq, Aviationstack, and Tavily
- Internet access for the APIs, Google Fonts, and Unsplash images

The API providers may apply rate limits or charge for usage according to your
account and plan.

## Installation

Open PowerShell in the project directory and create a virtual environment:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### Install Python dependencies

Upgrade `pip`, then install the application dependencies. This installs
Streamlit, LangGraph and its PostgreSQL checkpointer, Psycopg, LangChain/Groq,
Tavily, Requests, and `python-dotenv`:

```powershell
python -m pip install --upgrade pip
python -m pip install streamlit langgraph langgraph-checkpoint-postgres "psycopg[binary]" langchain-core langchain-groq tavily-python requests python-dotenv
```

Create a PostgreSQL database for the checkpointer. For example, from `psql`:

```sql
CREATE DATABASE langgraph_memory;
```

`PostgresSaver.setup()` creates and updates the checkpointer tables in that
database when the application starts. The PostgreSQL server must be running and
the configured database must already exist.

## Configuration

Create a `.env` file in the project root. Add your own provider keys and
PostgreSQL connection string; do not commit this file or share its contents.

```dotenv
GROQ_API_KEY=your_groq_api_key
AVIATIONSTACK_API_KEY=your_aviationstack_api_key
TAVILY_API_KEY=your_tavily_api_key
DATABASE_URL=postgresql://postgres:your_url_encoded_password@localhost:5432/langgraph_memory
```

The application loads these values with `python-dotenv`. The PostgreSQL URI
must use URL-encoded credentials if they contain reserved characters. For
example, encode `@` in a password as `%40`. Keep a single literal `@` as the
separator between credentials and the database host.

The Groq model ID is configured in `main.py`. It must be available to the
Groq account associated with `GROQ_API_KEY`; change it there if the model
becomes unavailable.

## Run the application

### Streamlit interface

With the virtual environment active, run:

```powershell
streamlit run frontend.py
```

Enter a prompt in the main page or select a sample prompt, edit it if needed,
and click **Create my trip plan**. The agents do not run automatically. When
planning completes, review the result tabs and use **Download complete plan**
to save a Markdown copy.

### Command-line interface

Run:

```powershell
python main.py
```

Enter a travel request when prompted. The command-line runner invokes the same
LangGraph workflow as the Streamlit interface.

## Data sources and limitations

- **Flights:** `flight_tool.py` currently requests up to five flight listings
  from Aviationstack. It does not apply the user's route, travel date, or budget
  as API filters, so these results may not match the requested trip. Verify
  flight routes, schedules, fares, and availability with the airline or booking
  provider.
- **Hotels and sightseeing:** Tavily returns web search results. They are
  research leads, not confirmed reservations, endorsements, or guaranteed
  current prices.
- **Budget and itinerary:** The budget and trip details are sent to the language
  model as prompt instructions. The application does not calculate or enforce
  a live booking budget.
- **Images:** The Streamlit page uses remote Unsplash images as travel
  inspiration; they are illustrative and are not recommendations for the
  generated itinerary.

Always confirm prices, schedules, operating hours, accommodation availability,
and booking terms with the relevant providers before making travel decisions.

## Credential safety

Keep `.env` and all API keys private. Do not upload `.env`, virtual environment
folders, or Python cache files to a public repository. If a key or database
password has been exposed, rotate it with its provider.
