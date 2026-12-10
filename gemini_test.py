import streamlit as st
from google import genai

st.title("StockWise AI - Gemini Connection Test")

if st.button("Test Gemini Connection"):
    try:
        api_key = st.secrets["GEMINI_API_KEY"]

        client = genai.Client(api_key=api_key)

        response = client.models.generate_content(
           model="gemini-3.5-flash",
            contents="Hello! Introduce yourself as StockWise AI in two sentences."
        )

        st.success("Gemini connected successfully!")
        st.write(response.text)

        client.close()

    except Exception as e:
        st.error("Gemini connection failed.")
        st.code(str(e))