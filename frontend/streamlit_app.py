# frontend/streamlit_app.py
import streamlit as st
import requests

API_URL = st.secrets.get("api_url", "http://localhost:8000")

st.title("Doc Regenerator — Upload")

uploaded = st.file_uploader("Upload a scanned PDF or image", type=["pdf","png","jpg","jpeg"])
topic = st.text_input("New topic (what should the regenerated doc be about?)", value="An overview of modern AI systems")

if st.button("Upload and Start"):
    if uploaded is None:
        st.warning("Please upload a file first.")
    else:
        files = {"file": (uploaded.name, uploaded.getvalue())}
        resp = requests.post(f"{API_URL}/upload", files=files)
        if resp.ok:
            st.success("Job submitted")
            st.json(resp.json())
        else:
            st.error("Upload failed")
