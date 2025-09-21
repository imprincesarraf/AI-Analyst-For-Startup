import json
from typing import Dict
from backend.api import call_gemini, EXTRACTION_PROMPT, RISK_ANALYSIS_PROMPT, DEAL_NOTE_PROMPT

def extract_startup_data(text: str) -> Dict:
    """Extract structured data from startup documents"""
    response = call_gemini(EXTRACTION_PROMPT, text)
    try:
        start_idx = response.find('{')
        end_idx = response.rfind('}') + 1
        if start_idx != -1 and end_idx != 0:
            json_str = response[start_idx:end_idx]
            return json.loads(json_str)
    except Exception:
        pass
    return {"error": "Failed to extract structured data", "raw_response": response}

def analyze_risks(data: Dict) -> Dict:
    """Analyze startup for risks and red flags"""
    data_str = json.dumps(data, indent=2)
    response = call_gemini(RISK_ANALYSIS_PROMPT, data_str)
    try:
        start_idx = response.find('{')
        end_idx = response.rfind('}') + 1
        if start_idx != -1 and end_idx != 0:
            json_str = response[start_idx:end_idx]
            return json.loads(json_str)
    except Exception:
        pass
    return {"error": "Failed to analyze risks", "raw_response": response}

def generate_deal_note(data: Dict, risk_analysis: Dict) -> str:
    """Generate investment memo"""
    combined_data = {
        "startup_data": data,
        "risk_analysis": risk_analysis
    }
    context = json.dumps(combined_data, indent=2)
    return call_gemini(DEAL_NOTE_PROMPT, context)
