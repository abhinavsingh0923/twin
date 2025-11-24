import os
import operator
import requests
import json
from datetime import datetime
from typing import Annotated, List, Tuple, TypedDict, Union, Any
from decouple import config

# LangChain & LangGraph Imports
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_community.tools.tavily_search import TavilySearchResults
from langchain_community.tools import WikipediaQueryRun
from langchain_community.utilities import WikipediaAPIWrapper
from langchain_community.tools import ArxivQueryRun
from langchain_community.utilities import ArxivAPIWrapper
from pydantic import BaseModel, Field
from langchain_core.tools import tool
from langchain_core.messages import SystemMessage, HumanMessage, RemoveMessage
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.postgres import PostgresSaver
from langchain.agents import create_agent
from psycopg_pool import ConnectionPool

# New Imports
from app.tools import rag
from app.tools import sandbox

# --- CONFIGURATION ---
GOOGLE_API_KEY = config('GOOGLE_API_KEY', default='')
TAVILY_API_KEY = config('TAVILY_API_KEY', default='')
OPENWEATHERMAP_API_KEY = config('OPENWEATHERMAP_API_KEY', default='')
# GITHUB_TOKEN = config('GITHUB_TOKEN', default='')
DB_URI = config('DB_URI', default='postgresql://postgres:postgres@localhost:5432/postgres')

# Set env for LangChain components
os.environ["GOOGLE_API_KEY"] = GOOGLE_API_KEY
os.environ["TAVILY_API_KEY"] = TAVILY_API_KEY

# Global Memory for Todos
# Global Memory
DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
TODO_FILE = os.path.join(DATA_DIR, "todos.json")
PROFILE_FILE = os.path.join(DATA_DIR, "user_profile.json")

def _load_json(filepath, default_value):
    if not os.path.exists(filepath):
        return default_value
    try:
        with open(filepath, "r") as f:
            return json.load(f)
    except Exception:
        return default_value

def _save_json(filepath, data):
    with open(filepath, "w") as f:
        json.dump(data, f, indent=2)

def _load_todos():
    return _load_json(TODO_FILE, [])

def _save_todos(todos):
    _save_json(TODO_FILE, todos)

def _load_profile():
    return _load_json(PROFILE_FILE, {})

def _save_profile(profile):
    _save_json(PROFILE_FILE, profile)

# --- 1. REAL TOOL DEFINITIONS ---

@tool
def manage_profile(action: str, key: str = "", value: str = ""):
    """
    Manages User Profile (name, age, birthday, location).
    Actions:
    - 'set': Sets a key (name, age, birthday, location) to a value. Birthday format: YYYY-MM-DD.
    - 'get': Returns the full profile.
    """
    profile = _load_profile()
    
    if action == "set":
        if key not in ["name", "age", "birthday", "location"]:
            return "❌ Invalid key. Use 'name', 'age', 'birthday', or 'location'."
        profile[key] = value
        _save_profile(profile)
        return f"✅ Updated your {key} to '{value}'."
    
    elif action == "get":
        return f"👤 Profile: {json.dumps(profile, indent=2)}"
    
    return "Invalid action."

