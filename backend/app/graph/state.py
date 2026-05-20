from typing import TypedDict, Annotated, Sequence, List
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages

class CRMState(TypedDict):
    hcp_name: str
    hospital_clinic: str
    interaction_date: str
    product_discussed: str
    sentiment: str
    brochure_shared: bool
    follow_up_needed: bool
    notes: str
    ai_summary: str
    follow_up_recommendation: str
    compliance_alerts: List[str]

class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], add_messages]
    crm_state: CRMState
    tools_called: List[str]
