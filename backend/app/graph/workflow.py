import json
from typing import Literal, Dict, Any, List
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, AIMessage, ToolMessage, BaseMessage
from langgraph.graph import StateGraph, START, END

from app.config import GROQ_API_KEY, GROQ_MODEL
from app.graph.state import AgentState, CRMState
from app.tools.crm_tools import (
    log_interaction_tool,
    edit_interaction_tool,
    summarize_interaction_tool,
    followup_recommendation_tool,
    compliance_checker_tool
)

# 1. Define LLM and bind tools
def get_agent_llm():
    tools = [
        log_interaction_tool,
        edit_interaction_tool,
        summarize_interaction_tool,
        followup_recommendation_tool,
        compliance_checker_tool
    ]
    return ChatGroq(
        model=GROQ_MODEL,
        groq_api_key=GROQ_API_KEY,
        temperature=0.0
    ).bind_tools(tools)


# 2. Define the Agent/LLM Node
def agent_node(state: AgentState) -> Dict[str, Any]:
    llm = get_agent_llm()
    
    # System Prompt telling the agent how to act as a CRM Copilot
    sys_prompt = (
        "You are an expert, AI-First CRM Copilot for Pharmaceutical and Medical representatives logging interactions with Healthcare Professionals (HCPs).\n"
        "The user CANNOT edit the CRM form on the left manually. It is read-only. The user controls the form fields ONLY by talking to you. You MUST call the appropriate tool to update the form fields in real-time.\n\n"
        "Core Instructions:\n"
        "1. When the user describes a new interaction or meeting (e.g. 'Today I met Dr Smith at clinic, discussed Product X, sentiment positive, shared brochures...'), call 'log_interaction_tool'. Ensure you extract the HCP Name, Clinic/Hospital, Product discussed, Sentiment, whether brochures were shared, and write down clear Notes.\n"
        "2. If the user corrects or updates specific fields (e.g. 'Actually the doctor was...', 'Change sentiment to negative', 'The date was yesterday'), call 'edit_interaction_tool' to update ONLY those fields. Do not clear the other fields.\n"
        "3. If the user requests a summary (e.g. 'Summarize this interaction'), call 'summarize_interaction_tool' using the current Notes.\n"
        "4. If the user asks for recommendations (e.g. 'What follow-up action do you recommend?'), call 'followup_recommendation_tool'.\n"
        "5. If the user asks to scan/check for compliance (e.g. 'Check this for compliance issues'), call 'compliance_checker_tool'.\n\n"
        "Tool Execution Behavior:\n"
        "Once you call a tool and receive its output, formulate a conversational, professional response to the user explaining what you updated, summarize the current form values, and provide helpful guidance."
    )
    
    messages = [SystemMessage(content=sys_prompt)] + list(state["messages"])
    response = llm.invoke(messages)
    
    # Return standard message list addition
    return {"messages": [response]}

# 3. Define Tool Executor Node
def tool_node(state: AgentState) -> Dict[str, Any]:
    last_message = state["messages"][-1]
    
    if not isinstance(last_message, AIMessage) or not last_message.tool_calls:
        return {}
        
    crm_state = dict(state["crm_state"])
    tools_called = list(state.get("tools_called", []))
    tool_messages = []
    
    # Mapping of tool names to their actual Python tool functions
    tools_map = {
        "log_interaction_tool": log_interaction_tool,
        "edit_interaction_tool": edit_interaction_tool,
        "summarize_interaction_tool": summarize_interaction_tool,
        "followup_recommendation_tool": followup_recommendation_tool,
        "compliance_checker_tool": compliance_checker_tool
    }
    
    for tool_call in last_message.tool_calls:
        tool_name = tool_call["name"]
        tool_args = tool_call["args"]
        tool_id = tool_call["id"]
        
        tools_called.append(tool_name)
        
        # Inject state fields as fallbacks if needed for contextual tools
        if tool_name == "summarize_interaction_tool":
            if "notes" not in tool_args or not tool_args["notes"]:
                tool_args["notes"] = crm_state.get("notes", "")
            if "product_discussed" not in tool_args or not tool_args["product_discussed"]:
                tool_args["product_discussed"] = crm_state.get("product_discussed", "")
                
        elif tool_name == "followup_recommendation_tool":
            if "notes" not in tool_args or not tool_args["notes"]:
                tool_args["notes"] = crm_state.get("notes", "")
            if "sentiment" not in tool_args or not tool_args["sentiment"]:
                tool_args["sentiment"] = crm_state.get("sentiment", "Neutral")
                
        elif tool_name == "compliance_checker_tool":
            if "notes" not in tool_args or not tool_args["notes"]:
                tool_args["notes"] = crm_state.get("notes", "")
                
        # Execute the tool
        tool_func = tools_map.get(tool_name)
        if not tool_func:
            output = f"Error: Tool '{tool_name}' not found."
        else:
            try:
                output = tool_func.invoke(tool_args)
            except Exception as e:
                output = f"Execution error in tool '{tool_name}': {str(e)}"
                
        # Parse output and merge into CRM State
        if "Error" not in output and "Execution error" not in output:
            try:
                if tool_name == "log_interaction_tool":
                    parsed = json.loads(output)
                    for k, v in parsed.items():
                        crm_state[k] = v
                elif tool_name == "edit_interaction_tool":
                    parsed = json.loads(output)
                    for k, v in parsed.items():
                        if v is not None:
                            crm_state[k] = v
                elif tool_name == "summarize_interaction_tool":
                    crm_state["ai_summary"] = output
                elif tool_name == "followup_recommendation_tool":
                    crm_state["follow_up_recommendation"] = output
                    crm_state["follow_up_needed"] = True
                elif tool_name == "compliance_checker_tool":
                    parsed = json.loads(output)
                    crm_state["compliance_alerts"] = parsed.get("compliance_alerts", [])
            except Exception as ex:
                print(f"Error parsing tool output: {ex}")
                
        tool_messages.append(ToolMessage(content=output, tool_call_id=tool_id))
        
    return {
        "crm_state": crm_state,
        "messages": tool_messages,
        "tools_called": tools_called
    }

# 4. Router logic
def should_continue(state: AgentState) -> Literal["tools", "__end__"]:
    last_message = state["messages"][-1]
    if isinstance(last_message, AIMessage) and last_message.tool_calls:
        return "tools"
    return "__end__"

# 5. Build Graph
workflow = StateGraph(AgentState)

# Add Nodes
workflow.add_node("agent", agent_node)
workflow.add_node("tools", tool_node)

# Set Entry Point
workflow.set_entry_point("agent")

# Add Conditional Edges
workflow.add_conditional_edges(
    "agent",
    should_continue,
    {
        "tools": "tools",
        "__end__": END
    }
)

# Add standard edge from tool execution back to the agent node to generate a response
workflow.add_edge("tools", "agent")

# Compile the LangGraph
compiled_graph = workflow.compile()
