#python -m streamlit run core/app.py
# working till onlyone video and there is no previous session stored. 

import streamlit as st
import tempfile
import os

import sys
from pathlib import Path

# Get the project root
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Add root directory to Python path
sys.path.insert(0, str(PROJECT_ROOT))

from utils.main import run_pipeline
from core.rag_engine import ask_question

from dotenv import load_dotenv
load_dotenv()


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="VIDIQ AI | Video Intelligence",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================
# CUSTOM CSS
# ==========================================

st.markdown("""
<style>

.stApp {
    background-color: #0E1117;
    color: #FAFAFA;
}

[data-testid="stSidebar"] {
    background-color: #151A23;
}

.main-title {
    font-size: 38px;
    font-weight: 800;
    color: #FFFFFF;
    margin-bottom: 5px;
}

.subtitle {
    color: #9CA3AF;
    font-size: 16px;
    margin-bottom: 25px;
}

.section-title {
    font-size: 22px;
    font-weight: 700;
    margin-top: 15px;
    margin-bottom: 15px;
}

div[data-testid="stMetric"] {
    background-color: #1B2330;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #303B4D;
}

.stButton > button {
    border-radius: 10px;
    height: 45px;
    font-weight: 600;
}

div[data-testid="stChatMessage"] {
    border-radius: 12px;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# SESSION STATE
# ==========================================

if "result" not in st.session_state:
    st.session_state.result = None

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []


# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.title("🧠 VIDIQ AI")

    st.caption("Video & Meeting Intelligence")

    st.divider()

    st.subheader("Navigation")

    page = st.radio(
        "Choose a section",
        [
            "🏠 Dashboard",
            "📝 Transcript",
            "✨ AI Insights",
            "💬 Chat with Video"
        ],
        label_visibility="collapsed"
    )

    st.divider()

    st.caption("POWERED BY")

    st.markdown("""
    - Whisper
    - LangChain
    - Vector Database
    - Large Language Models
    """)

    st.divider()

    if st.button("🗑️ Clear Current Session",
                 use_container_width=True):

        st.session_state.result = None
        st.session_state.chat_history = []

        st.rerun()


# ==========================================
# HEADER
# ==========================================

st.markdown(
    '<div class="main-title">Video Intelligence Assistant</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Convert videos and audio into searchable knowledge.'
    '</div>',
    unsafe_allow_html=True
)


# ==========================================
# DASHBOARD
# ==========================================

if page == "🏠 Dashboard":

    st.subheader("🚀 Start New Analysis")

    with st.container(border=True):

        input_method = st.radio(
            "Choose your input source",
            ["YouTube URL", "Upload Audio / Video"],
            horizontal=True
        )

        source = None
        uploaded_file = None

        if input_method == "YouTube URL":

            source = st.text_input(
                "YouTube URL",
                placeholder="https://www.youtube.com/watch?v=..."
            )

        else:

            uploaded_file = st.file_uploader(
                "Upload your file",
                type=[
                    "mp4", "mkv", "mov",
                    "mp3", "wav", "m4a",
                    "webm", "ogg"
                ]
            )

        language = st.selectbox(
            "Transcription Language",
            ["english", "hinglish"]
        )

        st.write("")

        process_button = st.button(
            "⚡ Analyze Content",
            type="primary",
            use_container_width=True
        )

        if process_button:

            if input_method == "YouTube URL" and not source:
                st.warning("Please enter a YouTube URL.")

            elif input_method == "Upload Audio / Video" and uploaded_file is None:
                st.warning("Please upload a file.")

            else:

                temp_path = None

                try:

                    if input_method == "Upload Audio / Video":

                        suffix = os.path.splitext(
                            uploaded_file.name
                        )[1]

                        with tempfile.NamedTemporaryFile(
                            delete=False,
                            suffix=suffix
                        ) as temp_file:

                            temp_file.write(
                                uploaded_file.getbuffer()
                            )

                            temp_path = temp_file.name

                        source = temp_path

                    with st.spinner(
                        "Processing content... This may take a while."
                    ):

                        result = run_pipeline(
                            source,
                            language
                        )

                    st.session_state.result = result
                    st.session_state.chat_history = []

                    st.success("Analysis completed successfully!")

                    st.balloons()

                except Exception as e:

                    st.error(f"Processing failed: {str(e)}")

                finally:

                    if temp_path and os.path.exists(temp_path):
                        os.remove(temp_path)

    # --------------------------------------
    # RESULTS OVERVIEW
    # --------------------------------------

    result = st.session_state.result

    if result:

        st.divider()

        st.subheader("📊 Analysis Overview")

        st.markdown(f"### {result['title']}")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Transcript", "Available")

        with col2:
            st.metric("Summary", "Generated")

        with col3:
            st.metric("RAG Chat", "Ready")

        st.divider()

        st.subheader("✨ AI Summary")

        st.write(result["summary"])

        st.info(
            "Your content has been processed. "
            "Explore the other sections using the sidebar."
        )


# ==========================================
# TRANSCRIPT PAGE
# ==========================================

elif page == "📝 Transcript":

    result = st.session_state.result

    if result is None:

        st.info("Process a video first to view its transcript.")

    else:

        st.subheader("📄 Full Transcript")

        transcript = result["transcript"]

        st.text_area(
            "Transcription",
            value=transcript,
            height=450,
            disabled=True
        )

        st.download_button(
            "⬇️ Download Transcript",
            data=transcript,
            file_name="transcript.txt",
            mime="text/plain",
            use_container_width=True
        )


# ==========================================
# AI INSIGHTS PAGE
# ==========================================

elif page == "✨ AI Insights":

    result = st.session_state.result

    if result is None:

        st.info("Process a video first to view AI insights.")

    else:

        st.subheader("✨ AI Generated Insights")

        # SUMMARY

        with st.container(border=True):

            st.subheader("📋 Summary")

            st.write(result["summary"])

        # ACTION ITEMS

        with st.container(border=True):

            st.subheader("✅ Action Items")

            st.write(result["action_items"])

        # KEY DECISIONS

        with st.container(border=True):

            st.subheader("🔑 Key Decisions")

            st.write(result["key_decisions"])

        # OPEN QUESTIONS

        with st.container(border=True):

            st.subheader("❓ Open Questions")

            st.write(result["open_questions"])

        # DOWNLOAD SUMMARY

        report = f"""
TITLE:
{result['title']}

SUMMARY:
{result['summary']}

ACTION ITEMS:
{result['action_items']}

KEY DECISIONS:
{result['key_decisions']}

OPEN QUESTIONS:
{result['open_questions']}
"""

        st.download_button(
            "⬇️ Download AI Report",
            data=report,
            file_name="AI_Report.txt",
            mime="text/plain",
            use_container_width=True
        )


# ==========================================
# RAG CHAT PAGE
# ==========================================

elif page == "💬 Chat with Video":

    result = st.session_state.result

    st.subheader("💬 Chat with Your Content")

    if result is None:

        st.info("Process a video first to activate RAG chat.")

    else:

        st.caption(
            "Ask questions about your video, meeting or transcript."
        )

        # DISPLAY CHAT HISTORY

        for message in st.session_state.chat_history:

            with st.chat_message(message["role"]):

                st.markdown(message["content"])

        # USER INPUT

        question = st.chat_input(
            "Ask something about your video..."
        )

        if question:

            # DISPLAY USER QUESTION

            st.session_state.chat_history.append({
                "role": "user",
                "content": question
            })

            with st.chat_message("user"):
                st.markdown(question)

            # GENERATE ANSWER

            with st.chat_message("assistant"):

                with st.spinner("Thinking..."):

                    try:

                        answer = ask_question(
                            result["rag_chain"],
                            question
                        )

                        st.markdown(answer)

                        st.session_state.chat_history.append({
                            "role": "assistant",
                            "content": answer
                        })

                    except Exception as e:

                        st.error(f"Error: {str(e)}")


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "VIDIQ AI | Intelligent Video & Meeting Assistant"
)