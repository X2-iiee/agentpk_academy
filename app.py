import streamlit as st
from agent import AcademicGuideAgent, MissingAPIKeyError, RateLimitError, AgentConnectionError, AgentError

st.set_page_config(
    page_title="Pakistan Academic Guide AI",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

POPULAR_INSTITUTES = [
    "LUMS", "NUST", "FAST-NUCES", "IBA Karachi", "UET Lahore",
    "COMSATS University", "Aga Khan University", "University of Karachi",
    "Punjab University", "GIKI", "Bahria University", "Air University",
    "NED University", "Quaid-i-Azam University", "University of Lahore",
]

st.markdown("""
<style>
    .block-container {padding-top: 2rem; padding-bottom: 3rem; max-width: 1150px;}
    .hero {padding: 1.5rem 1.7rem; border-radius: 18px;
           background: linear-gradient(120deg,#102a43,#176b87); color: white; margin-bottom: 1.2rem;}
    .hero h1 {color:white; margin:0 0 .35rem 0;}
    .hero p {color:#e4f4fb; margin:0;}
    div[data-testid="stChatMessage"] {border-radius: 14px;}
    .small-note {font-size:.88rem; color: #64748b;}
</style>
<div class="hero">
  <h1>🎓 Pakistan Academic Guide AI</h1>
  <p>Your AI-powered starting point for exploring universities and academic institutes across Pakistan.</p>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.title("⚙️ Settings")
    model = st.selectbox(
        "Groq model",
        ["openai/gpt-oss-120b", "llama-3.3-70b-versatile"],
        index=0,
        help="GPT-OSS 120B is selected by default. Choose the Llama model if preferred.",
    )
    st.caption("The selected model is used for the report and all follow-up questions.")
    st.divider()
    st.subheader("Popular institutes")
    quick_choice = st.selectbox("Choose an institute", [""] + POPULAR_INSTITUTES)
    if st.button("Use selected institute", use_container_width=True, disabled=not quick_choice):
        st.session_state.institute_input = quick_choice
        st.session_state.pending_institute = quick_choice
    st.divider()
    st.caption("Information is AI-generated. Always verify admission, fee and recognition details with official sources.")

def get_api_key():
    try:
        key = st.secrets.get("GROQ_API_KEY", "")
    except Exception:
        key = ""
    if not key:
        try:
            from dotenv import load_dotenv
            import os
            load_dotenv()
            key = os.getenv("GROQ_API_KEY", "")
        except Exception:
            key = ""
    return key

api_key = get_api_key()
if not api_key:
    st.warning(
        "Groq API key not found. For local use, create a `.env` file using `.env.example`. "
        "On Streamlit Community Cloud, add `GROQ_API_KEY` under App → Settings → Secrets."
    )

if "messages" not in st.session_state:
    st.session_state.messages = []
if "active_institute" not in st.session_state:
    st.session_state.active_institute = ""
if "institute_input" not in st.session_state:
    st.session_state.institute_input = ""
if "pending_institute" not in st.session_state:
    st.session_state.pending_institute = ""

st.subheader("Explore an institute")
with st.form("institute_form", clear_on_submit=False):
    institute = st.text_input(
        "University, college or academy name",
        key="institute_input",
        placeholder="e.g. NUST, LUMS, FAST-NUCES, IBA Karachi...",
    )
    city = st.text_input("City or campus (optional)", placeholder="e.g. Islamabad, Lahore, Karachi")
    submitted = st.form_submit_button("Generate academic guide", type="primary", use_container_width=True)

# Quick-select button sets a pending value so it can be submitted through the same workflow.
if st.session_state.pending_institute:
    institute = st.session_state.pending_institute
    st.session_state.pending_institute = ""
    submitted = True
    city = ""

if submitted:
    institute = (institute or "").strip()
    if not institute:
        st.error("Please enter an institute name.")
    elif not api_key:
        st.error("Add your Groq API key before generating a guide.")
    else:
        st.session_state.active_institute = institute
        st.session_state.messages = []
        prompt = (
            f"Create a comprehensive academic guide for {institute}"
            + (f", focusing on the {city} campus/city" if city.strip() else "")
            + "."
        )
        st.session_state.messages.append({"role": "user", "content": prompt})
        st.session_state.generate_initial = True

if st.session_state.get("generate_initial", False):
    st.session_state.generate_initial = False
    agent = AcademicGuideAgent(api_key=api_key, model=model)
    with st.chat_message("assistant"):
        placeholder = st.empty()
        try:
            answer = ""
            for piece in agent.stream(st.session_state.messages):
                answer += piece
                placeholder.markdown(answer + "▌")
            placeholder.markdown(answer)
            st.session_state.messages.append({"role": "assistant", "content": answer})
        except RateLimitError as exc:
            placeholder.error(str(exc))
        except (AgentConnectionError, AgentError) as exc:
            placeholder.error(str(exc))
        except Exception as exc:
            placeholder.error(f"Unexpected error: {exc}")

if st.session_state.active_institute:
    st.divider()
    st.subheader(f"💬 Ask follow-up questions about {st.session_state.active_institute}")
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    if question := st.chat_input("Ask about admissions, eligibility, fees, merit, scholarships, hostels..."):
        if not api_key:
            st.error("Add your Groq API key to continue.")
        else:
            st.session_state.messages.append({"role": "user", "content": question})
            with st.chat_message("user"):
                st.markdown(question)
            with st.chat_message("assistant"):
                placeholder = st.empty()
                try:
                    agent = AcademicGuideAgent(api_key=api_key, model=model)
                    answer = ""
                    for piece in agent.stream(st.session_state.messages):
                        answer += piece
                        placeholder.markdown(answer + "▌")
                    placeholder.markdown(answer)
                    st.session_state.messages.append({"role": "assistant", "content": answer})
                except RateLimitError as exc:
                    placeholder.error(str(exc))
                except (AgentConnectionError, AgentError) as exc:
                    placeholder.error(str(exc))
                except Exception as exc:
                    placeholder.error(f"Unexpected error: {exc}")

st.markdown("""
<div class="small-note">
<strong>Important:</strong> This assistant does not have live access to institute websites or admission portals.
Treat generated details as guidance, not official confirmation. Fees, merit formulas, deadlines, tests,
program availability and recognition status can change. Confirm them directly with the relevant institute
and the Higher Education Commission (HEC), where applicable.
</div>
""", unsafe_allow_html=True)