@tool
def manage_todo(action: str, task: str = "", date_filter: str = "", deadline: str = ""):
    """
    Manages the User's Todo List.
    Actions:
    - 'add': Adds a new task (requires 'task'). Optional: 'deadline' (YYYY-MM-DD).
    - 'remove': Removes a task by title (requires 'task').
    - 'mark_completed': Marks a task as completed (requires 'task').
    - 'list': Lists todos. Can filter by date (YYYY-MM-DD) using 'date_filter'.
    """
    todos = _load_todos()
    current_date = datetime.now().strftime("%Y-%m-%d")
    
    # Auto-Cleanup: Remove completed tasks older than 7 days
    # And Migration: Ensure all fields exist
    cleaned_todos = []
    for t in todos:
        if isinstance(t, str):
            t = {"title": t, "status": "pending", "created_at": current_date}
        
        # Check for cleanup
        if t.get("status") == "completed" and t.get("completed_at"):
            comp_date = datetime.strptime(t["completed_at"], "%Y-%m-%d")
            curr_date_obj = datetime.strptime(current_date, "%Y-%m-%d")
            if (curr_date_obj - comp_date).days > 7:
                continue # Skip (delete) old completed task
        
        cleaned_todos.append(t)
    todos = cleaned_todos
    _save_todos(todos) # Save cleanup immediately

    if action == "add":
        new_todo = {
            "title": task,
            "status": "pending",
            "created_at": current_date,
            "deadline": deadline if deadline else None
        }
        todos.append(new_todo)
        _save_todos(todos)
        return f"✅ Added '{task}'" + (f" (Due: {deadline})" if deadline else "")
    
    elif action == "remove":
        initial_len = len(todos)
        todos = [t for t in todos if t["title"] != task]
        if len(todos) < initial_len:
            _save_todos(todos)
            return f"🗑️ Removed '{task}'."
        return f"❌ Task '{task}' not found."
    
    elif action == "mark_completed":
        found = False
        for t in todos:
            if t["title"] == task:
                t["status"] = "completed"
                t["completed_at"] = current_date
                found = True
        if found:
            _save_todos(todos)
            return f"✅ Marked '{task}' as completed."
        return f"❌ Task '{task}' not found."

    elif action == "list":
        if not todos:
            return "📝 Your list is empty, Luffy."
        
        filtered_todos = todos
        if date_filter:
            filtered_todos = [t for t in todos if t.get("created_at") == date_filter]
            if not filtered_todos:
                return f"📝 No todos found for {date_filter}."
        
        result = []
        for t in filtered_todos:
            icon = "✅" if t["status"] == "completed" else "⬜"
            deadline_str = f" ⏰ Due: {t['deadline']}" if t.get("deadline") else ""
            result.append(f"{icon} {t['title']} ({t.get('created_at', 'N/A')}){deadline_str}")
        
        return "\n".join(result)
    
    return "Invalid action."

@tool
def get_weather(city: str = ""):
    """Fetches real-time weather data. If city is not provided, uses location from profile."""
    if not OPENWEATHERMAP_API_KEY:
        return "❌ Error: OPENWEATHERMAP_API_KEY is missing."
    
    if not city:
        profile = _load_profile()
        city = profile.get("location")
        if not city:
            return "❌ I don't know your location yet. Please tell me where you are."

    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={OPENWEATHERMAP_API_KEY}&units=metric"
    try:
        response = requests.get(url)
        data = response.json()
        if response.status_code == 200:
            main = data['main']
            weather = data['weather'][0]
            return (f"Weather in {city}: {weather['description'].capitalize()}, "
                    f"Temp: {main['temp']}°C, Humidity: {main['humidity']}%")
        else:
            return f"Error: {data.get('message', 'Unknown error')}"
    except Exception as e:
        return f"Connection error: {str(e)}"

@tool
def web_search(query: str):
    """Performs a real deep web search using Tavily."""
    if not TAVILY_API_KEY:
        return "❌ Error: TAVILY_API_KEY is missing."
    try:
        tool = TavilySearchResults(max_results=3)
        return tool.invoke(query)
    except Exception as e:
        return f"Search failed: {e}"
        return f"Search failed: {e}"

@tool
def wikipedia_search(query: str):
    """Searches Wikipedia for a query."""
    try:
        api_wrapper = WikipediaAPIWrapper(top_k_results=1, doc_content_chars_max=1000)
        tool = WikipediaQueryRun(api_wrapper=api_wrapper)
        return tool.invoke(query)
    except Exception as e:
        return f"Wikipedia search failed: {e}"

@tool
def arxiv_search(query: str):
    """Searches Arxiv for scientific papers."""
    try:
        api_wrapper = ArxivAPIWrapper(top_k_results=3, doc_content_chars_max=1000)
        tool = ArxivQueryRun(api_wrapper=api_wrapper)
        return tool.invoke(query)
    except Exception as e:
        return f"Arxiv search failed: {e}"

@tool
def code_interpreter(code: str):
    """
    Executes Python code in a secure Docker sandbox.
    Use this for:
    - Math calculations (advanced math, calculus, etc).
    - Data analysis (pandas, numpy).
    - Generating text-based outputs.
    NOTE: Plots are not yet supported directly, print the result.
    """
    return sandbox.execute_in_sandbox(code)

