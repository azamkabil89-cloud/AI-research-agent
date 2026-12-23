import os
import streamlit as st
from agent import run_research

st.set_page_config(
    page_title="AI Research Agent",
    page_icon="🔎",
    layout="wide",
)

st.title("🔎 AI Research Agent")
st.write(
    "Enter a topic. Your single AI research agent will search the web "
    "and prepare a structured report."
)

with st.sidebar:
    st.header("About")
    st.write("**Framework:** CrewAI")
    st.write("**Model:** openai/gpt-oss-120b via Groq")
    st.write("**Search:** DuckDuckGo")
    st.caption("Keep your Groq API key private. Add it in Streamlit Cloud Secrets.")

topic = st.text_area(
    "Research topic",
    placeholder="Example: The impact of artificial intelligence on education",
    height=120,
)

if "report" not in st.session_state:
    st.session_state.report = ""

if st.button("Generate research report", type="primary", use_container_width=True):
    if not topic.strip():
        st.warning("Please enter a research topic.")
    else:
        try:
            api_key = st.secrets.get("GROQ_API_KEY", os.getenv("GROQ_API_KEY", ""))
        except Exception:
            api_key = os.getenv("GROQ_API_KEY", "")

        if not api_key:
            st.error(
                "GROQ_API_KEY is missing. Add it under your app's "
                "Streamlit Cloud → Settings → Secrets."
            )
        else:
            try:
                with st.spinner("Researching the topic. This may take a few minutes..."):
                    st.session_state.report = run_research(topic.strip(), api_key)
            except Exception as exc:
                st.error(f"Research failed: {exc}")

if st.session_state.report:
    st.divider()
    st.subheader("Research report")
    st.markdown(st.session_state.report)
    st.download_button(
        "Download report (.md)",
        data=st.session_state.report,
        file_name="research_report.md",
        mime="text/markdown",
        use_container_width=True,
    )
