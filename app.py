import streamlit as st
from dotenv import load_dotenv
from agent import get_groq_client, stream_institute_response, DEFAULT_MODEL

load_dotenv()

st.set_page_config(
    page_title="Pakistan Academic Institute AI Guide",
    page_icon="🎓",
    layout="wide",
)

# Updated Popular Pakistani Institutes List
POPULAR_INSTITUTES = [
    "Select an institute...",
    "NUST (National University of Sciences & Technology)",
    "LUMS (Lahore University of Management Sciences)",
    "FAST-NUCES",
    "IBA Karachi",
    "UET Lahore",
    "NED University of Engineering & Technology",
    "Sir Syed University of Engineering & Technology (SSUET)",
    "Institute of Industrial Electronics Engineering (IIEE-PCSIR)",
    "COMSATS University Islamabad",
    "Aga Khan University (AKU)",
    "GIKI (Ghulam Ishaq Khan Institute)",
    "Quaid-i-Azam University (QAU)",
    "University of the Punjab",
    "University of Karachi (KU)",
]

AVAILABLE_MODELS = [
    "openai/gpt-oss-120b",
    "llama-3.3-70b-versatile",
]

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []
if "current_institute" not in st.session_state:
    st.session_state.current_institute = ""

# Sidebar
with st.sidebar:
    st.title("🎓 Settings & Quick Select")

    selected_model = st.selectbox(
        "Groq Model",
        AVAILABLE_MODELS,
        index=0,
    )

    st.markdown("---")
    st.subheader("Popular Institutes")
    quick_select = st.selectbox(
        "Choose an institute:",
        POPULAR_INSTITUTES,
        index=0,
    )

    city_filter = st.text_input(
        "Optional Campus / City Filter",
        placeholder="e.g., Karachi, Lahore, Islamabad",
    )

    if st.button("Clear Conversation", use_container_width=True):
        st.session_state.messages = []
        st.session_state.current_institute = ""
        st.rerun()

# Main Header
st.title("🇵🇰 Pakistan Academic Institute AI Guide")
st.caption("Powered by Groq API • Get structured guidance on admissions, programs, fees, scholarships, and campus life.")

# Input Section
col1, col2 = st.columns([4, 1])
with col1:
    default_input = "" if quick_select == "Select an institute..." else quick_select
    institute_input = st.text_input(
        "Enter any academic institute in Pakistan:",
        value=default_input,
        placeholder="e.g., SSUET, IIEE, NUST, FAST-NUCES...",
    )
with col2:
    st.write("")
    st.write("")
    search_btn = st.button("Get Institute Guide", type="primary", use_container_width=True)

# Handle Initial Search
if search_btn and institute_input.strip():
    target_institute = institute_input.strip()
    if city_filter.strip():
        target_institute = f"{target_institute} ({city_filter.strip()} campus)"

    st.session_state.current_institute = target_institute
    st.session_state.messages = [
        {
            "role": "user",
            "content": (
                f"Provide a complete, structured academic guide for: {target_institute}. "
                "Cover Overview & Recognition, Academic Programs, Admissions & Entry Tests, "
                "Fee Structure & Scholarships, Campus Life & Facilities, and Official Portal & Disclaimer."
            ),
        }
    ]

    try:
        client = get_groq_client()
        with st.chat_message("assistant"):
            response_text = st.write_stream(
                stream_institute_response(client, st.session_state.messages, model=selected_model)
            )
        st.session_state.messages.append({"role": "assistant", "content": response_text})
    except Exception as e:
        st.error(f"Error generating response: {e}")

# Render Existing Chat History
for msg in st.session_state.messages:
    if msg["role"] == "assistant" and not (search_btn and institute_input.strip()):
        with st.chat_message("assistant"):
            st.markdown(msg["content"])
    elif msg["role"] == "user" and msg != st.session_state.messages[0]:
        with st.chat_message("user"):
            st.markdown(msg["content"])

# Follow-up Chat Input
if st.session_state.current_institute:
    follow_up = st.chat_input(
        f"Ask a follow-up question about {st.session_state.current_institute}..."
    )
    if follow_up:
        st.session_state.messages.append({"role": "user", "content": follow_up})
        with st.chat_message("user"):
            st.markdown(follow_up)

        try:
            client = get_groq_client()
            with st.chat_message("assistant"):
                response_text = st.write_stream(
                    stream_institute_response(client, st.session_state.messages, model=selected_model)
                )
            st.session_state.messages.append({"role": "assistant", "content": response_text})
        except Exception as e:
            st.error(f"Error generating response: {e}")
