import json
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List

from app.config import GROQ_API_KEY, GROQ_MODEL
from app.db.database import engine, Base, get_db
from app.db import models
from app.schemas.crm import ChatRequest, ChatResponse, CRMStateSchema, InteractionResponse, InteractionCreate
from app.graph.workflow import compiled_graph
from app.graph.state import CRMState
from langchain_core.messages import HumanMessage, AIMessage

# Initialize database tables on startup
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="AI-First CRM HCP Module Backend",
    description="FastAPI Backend orchestration using LangGraph with Groq for AI-controlled CRM logs.",
    version="1.0.0"
)

# Enable CORS for React frontend development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {
        "status": "online",
        "service": "AI-First CRM HCP Module API",
        "engine": f"LangGraph + Groq ({GROQ_MODEL})"
    }

@app.post("/api/chat", response_model=ChatResponse)
def chat_with_agent(payload: ChatRequest):
    """
    Main endpoint for conversational interaction. 
    Accepts user prompt, active CRM form state, and previous history,
    runs them through the LangGraph agent, and returns the updated chat response + CRM form state.
    """
    if not GROQ_API_KEY:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="GROQ_API_KEY is not configured on the backend. Please add your API key."
        )

    # 1. Reconstruct message history from payload for LangGraph conversation memory
    messages = []
    for msg in payload.chat_history:
        if msg.sender == "user":
            messages.append(HumanMessage(content=msg.content))
        elif msg.sender == "assistant":
            messages.append(AIMessage(content=msg.content))
            
    # Add the latest user prompt
    messages.append(HumanMessage(content=payload.message))
    
    # 2. Format backend CRMState representation
    current_crm_state: CRMState = {
        "hcp_name": payload.crm_state.hcp_name or "",
        "hospital_clinic": payload.crm_state.hospital_clinic or "",
        "interaction_date": payload.crm_state.interaction_date or "",
        "product_discussed": payload.crm_state.product_discussed or "",
        "sentiment": payload.crm_state.sentiment or "Neutral",
        "brochure_shared": payload.crm_state.brochure_shared,
        "follow_up_needed": payload.crm_state.follow_up_needed,
        "notes": payload.crm_state.notes or "",
        "ai_summary": payload.crm_state.ai_summary or "",
        "follow_up_recommendation": payload.crm_state.follow_up_recommendation or "",
        "compliance_alerts": payload.crm_state.compliance_alerts or []
    }
    
    # 3. Build initial LangGraph agent state
    initial_graph_state = {
        "messages": messages,
        "crm_state": current_crm_state,
        "tools_called": []
    }
    
    # 4. Invoke LangGraph Execution Graph
    try:
        execution_result = compiled_graph.invoke(initial_graph_state)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error in LangGraph workflow processing: {str(e)}"
        )
        
    # 5. Extract response details
    last_message = execution_result["messages"][-1]
    assistant_reply = last_message.content if hasattr(last_message, "content") else str(last_message)
    
    updated_crm_state = execution_result["crm_state"]
    tools_called = execution_result.get("tools_called", [])
    
    # Identify which tool was run in the last cycle
    primary_tool = tools_called[-1] if tools_called else None
    
    # Construct response
    return ChatResponse(
        message=assistant_reply,
        crm_state=CRMStateSchema(**updated_crm_state),
        tool_called=primary_tool,
        tool_output="Tool executed successfully." if primary_tool else None
    )

@app.post("/api/interactions", response_model=InteractionResponse)
def save_interaction(payload: InteractionCreate, db: Session = Depends(get_db)):
    """
    Saves an AI-filled interaction report to the database for persistence.
    """
    db_interaction = models.Interaction(
        hcp_name=payload.hcp_name,
        hospital_clinic=payload.hospital_clinic,
        interaction_date=payload.interaction_date,
        product_discussed=payload.product_discussed,
        sentiment=payload.sentiment,
        brochure_shared=payload.brochure_shared,
        follow_up_needed=payload.follow_up_needed,
        notes=payload.notes,
        ai_summary=payload.ai_summary,
        follow_up_recommendation=payload.follow_up_recommendation,
        compliance_alerts=payload.compliance_alerts
    )
    
    db.add(db_interaction)
    db.commit()
    db.refresh(db_interaction)
    
    return db_interaction

@app.get("/api/interactions", response_model=List[InteractionResponse])
def get_interactions(db: Session = Depends(get_db)):
    """
    Returns the list of all persistent CRM interactions, sorted by most recent first.
    """
    return db.query(models.Interaction).order_by(models.Interaction.id.desc()).all()

@app.get("/api/interactions/{interaction_id}", response_model=InteractionResponse)
def get_interaction(interaction_id: int, db: Session = Depends(get_db)):
    """
    Retrieves a single CRM interaction details by primary ID.
    """
    db_interaction = db.query(models.Interaction).filter(models.Interaction.id == interaction_id).first()
    if not db_interaction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Interaction ID {interaction_id} not found."
        )
    return db_interaction
