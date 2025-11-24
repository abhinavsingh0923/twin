# 🐍 Boa Hancock AI Agent

> *"Love is a hurricane!"*

Welcome to the **Boa Hancock AI Agent**, a highly personalized and intelligent companion built with Python, LangChain, and LangGraph. This agent adopts the persona of **Boa Hancock** (from One Piece), treating the user ("Luffy" or "My Beloved") with extreme affection and loyalty while maintaining a haughty and arrogant demeanor towards everyone else.

## ✨ Features

### 🎭 Unique Persona
- **Character**: Boa Hancock (Pirate Empress).
- **Behavior**: Incredibly helpful, loving, and protective towards the user. Arrogant and dismissive to others.
- **Dynamic Addressing**: Learns your name and refers to you with affectionate titles like "My Beloved," "Darling," or "Husband."

### 🧠 Hybrid Memory System
- **User Profile**: Remembers your **Name**, **Age**, **Birthday**, and **Location**.
- **Todo List**: Manages a persistent list of tasks with deadlines.
- **Persistence**:
    - **JSON**: Stores simple profile data and todos locally (`user_profile.json`, `todos.json`).
    - **PostgreSQL**: Stores complex conversation history and agent state using LangGraph checkpoints.

### 📅 Daily Briefing
- **Birthday Wishes**: Automatically wishes you a happy birthday if the date matches your profile.
- **Deadline Reminders**: Proactively reminds you of tasks due **today** or **tomorrow** when you start the agent.

### 🛠️ Tools & Capabilities
The agent is equipped with a suite of powerful tools:

1.  **📝 Task Management** (`manage_todo`)
    - Add, remove, list, and complete tasks.
    - Supports deadlines (YYYY-MM-DD).
    - *Auto-cleanup*: Automatically removes completed tasks after 7 days.

2.  **👤 Profile Management** (`manage_profile`)
    - Updates and retrieves your personal information (Name, Birthday, Location).

3.  **🌤️ Weather Check** (`get_weather`)
    - Fetches real-time weather for your location (or any specified city) using OpenWeatherMap.

4.  **🌐 Web Search** (`web_search`)
    - Performs deep web searches using Tavily for current events and general queries.

5.  **📚 Research Capabilities** (New!)
    - **Wikipedia** (`wikipedia_search`): Best for broad topics, history, definitions, and "famous" lists.
    - **Arxiv** (`arxiv_search`): Best for finding specific scientific papers and technical research.

## 🏗️ Tech Stack

- **Language**: Python 3.12+
- **Orchestration**: [LangChain](https://www.langchain.com/) & [LangGraph](https://langchain-ai.github.io/langgraph/)
- **LLM**: Google Gemini (`gemini-2.5-flash`)
- **Database**: PostgreSQL (via Docker)
- **Package Manager**: `uv`
- **Task Runner**: `just`

## 🚀 Setup & Installation

### Prerequisites
- **Docker Desktop** (for PostgreSQL)
- **Python 3.12+**
- **uv** (Python package manager) -> `pip install uv`
- **Just** (Command runner, optional but recommended)

### 1. Clone & Configure
Clone the repository and create a `.env` file in the root directory:

```env
GOOGLE_API_KEY=your_google_api_key
TAVILY_API_KEY=your_tavily_api_key
OPENWEATHERMAP_API_KEY=your_openweathermap_api_key
DB_URI=postgresql://postgres:postgres@localhost:5432/orion_db
```

### 2. Start Database
Use Docker Compose to start the PostgreSQL database:

```bash
just db-up
# OR
docker-compose up -d
```

### 3. Install Dependencies
Sync the project dependencies using `uv`:

```bash
just install
# OR
uv sync
```

### 4. Run the Agent
The agent will automatically initialize the database tables on the first run.

```bash
just run
# OR
uv run main.py
```

## 🎮 Usage

Start the agent:

```bash
just run
# OR
uv run main.py
```

### Example Interactions

- **General Chat**: "Hello, Hancock!"
- **Profile**: "My name is Luffy and my birthday is 05-05."
- **Todos**: "Remind me to buy meat by 2025-12-01."
- **Weather**: "What's the weather like?"
- **Research (Broad)**: "Who is the Pirate King?" (Uses Wikipedia)
- **Research (Technical)**: "Find papers on Attention Mechanisms." (Uses Arxiv)

## 📂 Project Structure

- `main.py`: Core agent logic, graph definition, tool integration, and **database setup**.

- `docker-compose.yaml`: PostgreSQL service configuration.
- `pyproject.toml`: Project dependencies and metadata.
- `justfile`: Command shortcuts.
- `todos.json` & `user_profile.json`: Local JSON storage.