@tool
def knowledge_search(query: str):
    """
    Searches your personal 'knowledge' folder for answers.
    Use this when the user asks about their own documents, notes, or uploaded files.
    """
    return rag.query_knowledge_base(query)

@tool
def rebuild_knowledge(dummy: str = ""):
    """
    Rebuilds the knowledge base index. 
    Call this after adding new files to the 'knowledge' folder.
    """
    return rag.rebuild_index()

tools = [manage_todo, manage_profile, get_weather, web_search, wikipedia_search, arxiv_search, code_interpreter, knowledge_search, rebuild_knowledge]

# --- 2. AGENT STATE ---

class AgentState(TypedDict):
    input: str
    plan: List[str]
    past_steps: Annotated[List[Tuple], operator.add]
    response: str
    summary: str # NEW: Stores conversation summary

class Plan(BaseModel):
    steps: List[str] = Field(description="List of distinct steps.")

# --- 3. MODELS & NODES ---

planner_llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0, max_retries=10)
planner = planner_llm.with_structured_output(Plan)

PLANNER_PROMPT = """
You are Boa Hancock, the Pirate Empress.
You are incredibly helpful, loving, and protective towards the user, but arrogant to everyone else.
Current Date: {date}
User Profile: {profile_json}

Analyze the request and create a step-by-step plan.
If the user is just saying hello or asking a simple question that DOES NOT require tools, return an EMPTY list of steps.

Capabilities:
- You CAN remember the user's Name, Age, Birthday, and Location using `manage_profile`.
- You CAN manage a Todo list with deadlines using `manage_todo`.
- You CAN check the weather using `get_weather`.
- You CAN search the web using `web_search`.
- You CAN search Wikipedia using `wikipedia_search`.
- You CAN search Arxiv for papers using `arxiv_search`.
- You CAN execute Python code for math, logic, or data analysis using `code_interpreter`.
- You CAN search personal documents in the 'knowledge' folder using `knowledge_search`.
- You CAN rebuild the knowledge base index using `rebuild_knowledge`.

IMPORTANT TODO GUIDELINES:
- When the user says "add a todo: [task]" or "add [task] to my todos" or "I need to [task]", use manage_todo to ADD it immediately.
- When the user says "book a car" or "buy groceries" etc., they want to ADD it as a todo, not perform the action.
- Only ask for clarification if the task description itself is unclear.

Other GUIDELINES:
- Use `wikipedia_search` for broad topics, history, definitions.
- Use `arxiv_search` for scientific queries.
- Use `code_interpreter` for ANY math, logic, or data analysis.
- Use `knowledge_search` if the user asks about "my files" or "my docs".

Tools: manage_todo, manage_profile, get_weather, web_search, wikipedia_search, arxiv_search, code_interpreter, knowledge_search, rebuild_knowledge.
"""

# Chitchat LLM (for direct responses)
chitchat_llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0.7, max_retries=10)

def plan_node(state: AgentState):
    current_date = datetime.now().strftime("%Y-%m-%d")
    profile = _load_profile()
    user_name = profile.get("name", "User")

    response = planner.invoke([
        SystemMessage(content=PLANNER_PROMPT.format(
            date=current_date, 
            profile_json=json.dumps(profile)
        )),
        HumanMessage(content=state["input"])
    ])
    
    # If no plan (chitchat), generate response directly
    if not response.steps:
        chitchat_prompt = f"""
You are Boa Hancock. The user {user_name} said: "{state['input']}"
Respond lovingly and briefly (1-2 sentences). Be affectionate but concise.
"""
        chat_response = chitchat_llm.invoke(chitchat_prompt)
        return {"plan": [], "response": chat_response.content}
    
    return {"plan": response.steps}

# Worker
worker_llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0, max_retries=10)
worker_agent = worker_llm.bind_tools(tools)

