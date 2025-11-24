import sys
import os
import time
from datetime import datetime

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.main import workflow
from psycopg_pool import ConnectionPool
from decouple import config

DB_URI = config('DB_URI', default='postgresql://postgres:postgres@localhost:5432/postgres')

def run_test(test_name, input_text):
    print(f"\n🧪 TEST: {test_name}")
    print(f"   Input: {input_text}")
    print("   Running...")
    
    # Use a unique thread ID for testing to avoid polluting main history
    thread_id = f"test_run_{int(time.time())}"
    config = {"configurable": {"thread_id": thread_id}}
    
    inputs = {"input": input_text, "past_steps": []}
    final_res = None
    
    try:
        # We need to use the connection pool just like main.py
        with ConnectionPool(conninfo=DB_URI) as pool:
            from langgraph.checkpoint.postgres import PostgresSaver
            checkpointer = PostgresSaver(pool)
            app = workflow.compile(checkpointer=checkpointer)
            
            for event in app.stream(inputs, config=config):
                for v in event.values():
                    if v and isinstance(v, dict) and "response" in v: 
                        final_res = v["response"]
                        
        print(f"   🤖 Response: {final_res}")
        if final_res:
            print("   ✅ PASSED")
        else:
            print("   ❌ FAILED (No response)")
            
    except Exception as e:
        print(f"   ❌ ERROR: {e}")

def main():
    print("🚀 STARTING COMPREHENSIVE FEATURE TEST")
    print("   Note: Rate limits are handled by max_retries=10 in LLM config.")
    
    # 1. Profile
    run_test("Profile Management", "My name is Luffy and I want to be King of the Pirates. Set my age to 19.")
    
    # 2. Todo
    run_test("Todo Management", "Add a todo to 'Find the One Piece' due by 2025-12-31.")
    
    # 3. Weather
    run_test("Weather", "What is the weather in Tokyo?")
    
    # 4. Web Search
    run_test("Web Search", "Who is the current Yonko in One Piece?")
    
    # 5. Wikipedia
    run_test("Wikipedia", "Search Wikipedia for 'Monkey D. Luffy'.")
    
    # 6. Arxiv
    run_test("Arxiv", "Find me a paper about 'Attention is All You Need' on Arxiv.")
    
    # 7. RAG (Knowledge)
    # Ensure secret.txt exists (created in previous steps)
    run_test("RAG (Knowledge)", "Rebuild my knowledge base and then tell me what the secret code is.")
    
    # 8. Code Interpreter
    run_test("Code Interpreter", "Calculate the sum of the first 50 prime numbers using Python.")
    
    print("\n🏁 ALL TESTS COMPLETED.")

if __name__ == "__main__":
    main()
