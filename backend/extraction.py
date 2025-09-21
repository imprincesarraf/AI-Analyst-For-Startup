import PyPDF2
import streamlit as st

def extract_text_from_file(file) -> str:
    """Extract text from uploaded file (PDF or TXT)"""
    try:
        file_extension = file.name.lower().split('.')[-1]

        if file_extension == 'pdf':
            pdf_reader = PyPDF2.PdfReader(file)
            text = ""
            for page in pdf_reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
            return text
        elif file_extension == 'txt':
            text = str(file.read(), "utf-8")
            return text
        else:
            st.error(f"Unsupported file type: {file_extension}")
            return ""
    except Exception as e:
        st.error(f"Error extracting text from {file.name}: {str(e)}")
        return ""
