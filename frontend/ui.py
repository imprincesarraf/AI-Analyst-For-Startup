import streamlit as st
from backend.extraction import extract_text_from_file
from backend.processing import extract_startup_data, analyze_risks, generate_deal_note
import json
import requests
def main():
    st.set_page_config(page_title="Perceptrons Startup Assistant", layout="wide")
    
    # Header
    st.title("Perceptrons Startup Assistant")
    st.markdown("Automate startup evaluation with AI-driven insights.")
    
    # Sidebar
    st.sidebar.header("Platform Overview")
    st.sidebar.markdown("""
    **Key Features:**
    - Multi-format document processing (PDF, TXT)
    - AI-driven data extraction
    - Risk detection and analysis
    - Automated investment memos
    - Citation-backed insights
    """)
    
    # API connection test moved here for immediate feedback
    from backend.api import GEMINI_API_URL, GEMINI_API_KEY
    try:
        test_response = st.experimental_singleton(lambda: None)()  # Dummy for caching
    
        test_response = st.experimental_memo(lambda: requests.post(
            GEMINI_API_URL,
            headers={
                'Content-Type': 'application/json',
                'X-goog-api-key': GEMINI_API_KEY
            },
            json={
                "contents": [{"parts": [{"text": "Hello"}]}]
            },
            timeout=600
        ))()
        
        if test_response.status_code == 200:
            st.sidebar.success("Gemini API Connected")
        else:
            st.sidebar.error(f"API Error: {test_response.status_code}")
    except Exception:
        pass    
    # Main interface layout
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.header("Document Upload")
        uploaded_files = st.file_uploader(
            "Upload startup documents (PDF or Text files)",
            type=['pdf', 'txt'],
            accept_multiple_files=True
        )
        
        if uploaded_files:
            st.success(f"Uploaded {len(uploaded_files)} document(s)")
            
            if st.button("Analyze Startup"):
                all_text = ""
                with st.spinner("Extracting text from documents..."):
                    for file in uploaded_files:
                        text = extract_text_from_file(file)
                        all_text += f"\n\n--- {file.name} ---\n{text}"
                
                if all_text.strip():
                    with st.spinner("Extracting startup data..."):
                        extracted_data = extract_startup_data(all_text)
                    
                    with st.spinner("Analyzing risks..."):
                        risk_analysis = analyze_risks(extracted_data)
                    
                    with st.spinner("Generating investment memo..."):
                        deal_note = generate_deal_note(extracted_data, risk_analysis)
                    
                    # Store in session state
                    st.session_state.extracted_data = extracted_data
                    st.session_state.risk_analysis = risk_analysis
                    st.session_state.deal_note = deal_note
    
    with col2:
        st.header("Analysis Results")
        
        if 'extracted_data' in st.session_state:
            data = st.session_state.extracted_data
            
            # Company Overview
            st.subheader("Company Overview")
            if 'company_name' in data:
                st.metric("Company", data.get('company_name', 'N/A'))
            
            col_a, col_b = st.columns(2)
            with col_a:
                st.metric("Team Size", data.get('team_size', 'N/A'))
                st.metric("Current Revenue", data.get('current_revenue', 'N/A'))
            with col_b:
                st.metric("Funding Raised", data.get('funding_raised', 'N/A'))
                st.metric("Market Size", data.get('market_size', 'N/A'))
            
            # Risk Analysis
            st.subheader("Risk Analysis")
            if 'risk_analysis' in st.session_state:
                risk = st.session_state.risk_analysis
                
                if 'risk_score' in risk:
                    risk_score = risk.get('risk_score', 5)
                    if isinstance(risk_score, str):
                        try:
                            risk_score = float(risk_score)
                        except:
                            risk_score = 5
                    
                    st.metric("Risk Score", f"{risk_score}/10")
                    
                    if risk_score <= 3:
                        st.success("Low Risk")
                    elif risk_score <= 6:
                        st.warning("Medium Risk")
                    else:
                        st.error("High Risk")
                
                if 'red_flags' in risk and risk['red_flags']:
                    st.markdown("Red Flags:")
                    for flag in risk['red_flags']:
                        st.markdown(f"- {flag}")
                
                if 'strengths' in risk and risk['strengths']:
                    st.markdown("Strengths:")
                    for strength in risk['strengths']:
                        st.markdown(f"- {strength}")
            
            # Deal Note
            st.subheader("Investment Memo")
            if 'deal_note' in st.session_state:
                st.markdown(st.session_state.deal_note)
            
            # Raw Data (Expandable)
            with st.expander("View Raw Extracted Data"):
                st.json(st.session_state.extracted_data)
        
        else:
            st.info("Upload documents and click 'Analyze Startup' to see results.")
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: gray; font-size: small;'>
    Built with Gemini 2.0 Flash • Streamlit • AI-Powered Analysis
    </div>
    """, unsafe_allow_html=True)
