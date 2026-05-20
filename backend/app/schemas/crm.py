from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class CRMStateSchema(BaseModel):
    hcp_name: Optional[str] = ""
    hospital_clinic: Optional[str] = ""
    interaction_date: Optional[str] = ""
    product_discussed: Optional[str] = ""
    sentiment: Optional[str] = ""
    brochure_shared: bool = False
    follow_up_needed: bool = False
    notes: Optional[str] = ""
    ai_summary: Optional[str] = ""
    follow_up_recommendation: Optional[str] = ""
    compliance_alerts: List[str] = []

class MessageSchema(BaseModel):
    sender: str  # 'user' or 'assistant'
    content: str
    tool_called: Optional[str] = None

class ChatRequest(BaseModel):
    message: str
    crm_state: CRMStateSchema
    chat_history: List[MessageSchema] = []

class ChatResponse(BaseModel):
    message: str
    crm_state: CRMStateSchema
    tool_called: Optional[str] = None
    tool_output: Optional[str] = None

class InteractionCreate(CRMStateSchema):
    pass

class InteractionResponse(CRMStateSchema):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True
        orm_mode = True
