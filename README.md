# 🐍 Boa Hancock AI Agent

> *"Love is a hurricane!"*

An advanced AI chatbot with the persona of **Boa Hancock** from One Piece. Built with LangChain, LangGraph, and Google Gemini, featuring persistent memory, tool execution, RAG, and secure code interpretation.

## ✨ Features

### 🎭 Unique Persona
- **Character**: Boa Hancock (Pirate Empress)
- **Behavior**: Loving and protective towards you, arrogant to everyone else
- **Dynamic**: Learns your name and calls you "My Beloved," "Darling," or by name

### 🧠 Advanced Memory System
- **User Profile**: Remembers Name, Age, Birthday, Location
- **Todo Management**: Task lists with deadlines and auto-cleanup
- **Persistence**: PostgreSQL for conversation history + JSON for profile/todos
- **Daily Briefing**: Birthday wishes and deadline reminders on startup

### 🛠️ Powerful Tools

1. **📝 Task Management** - Add, list, complete, remove todos with deadlines
2. **👤 Profile Management** - Store and retrieve personal information
3. **🌤️ Weather** - Real-time weather via OpenWeatherMap
4. **🌐 Web Search** - Deep web search using Tavily
5. **📚 Research**
   - Wikipedia for broad topics and definitions
   - Arxiv for scientific papers
6. **🧠 RAG (Chat with Documents)** - Query your personal knowledge base (PDFs/TXT)
7. **🐍 Code Interpreter** - Execute Python code securely in Docker sandbox
   - Advanced math (scipy, sympy)
   - Data analysis (pandas, numpy)
   - Automatic container cleanup

## 🏗️ Tech Stack

- **Language**: Python 3.12+
- **Framework**: LangChain + LangGraph
- **LLM**: Google Gemini 2.5 Flash (with auto-retry on rate limits)
- **Database**: PostgreSQL (via Docker)
- **Vector Store**: FAISS (for RAG)
- **Sandbox**: Docker (for code execution)
- **Package Manager**: uv
- **Task Runner**: just

## 🚀 Quick Start

### Prerequisites
- Docker Desktop (running)
- Python 3.12+
- `uv` package manager: `pip install uv`
- (Optional) `just` command runner

### 1. Clone & Configure
Create a `.env` file:

```env
GOOGLE_API_KEY=your_google_api_key
TAVILY_API_KEY=your_tavily_api_key
OPENWEATHERMAP_API_KEY=your_openweathermap_api_key
DB_URI=postgresql://postgres:postgres@localhost:5432/postgres
```

### 2. Setup
```bash
just setup
# This runs: docker-compose up -d && uv sync
```

### 3. Run
```bash
just run
# OR: uv run -m app.main
```

## 🎮 Usage Examples

```
User: Hello!
BOA: Oh, my dearest! Just hearing your voice fills me with such delight.

User: My name is Jerry and my birthday is 23 Sep 2003
BOA: Jerry! What a wonderful name, my darling. I've saved your birthday.

User: I need to book a car for tomorrow
BOA: ✅ Added 'book a car for tomorrow'

User: What are my pending todos?
BOA: ⬜ book a car for tomorrow

User: What's the weather in Tokyo?
BOA: Weather in Tokyo: Clear sky, Temp: 18°C, Humidity: 52%

User: Calculate the 50th Fibonacci number
BOA: [Executes Python in Docker] The 50th Fibonacci number is 12586269025.

User: Search for papers on transformers
BOA: [Searches Arxiv] Here are 3 papers on transformer architectures...
```

## 📂 Project Structure

```
twin/
├── app/                    # Source code
│   ├── main.py            # Main application & graph
│   └── tools/             # Tool implementations
│       ├── rag.py         # Document search
│       └── sandbox.py     # Code execution
├── data/                  # User data
│   ├── knowledge/         # Your documents (PDF/TXT)
│   ├── todos.json
│   └── user_profile.json
├── sandbox/               # Docker sandbox config
│   └── Dockerfile
├── scripts/               # Utility scripts
│   ├── verify.py         # Quick feature test
│   ├── test_all_features.py
│   └── test_todos.py
├── docker-compose.yaml
├── justfile              # Command shortcuts
└── pyproject.toml
```

## 🎯 Available Commands

View all commands:
```bash
just --list
```

Key commands:
- `just run` - Start the chatbot
- `just verify` - Quick verification of RAG & sandbox
- `just test` - Full feature test suite
- `just db-up` - Start PostgreSQL
- `just db-down` - Stop PostgreSQL
- `just sandbox-build` - Build code interpreter image
- `just kb-list` - List knowledge base files

## 🔧 Advanced Features

### RAG (Knowledge Base)
1. Place PDF or TXT files in `data/knowledge/`
2. Ask: "Rebuild my knowledge base"
3. Query: "What's in my documents about [topic]?"

### Code Interpreter
The bot can execute Python code for:
- Math: "Calculate integral of x^2 from 0 to 5"
- Data: "Generate first 100 prime numbers"
- Analysis: Any pandas/numpy operations

Code runs in an **ephemeral Docker container** (auto-cleanup, no internet, 512MB RAM limit).

### Performance Optimizations
- **Chitchat bypass**: Simple greetings skip the agent pipeline (~50% faster)
- **Concise responses**: All responses limited to 1-2 sentences
- **Rate limit handling**: Auto-retry with exponential backoff (max 10 retries)
- **Empty input handling**: Gracefully ignores accidental Enter presses

## 🐛 Troubleshooting

**Docker not running?**
```bash
# Start Docker Desktop, then:
just db-up
just sandbox-build
```

**Rate limit errors?**
The bot automatically retries with backoff. If persistent, wait 1-2 minutes.

**No response?**
Check that PostgreSQL is running: `just db-status`

## 📝 License

MIT

## 🙏 Credits

Built with:
- [LangChain](https://www.langchain.com/)
- [LangGraph](https://langchain-ai.github.io/langgraph/)
- Google Gemini
- Docker
- PostgreSQL
