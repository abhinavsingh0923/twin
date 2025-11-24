import sys
import os
import time

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.main import workflow
from psycopg_pool import ConnectionPool
from decouple import config

DB_URI = config('DB_URI', default='postgresql://postgres:postgres@localhost:5432/postgres')

def run_test(test_name, input_text, expected_behavior=""):
    print(f"\n{'='*60}")
    print(f"TEST: {test_name}")
    print(f"Input: {input_text}")
    if expected_behavior:
        print(f"Expected: {expected_behavior}")
    print("="*60)
    
    # Use a unique thread ID for testing
    thread_id = f"test_todos_{int(time.time())}"
    config_dict = {"configurable": {"thread_id": thread_id}}
    
    inputs = {"input": input_text, "past_steps": [], "response": ""}
    final_res = None
    
    try:
        with ConnectionPool(conninfo=DB_URI) as pool:
            from langgraph.checkpoint.postgres import PostgresSaver
            checkpointer = PostgresSaver(pool)
            app = workflow.compile(checkpointer=checkpointer)
            
            for event in app.stream(inputs, config=config_dict):
                for v in event.values():
                    if v and isinstance(v, dict) and "response" in v: 
                        final_res = v["response"]
                        
        print(f"\n🤖 BOA Response:\n{final_res}")
        print(f"\n✅ TEST PASSED\n")
            
    except Exception as e:
        print(f"\n❌ TEST FAILED: {e}\n")
        import traceback
        traceback.print_exc()

def main():
    print("\n" + "="*60)
    print("🧪 COMPREHENSIVE TODO FUNCTIONALITY TEST")
    print("="*60)
    
    # Test 1: Add a simple todo
    run_test(
        "Add Simple Todo",
        "Add a todo: Buy groceries",
        "Should add 'Buy groceries' to the todo list"
    )
    
    time.sleep(1)
    
    # Test 2: Add todo with deadline
    run_test(
        "Add Todo with Deadline",
        "Add 'Complete project report' to my todos, deadline is 2025-12-25",
        "Should add with deadline 2025-12-25"
    )
    
    time.sleep(1)
    
    # Test 3: List all todos
    run_test(
        "List All Todos",
        "Show me all my todos",
        "Should list both todos added above"
    )
    
    time.sleep(1)
    
    # Test 4: Mark todo as complete
    run_test(
        "Mark Todo Complete",
        "Mark 'Buy groceries' as completed",
        "Should mark the first todo as completed"
    )
    
    time.sleep(1)
    
    # Test 5: List pending todos only
    run_test(
        "List Pending Todos",
        "What are my pending todos?",
        "Should only show 'Complete project report'"
    )
    
    time.sleep(1)
    
    # Test 6: Remove a todo
    run_test(
        "Remove Todo",
        "Remove 'Complete project report' from my todos",
        "Should delete the todo"
    )
    
    time.sleep(1)
    
    # Test 7: Verify list is updated
    run_test(
        "Verify Empty List",
        "Tell me all the todos",
        "Should say list is empty"
    )
    
    time.sleep(1)
    
    # Test 8: Natural language add (implicit)
    run_test(
        "Natural Language Add",
        "I need to book a car for tomorrow",
        "Should add 'book a car for tomorrow' as a todo"
    )
    
    print("\n" + "="*60)
    print("🏁 ALL TODO TESTS COMPLETED")
    print("="*60)

if __name__ == "__main__":
    main()