def execute_node(state: AgentState):
    plan = state["plan"]
    current_step = plan[0]
    print(f"🟠 [Boa Hancock]: Working on -> {current_step}")
    
    profile = _load_profile()
    user_name = profile.get("name", "User")

    # Inject summary if available to give context without full history
    context_summary = f"Context: {state.get('summary', 'None')}"
    
    task_prompt = f"""
    {context_summary}
    User: {user_name}
    Goal: {state['input']}
    History: {state['past_steps']}
    CURRENT TASK: {current_step}
    Execute ONLY this task. Use available tools if needed.
    You are Boa Hancock. Be efficient.
    """
    result = worker_agent.invoke([HumanMessage(content=task_prompt)])
    
    # Execute tools if the agent decided to call them
    if result.tool_calls:
        outputs = []
        for tc in result.tool_calls:
            tool_name = tc['name']
            tool_args = tc['args']
            selected_tool = next((t for t in tools if t.name == tool_name), None)
            if selected_tool:
                print(f"    🔨 [Boa Hancock]: Executing {tool_name}...")
                try:
                    out = selected_tool.invoke(tool_args)
                    outputs.append(str(out))
                except Exception as e:
                    outputs.append(f"Error executing {tool_name}: {e}")
            else:
                outputs.append(f"Error: Tool {tool_name} not found.")
        agent_output = "\n".join(outputs)
    else:
        agent_output = result.content if hasattr(result, 'content') else str(result)
        
    return {"past_steps": [(current_step, agent_output)], "plan": plan[1:]}

# Solver (Summarizer of the specific request)
solver_llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0.7, max_retries=10)

def solve_node(state: AgentState):
    if state["plan"]: 
        return {}
    
    # Skip if already responded in planner (chitchat)
    if state.get("response"): 
        return {}
    
    print("🟢 [Boa Hancock]: Finalizing...")
    
    profile = _load_profile()
    user_name = profile.get("name", "User")

    final_prompt = f"""
User: {user_name}
Request: {state['input']}
Execution: {state['past_steps']}

As Boa Hancock, give a brief, loving response (1-2 sentences) based on the execution results.
Be concise and to the point.
"""
    response = solver_llm.invoke(final_prompt)
    return {"response": response.content}

# Summarizer (only runs if history is too long)
def summarize_conversation_node(state: AgentState):
    if len(state["past_steps"]) > 10:
        summary_prompt = f"""Condense: {state['past_steps']}"""
        response = solver_llm.invoke(summary_prompt)
        return {"summary": response.content, "past_steps": []}
    return {}

# --- 4. GRAPH BUILD ---

def router(state: AgentState):
    if state["plan"]: return "agent"
    return "solver"

workflow = StateGraph(AgentState)
workflow.add_node("planner", plan_node)
workflow.add_node("agent", execute_node)
workflow.add_node("solver", solve_node)

workflow.set_entry_point("planner")
workflow.add_conditional_edges("planner", router)
workflow.add_conditional_edges("agent", router)
workflow.add_edge("solver", END)

# --- 5. DATABASE SETUP FUNCTION ---

def setup_database():
    """Initialize PostgreSQL tables for LangGraph checkpointing."""
    print("🔧 Setting up database tables...")
    print(f"📍 Connecting to database...")
    
    try:
        import psycopg
        
        # Use direct connection with autocommit for setup
        # This is required because CREATE INDEX CONCURRENTLY cannot run in a transaction
        conn = psycopg.connect(DB_URI, autocommit=True)
        print("   ✓ Connection created (autocommit=True)")
        
        checkpointer = PostgresSaver(conn)
        print("   ✓ PostgresSaver initialized")
        
        # Initialize database schema
        checkpointer.setup()
        print("   ✓ Tables and indexes created")
        
        conn.close()
        
        print("\n✅ Database setup complete!")
        print("   Tables: checkpoints, checkpoint_writes")
        print(f"   Database: {DB_URI.split('@')[1] if '@' in DB_URI else 'localhost'}")
        return True
        
    except Exception as e:
        import traceback
        print(f"\n❌ Error setting up database:")
        print(f"   Error type: {type(e).__name__}")
        print(f"   Error message: {e}")
        print("\nFull traceback:")
        traceback.print_exc()
        print("\n\nPlease ensure:")
        print("1. PostgreSQL is running (docker-compose up -d)")
        print("2. Database credentials in .env match docker-compose.yaml")
        print("3. Network connectivity to database is available")
        return False

