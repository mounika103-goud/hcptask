import sys
import os

# Add parent directory of 'app' to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

print("Checking backend imports and structure...")

try:
    from app.config import GROQ_API_KEY, DATABASE_URL, GROQ_MODEL
    print(f"[OK] Config loaded. Database URL: {DATABASE_URL}")
    print(f"[OK] Groq API Key found: {'Yes (Length: ' + str(len(GROQ_API_KEY)) + ')' if GROQ_API_KEY else 'No'}")
    print(f"[OK] Groq LLM Model: {GROQ_MODEL}")
    
    from app.db.database import Base, engine, get_db
    print("[OK] DB Connection utility imported successfully.")
    
    from app.db.models import Interaction, ChatMessage
    print("[OK] SQLAlchemy Database models imported successfully.")
    
    from app.schemas.crm import ChatRequest, ChatResponse
    print("[OK] Pydantic validation schemas imported successfully.")
    
    from app.tools.crm_tools import (
        log_interaction_tool, 
        edit_interaction_tool, 
        summarize_interaction_tool, 
        followup_recommendation_tool, 
        compliance_checker_tool
    )
    print("[OK] All 5 AI reasoning tools loaded successfully.")
    
    from app.graph.state import AgentState
    print("[OK] LangGraph state definitions loaded.")
    
    from app.graph.workflow import compiled_graph
    print("[OK] Compiled LangGraph state workflow compiled successfully.")
    
    print("\n[SUCCESS] Backend Python code checks out perfectly!")
    
except Exception as e:
    print(f"\n[ERROR] Backend validation failed: {str(e)}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
