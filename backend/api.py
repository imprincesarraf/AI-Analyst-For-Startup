import os
import requests
import streamlit as st
from dotenv import load_dotenv

# Load variables from .env file
load_dotenv()

GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent"

# Use secrets if available, fallback to env
GEMINI_API_KEY = st.secrets.get("GEMINI_API_KEY") or os.getenv("GEMINI_API_KEY")

# GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "API KEY")


GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent"

EXTRACTION_PROMPT = """You are an expert startup analyst. Extract key information from the following startup document and return a JSON structure with:
{
  "company_name": "string",
  "founders": ["list of founder names"],
  "market_size": "string with numbers if available",
  "revenue_model": "string",
  "current_revenue": "string with numbers if available", 
  "burn_rate": "string with numbers if available",
  "funding_raised": "string with numbers if available",
  "team_size": "number if available",
  "product_description": "brief description",
  "traction_metrics": "key metrics mentioned",
  "market_segment": "target market"
}
Only extract information that is explicitly mentioned. Use "Not mentioned" for missing fields."""

RISK_ANALYSIS_PROMPT = """Analyze the following startup data for potential red flags and risks. Return a JSON with:
{
  "risk_score": "number from 1-10 (10 being highest risk)",
  "red_flags": ["list of specific concerns"],
  "strengths": ["list of positive indicators"],
  "overall_assessment": "brief summary"
}"""

DEAL_NOTE_PROMPT = """Generate a concise investment memo based on the startup data. Include:
- Executive Summary (2-3 sentences)
- Key Strengths 
- Main Concerns
- Investment Recommendation (Pass/Consider/Recommend)
- Key Metrics Summary
Keep it professional and actionable for investors."""

def call_gemini(prompt: str, context: str = "") -> str:
    """Call Gemini API"""
    try:
        if GEMINI_API_KEY == "API KEY":
            st.error("Please replace 'API KEY' with your actual Gemini API key in backend/api.py.")
            return ""

        headers = {
            'Content-Type': 'application/json',
            'X-goog-api-key': GEMINI_API_KEY
        }

        payload = {
            "contents": [
                {
                    "parts": [
                        {
                            "text": f"{prompt}\n\n## Input: {context}"
                        }
                    ]
                }
            ],
            "generationConfig": {
                "temperature": 0.7,
                "maxOutputTokens": 2048,
            }
        }

        response = requests.post(GEMINI_API_URL, headers=headers, json=payload, timeout=120)
        response.raise_for_status()

        result = response.json()
        if 'candidates' in result and result['candidates']:
            return result['candidates'][0]['content']['parts'][0]['text']
        else:
            st.error("No response from Gemini API.")
            return ""

    except Exception as e:
        st.error(f"Error calling Gemini API: {str(e)}")
        return ""
