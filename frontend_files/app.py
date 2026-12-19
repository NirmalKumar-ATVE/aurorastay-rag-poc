"""AuroraStay Policy Assistant – Streamlit front end for hotel staff."""
import os

import requests
import streamlit as st

DEFAULT_BACKEND = os.getenv("BACKEND_URL", "http://localhost:5000")
SAMPLE_QUESTIONS = [
    "What time can I check in at ASH-CHI Loop, and when do I need to be out?",
    "A guest smoked in a non-smoking room. What can we charge?",
    "I have a service dog at ASH-BOS Harbor. Do I pay the pet fee?",
    "The pending hold on my card is larger than the final bill. When do I get the difference back?",
]

st.set_page_config(page_title="AuroraStay Policy Assistant", page_icon="🏨", layout="wide")
st.title("🏨 AuroraStay Policy Assistant")
st.caption("Internal proof of concept. Answers are generated only from AuroraStay policy documents. "
           "Always confirm property-specific details in the live property profile before quoting a guest.")

with st.sidebar:
    st.header("Settings")
    backend_url = st.text_input("Backend URL", DEFAULT_BACKEND).rstrip("/")
    top_k = st.slider("Source excerpts to retrieve", min_value=3, max_value=8, value=5)
    st.markdown("**Try a sample question**")
    for q in SAMPLE_QUESTIONS:
        if st.button(q, width="stretch"):
            st.session_state["question"] = q

if "history" not in st.session_state:
    st.session_state["history"] = []

question = st.text_area("Guest question", key="question", height=90,
                        placeholder="e.g. Can a guest on an Advance Purchase rate get a refund?")

if st.button("Get answer", type="primary") and question.strip():
    with st.spinner("Searching the policy documents and drafting an answer…"):
        try:
            resp = requests.post(f"{backend_url}/v1/answer", json={"question": question, "k": top_k}, timeout=900)
            resp.raise_for_status()
            st.session_state["history"].insert(0, resp.json())
        except requests.RequestException as e:
            st.error(f"Could not reach the backend at {backend_url}: {e}")

for i, result in enumerate(st.session_state["history"]):
    st.divider()
    st.markdown(f"**Q:** {result['question']}")
    st.success(result["answer"])
    st.caption(f"Answered in {result.get('latency_s', '?')} s")
    st.markdown("**Supporting sources**")
    for j, src in enumerate(result.get("sources", []), 1):
        with st.expander(f"{j}. {src['title']} – page {src['page']}", expanded=(i == 0 and j == 1)):
            st.text(src["content"])