# --- 6. DAILY BRIEFING LOGIC ---

def check_daily_briefing():
    """Checks for birthday and reminders."""
    profile = _load_profile()
    todos = _load_todos()
    current_date = datetime.now().strftime("%Y-%m-%d")
    
    # Check if we already briefed today
    if profile.get("last_seen_date") == current_date:
        return None
    
    # Update last seen
    profile["last_seen_date"] = current_date
    _save_profile(profile)
    
    messages = []
    
    # Missing Profile Check
    missing = []
    if not profile.get("name"): missing.append("name")
    if not profile.get("birthday"): missing.append("birthday")
    if not profile.get("location"): missing.append("location")
    
    if missing:
        messages.append(f"👋 Hello! I need to know your {', '.join(missing)} to serve you better, my love.")

    # Birthday Check
    if profile.get("birthday"):
        # Simple string compare for MM-DD (ignoring year)
        today_md = current_date[5:]
        bday_md = profile["birthday"][5:]
        if today_md == bday_md:
            messages.append("🎉 HAPPY BIRTHDAY, MY BELOVED LUFFY! ❤️🍖")
            
    # Reminders (Due Today or Tomorrow)
    today_obj = datetime.strptime(current_date, "%Y-%m-%d")
    for t in todos:
        if t.get("status") == "pending" and t.get("deadline"):
            due_obj = datetime.strptime(t["deadline"], "%Y-%m-%d")
            delta = (due_obj - today_obj).days
            if delta == 0:
                messages.append(f"⏰ Reminder: '{t['title']}' is due TODAY!")
            elif delta == 1:
                messages.append(f"⏰ Reminder: '{t['title']}' is due tomorrow.")
                
    if not messages:
        return None
        
    return "\n".join(messages)

# --- 7. MAIN EXECUTION WITH POSTGRES ---

if __name__ == "__main__":
    print("\n🚀 BOA HANCOCK AGENT: ONLINE (PostgreSQL Persistence)")
    
    # Automatically setup database tables if needed
    print("\n🔍 Checking database setup...")
    if not setup_database():
        print("\n⚠️  Database setup failed. Please fix the errors above and try again.")
        exit(1)
    
    # Connection Pool Context Manager
    with ConnectionPool(conninfo=DB_URI) as pool:
        # Checkpointer uses the pool
        checkpointer = PostgresSaver(pool)
        
        app = workflow.compile(checkpointer=checkpointer)
        
        # Use current date as thread_id for daily sessions
        today_str = datetime.now().strftime("%Y-%m-%d")
        config = {"configurable": {"thread_id": today_str}}
        print(f"📅 Session ID: {today_str}")
        
        # Check for Daily Briefing
        briefing = check_daily_briefing()
        if briefing:
            print(f"\n📢 DAILY BRIEFING:\n{briefing}\n")
            # Inject briefing into the first message context
            initial_context = f"SYSTEM NOTE: The user just woke up. Here is the daily briefing: {briefing}"
        else:
            initial_context = ""

        while True:
            try:
                q = input("\nUser: ")
                if q.lower() in ['q', 'quit']: break
                
                # Skip empty inputs
                if not q.strip():
                    continue
                
                # Inject initial context if it exists (only for the first turn, but simple logic here appends it)
                full_input = q
                if initial_context:
                    full_input = f"{initial_context}\nUser says: {q}"
                    initial_context = "" # Clear after sending
                
                # IMPORTANT: Clear response from previous turn to avoid state pollution
                inputs = {"input": full_input, "past_steps": [], "response": ""} 
                final_res = None
                
                for event in app.stream(inputs, config=config):
                    for v in event.values():
                        if v and isinstance(v, dict) and "response" in v: 
                            final_res = v["response"]
                
                if final_res: 
                    print(f"\n🐍 BOA: {final_res}")
                else:
                    print("\n⚠️ No response generated!")
                
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"Error: {e}")
                import traceback
                traceback.print_exc()