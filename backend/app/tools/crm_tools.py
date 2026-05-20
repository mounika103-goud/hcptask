import json
from typing import Optional, List, Dict, Any
from langchain_core.tools import tool
from langchain_groq import ChatGroq
from app.config import GROQ_API_KEY, GROQ_MODEL

# Shared LLM helper for inner tool reasoning
def get_tool_llm():
    return ChatGroq(
        model=GROQ_MODEL,
        groq_api_key=GROQ_API_KEY,
        temperature=0.0
    )

@tool
def log_interaction_tool(
    hcp_name: str,
    hospital_clinic: Optional[str] = "",
    interaction_date: Optional[str] = "",
    product_discussed: Optional[str] = "",
    sentiment: Optional[str] = "Neutral",
    brochure_shared: Optional[bool] = False,
    follow_up_needed: Optional[bool] = False,
    notes: Optional[str] = ""
) -> str:
    """
    Creates/populates initial CRM interaction fields. Call this when the user describes a new interaction or meeting with an HCP.
    It extracts core details like the HCP's name, clinic, products discussed, date, sentiment, brochures, and notes.
    """
    result = {
        "hcp_name": hcp_name,
        "hospital_clinic": hospital_clinic or "",
        "interaction_date": interaction_date or "",
        "product_discussed": product_discussed or "",
        "sentiment": sentiment or "Neutral",
        "brochure_shared": bool(brochure_shared),
        "follow_up_needed": bool(follow_up_needed),
        "notes": notes or ""
    }
    return json.dumps(result)

@tool
def edit_interaction_tool(
    hcp_name: Optional[str] = None,
    hospital_clinic: Optional[str] = None,
    interaction_date: Optional[str] = None,
    product_discussed: Optional[str] = None,
    sentiment: Optional[str] = None,
    brochure_shared: Optional[bool] = None,
    follow_up_needed: Optional[bool] = None,
    notes: Optional[str] = None
) -> str:
    """
    Updates ONLY the specified fields, preserving all other fields. Call this when the user says 'Actually the doctor was...', 'Change the date to...', 'Change sentiment to...', or corrects specific details.
    """
    updates = {}
    if hcp_name is not None:
        updates["hcp_name"] = hcp_name
    if hospital_clinic is not None:
        updates["hospital_clinic"] = hospital_clinic
    if interaction_date is not None:
        updates["interaction_date"] = interaction_date
    if product_discussed is not None:
        updates["product_discussed"] = product_discussed
    if sentiment is not None:
        updates["sentiment"] = sentiment
    if brochure_shared is not None:
        updates["brochure_shared"] = bool(brochure_shared)
    if follow_up_needed is not None:
        updates["follow_up_needed"] = bool(follow_up_needed)
    if notes is not None:
        updates["notes"] = notes
        
    return json.dumps(updates)

@tool
def summarize_interaction_tool(notes: str, product_discussed: str = "") -> str:
    """
    Generates a concise, highly professional medical CRM summary based on the provided interaction notes and product.
    """
    if not notes:
        return "No notes provided to summarize."
        
    llm = get_tool_llm()
    prompt = (
        "You are an expert Pharmaceutical CRM Medical Writer.\n"
        "Generate a highly concise, professional, bulleted medical CRM summary based on the following notes. "
        "Focus on scientific interest, patient profiles discussed (if any), and HCP feedback.\n"
        f"Product discussed: {product_discussed}\n"
        f"Notes:\n{notes}\n\n"
        "Summary:"
    )
    try:
        response = llm.invoke(prompt)
        return response.content.strip()
    except Exception as e:
        return f"Failed to generate summary: {str(e)}"

@tool
def followup_recommendation_tool(notes: str, sentiment: str = "Neutral") -> str:
    """
    Suggests the next sales or medical science liaison (MSL) action plan based on the interaction notes and HCP sentiment.
    """
    if not notes:
        return "Provide interaction details or notes to generate follow-up recommendations."
        
    llm = get_tool_llm()
    prompt = (
        "You are a Sales Excellence & MSL Coach in a premium pharmaceutical company.\n"
        "Analyze the following interaction notes and HCP sentiment, and recommend a specific next sales action or follow-up plan.\n"
        "Provide a clear, actionable recommendation, e.g., 'Schedule follow-up in 2 weeks to share clinical trial data on Product X' or 'Send patient education pamphlets'.\n"
        f"HCP Sentiment: {sentiment}\n"
        f"Notes: {notes}\n\n"
        "Recommendation:"
    )
    try:
        response = llm.invoke(prompt)
        return response.content.strip()
    except Exception as e:
        return f"Failed to generate recommendations: {str(e)}"

@tool
def compliance_checker_tool(notes: str) -> str:
    """
    Analyzes the interaction notes to detect any compliance, regulatory, or off-label risks. It flags guaranteed efficacy statements or off-label treatment claims.
    """
    if not notes:
        return json.dumps({"compliance_alerts": []})
        
    llm = get_tool_llm()
    prompt = (
        "You are a Pharmaceutical Compliance Officer.\n"
        "Review the following CRM notes for any compliance, regulatory, or promotional violations. "
        "Identify and flag issues like:\n"
        "1. Off-label claims (promoting the drug for non-approved diseases/conditions)\n"
        "2. Unsupported efficacy statements (e.g., claiming '100% cure', 'no side effects', 'guaranteed outcome')\n"
        "3. Lack of fair balance (talking only about benefits without safety warnings)\n"
        "4. Unauthorized gifts or bribery references.\n\n"
        f"Notes:\n{notes}\n\n"
        "If there are any risks, explain them clearly in a short list. "
        "If there are absolutely no risks, return a list with 'No compliance issues detected.'\n"
        "Respond STRICTLY in JSON format with a single key 'compliance_alerts' holding a list of strings. E.g.:\n"
        '{"compliance_alerts": ["Warning: Unsupported efficacy statement - claiming a guaranteed cure is highly risky.", "Warning: Off-label promotion risk - discussing pediatric use for an adult-only product."]}\n'
        "Ensure the output is valid JSON, nothing else."
    )
    try:
        response = llm.invoke(prompt)
        text = response.content.strip()
        # Clean markdown wrappers if any
        if text.startswith("```json"):
            text = text[7:]
        if text.endswith("```"):
            text = text[:-3]
        text = text.strip()
        
        parsed = json.loads(text)
        if "compliance_alerts" in parsed:
            # Filter out placeholder positive messages so we only show actual warnings if wanted
            return json.dumps(parsed)
        return json.dumps({"compliance_alerts": [text]})
    except Exception as e:
        # Fallback to a simpler parse or raw string wrap
        return json.dumps({"compliance_alerts": [f"Compliance scan executed: {str(e)}"]})
