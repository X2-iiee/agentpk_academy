import streamlit as st
import plotly.express as px
from dotenv import load_dotenv
from data import POPULAR_INSTITUTES_DATA, get_institutes_df, find_popular_institute
from agent import get_groq_client, stream_institute_response, DEFAULT_MODEL

load_dotenv()

st.set_page_config(
    page_title="Pakistan Popular Institutes AI Dashboard",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom Dashboard CSS
st.markdown(
    """
    <style>
    .metric-card {
        background-color: #f8f9fa;
        border-left: 5px solid #0f766e;
        padding: 15px 18px;
        border-radius: 8px;
        box-shadow: 0 2px 6px rgba(0,0,0,0.06);
        margin-bottom: 12px;
    }
    .metric-title {
        font-size: 0.85rem;
        color: #4b5563;
        margin-bottom: 4px;
    }
    .metric-value {
        font-size: 1.5rem;
        font-weight: 700;
        color: #111827;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

df = get_institutes_df()

AVAILABLE_MODELS = [
    "openai/gpt-oss-120b",
    "llama-3.3-70b-versatile",
]

# Session State
if "messages" not in st.session_state:
    st.session_state.messages = []
if "active_institute" not in st.session_state:
    st.session_state.active_institute = None

# Sidebar
with st.sidebar:
    st.title("🎓 Control Panel")
    selected_model = st.selectbox("Groq Model", AVAILABLE_MODELS, index=0)

    st.markdown("---")
    st.subheader("Popular Institutes")
    options = ["Select an institute..."] + [inst["name"] for inst in POPULAR_INSTITUTES_DATA]
    selected_dropdown = st.selectbox("Choose from Popular List:", options, index=0)

    st.markdown("---")
    st.subheader("Filter Dashboard")
    sector_filter = st.multiselect(
        "Sector",
        options=sorted(df["sector"].unique()),
        default=sorted(df["sector"].unique()),
    )

    if st.button("Reset Chat", use_container_width=True):
        st.session_state.messages = []
        st.session_state.active_institute = None
        st.rerun()

filtered_df = df[df["sector"].isin(sector_filter)]

# Header
st.title("🇵🇰 Pakistan Popular Academic Institutes — AI Dashboard")
st.caption("Strict Popular-List Mode • Detailed faculty, departments, admissions & analytics powered by Groq")

# Tabs for Interactive Dashboard Experience
tab_dash, tab_explorer, tab_ai = st.tabs(
    ["📊 Analytics Dashboard", "🏫 Popular Institutes Directory", "🤖 AI Academic Counselor"]
)

# ---------------- TAB 1: ANALYTICS DASHBOARD ----------------
with tab_dash:
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(
            f'<div class="metric-card"><div class="metric-title">Popular Institutes</div>'
            f'<div class="metric-value">{len(filtered_df)}</div></div>',
            unsafe_allow_html=True,
        )
    with c2:
        avg_fee = int(filtered_df["approx_semester_fee_pkr"].mean()) if not filtered_df.empty else 0
        st.markdown(
            f'<div class="metric-card"><div class="metric-title">Avg. Semester Fee (PKR)</div>'
            f'<div class="metric-value">{avg_fee:,}</div></div>',
            unsafe_allow_html=True,
        )
    with c3:
        pub_count = int((filtered_df["sector"].str.contains("Public")).sum())
        st.markdown(
            f'<div class="metric-card"><div class="metric-title">Public / Affiliated</div>'
            f'<div class="metric-value">{pub_count}</div></div>',
            unsafe_allow_html=True,
        )
    with c4:
        priv_count = int((filtered_df["sector"] == "Private").sum())
        st.markdown(
            f'<div class="metric-card"><div class="metric-title">Private Sector</div>'
            f'<div class="metric-value">{priv_count}</div></div>',
            unsafe_allow_html=True,
        )

    col_chart1, col_chart2 = st.columns([3, 2])
    with col_chart1:
        fig_fee = px.bar(
            filtered_df.sort_values("approx_semester_fee_pkr", ascending=True),
            x="approx_semester_fee_pkr",
            y="short",
            color="sector",
            orientation="h",
            title="Approximate Semester Fee Comparison (PKR)",
            labels={"approx_semester_fee_pkr": "Approx. Fee / Semester (PKR)", "short": "Institute"},
        )
        fig_fee.update_layout(height=420, margin=dict(l=10, r=10, t=40, b=10))
        st.plotly_chart(fig_fee, use_container_width=True)

    with col_chart2:
        fig_sector = px.pie(
            filtered_df,
            names="sector",
            title="Sector Distribution",
            hole=0.45,
        )
        fig_sector.update_layout(height=420, margin=dict(l=10, r=10, t=40, b=10))
        st.plotly_chart(fig_sector, use_container_width=True)

# ---------------- TAB 2: DIRECTORY ----------------
with tab_explorer:
    st.subheader("Complete Popular Institutes List")
    st.dataframe(
        filtered_df[
            ["short", "name", "city", "sector", "entry_test", "est_year", "approx_semester_fee_pkr", "website"]
        ].rename(
            columns={
                "short": "Code",
                "name": "Institute Name",
                "city": "City / Campus",
                "sector": "Sector",
                "entry_test": "Entry Test",
                "est_year": "Founded",
                "approx_semester_fee_pkr": "Approx. Fee / Sem (PKR)",
                "website": "Official Portal",
            }
        ),
        use_container_width=True,
        hide_index=True,
    )

# ---------------- TAB 3: AI ACADEMIC COUNSELOR ----------------
with tab_ai:
    col_in, col_btn = st.columns([4, 1])
    with col_in:
        default_val = "" if selected_dropdown == "Select an institute..." else selected_dropdown
        institute_query = st.text_input(
            "Enter an institute from the Popular List (or test any outside institute):",
            value=default_val,
            placeholder="e.g., SSUET, IIEE-PCSIR, NUST, NED...",
        )
    with col_btn:
        st.write("")
        st.write("")
        ask_guide_btn = st.button("Load Full Guide", type="primary", use_container_width=True)

    if ask_guide_btn and institute_query.strip():
        matched = find_popular_institute(institute_query)
        if not matched:
            st.session_state.active_institute = None
            st.session_state.messages = []
            st.warning("Not in popular list.")
        else:
            st.session_state.active_institute = matched
            st.session_state.messages = [
                {
                    "role": "user",
                    "content": (
                        f"Provide a complete, detailed academic guide for **{matched['name']}** ({matched['website']}). "
                        "Include: (1) Overview & Recognition, (2) All Major Faculties, Schools & Departments, "
                        "(3) Degree Programs & Specializations, (4) Admissions & Entry Tests, "
                        "(5) Fee Structure & Scholarships, and (6) Campus Life, Labs & Facilities."
                    ),
                }
            ]
            try:
                client = get_groq_client()
                with st.chat_message("assistant"):
                    resp = st.write_stream(
                        stream_institute_response(client, st.session_state.messages, model=selected_model)
                    )
                st.session_state.messages.append({"role": "assistant", "content": resp})
            except Exception as e:
                st.error(f"Error: {e}")

    # Display Chat History
    for msg in st.session_state.messages:
        if msg["role"] == "assistant" and not (ask_guide_btn and institute_query.strip()):
            with st.chat_message("assistant"):
                st.markdown(msg["content"])
        elif msg["role"] == "user" and st.session_state.messages and msg != st.session_state.messages[0]:
            with st.chat_message("user"):
                st.markdown(msg["content"])

    # Follow-up Specific Question Input
    if st.session_state.active_institute:
        follow_up = st.chat_input(
            f"Ask a specific question about {st.session_state.active_institute['short']} (e.g., faculty names, departments, labs, merit formula)..."
        )
        if follow_up:
            st.session_state.messages.append({"role": "user", "content": follow_up})
            with st.chat_message("user"):
                st.markdown(follow_up)
            try:
                client = get_groq_client()
                with st.chat_message("assistant"):
                    resp = st.write_stream(
                        stream_institute_response(client, st.session_state.messages, model=selected_model)
                    )
                st.session_state.messages.append({"role": "assistant", "content": resp})
            except Exception as e:
                st.error(f"Error: {e}")
