import os
import sys
from decouple import config

# Load Env
os.environ["GOOGLE_API_KEY"] = config('GOOGLE_API_KEY', default='')

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from app.tools import rag
    from app.tools import sandbox
except ImportError as e:
    print(f"❌ Import Error: {e}")
    print("Please run 'uv sync' or install dependencies.")
    sys.exit(1)

def test_rag():
    print("\n--- 🧠 Testing RAG (Knowledge Base) ---")
    
    # 1. Rebuild
    print("1. Rebuilding Index (this might take a moment)...")
    try:
        res = rag.rebuild_index()
        print(f"   {res}")
    except Exception as e:
        print(f"   ❌ Rebuild failed: {e}")
        return

    # 2. Query
    print("2. Querying for 'secret code'...")
    try:
        answer = rag.query_knowledge_base("What is the secret code?")
        print(f"   Bot Answer: {answer}")
        
        if "998877" in answer:
            print("   ✅ SUCCESS: Secret code found!")
        else:
            print("   ❌ FAILURE: Secret code NOT found.")
    except Exception as e:
        print(f"   ❌ Query failed: {e}")

def test_sandbox():
    print("\n--- 🐍 Testing Secure Code Interpreter (Docker) ---")
    
    # 1. Build
    print("1. Checking/Building Docker Image (twin-sandbox)...")
    try:
        res = sandbox.build_sandbox_image()
        print(f"   {res}")
        if "❌" in res:
            print("   ⚠️ Skipping execution test due to build failure.")
            return
    except Exception as e:
        print(f"   ❌ Build failed: {e}")
        return

    # 2. Execute
    print("2. Executing Math: 123 * 456")
    code = "print(123 * 456)"
    try:
        output = sandbox.execute_in_sandbox(code)
        print(f"   Output: {output.strip()}")
        
        if "56088" in output:
            print("   ✅ SUCCESS: Math calculation correct!")
        else:
            print("   ❌ FAILURE: Unexpected output.")
    except Exception as e:
        print(f"   ❌ Execution failed: {e}")

if __name__ == "__main__":
    print("🚀 Starting Feature Verification...")
    test_rag()
    test_sandbox()
    print("\nDone.")
