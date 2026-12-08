import streamlit as st
import pandas as pd

from agent import (
    campus_agent,
    get_all_events,
    get_categories,
    filter_events,
    recommend_events,
)


# =========================================================
# 1. PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="CampusConnect AI",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)


# =========================================================
# 2. SESSION STATE
# =========================================================

if "preferences" not in st.session_state:
    st.session_state.preferences = []

if "shortlist" not in st.session_state:
    st.session_state.shortlist = []

if "messages" not in st.session_state:
    st.session_state.messages = []


# =========================================================
# 3. PREMIUM UI STYLING
# =========================================================

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    :root {
        --bg: #081120;
        --panel: #111f35;
        --panel-soft: #142641;
        --border: #263b59;
        --text: #edf4ff;
        --muted: #9aacc5;
        --blue: #4f8cff;
        --cyan: #48c6ef;
    }

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    .stApp {
        background:
            radial-gradient(circle at 85% 0%, rgba(41, 105, 190, .18), transparent 28%),
            radial-gradient(circle at 0% 35%, rgba(30, 64, 125, .16), transparent 30%),
            var(--bg);
        color: var(--text);
    }

    .block-container {
        max-width: 1420px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0d1a2d 0%, #0a1424 100%);
        border-right: 1px solid var(--border);
    }

    [data-testid="stSidebar"] > div:first-child {
        padding-top: 1.5rem;
    }

    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] label {
        color: var(--muted);
    }

    h1, h2, h3, h4 {
        color: var(--text) !important;
        letter-spacing: -0.025em;
    }

    p, li, label, .stMarkdown {
        color: #c9d6e8;
    }

    .brand {
        font-size: 1.45rem;
        font-weight: 800;
        letter-spacing: -0.04em;
        color: #f5f9ff;
        margin-bottom: .15rem;
    }

    .brand span {
        color: var(--blue);
    }

    .muted {
        color: var(--muted);
        font-size: .92rem;
    }

    .hero {
        padding: 2rem 2.1rem;
        border: 1px solid rgba(100, 150, 220, .28);
        border-radius: 22px;
        background:
            linear-gradient(115deg, rgba(30, 68, 125, .72), rgba(17, 34, 59, .92)),
            #12233c;
        box-shadow: 0 18px 55px rgba(0, 0, 0, .20);
        margin-bottom: 1.5rem;
    }

    .hero-kicker {
        color: #9dc5ff;
        text-transform: uppercase;
        letter-spacing: .13em;
        font-size: .72rem;
        font-weight: 700;
        margin-bottom: .7rem;
    }

    .hero-title {
        color: #ffffff;
        font-size: clamp(2rem, 4vw, 3rem);
        line-height: 1.12;
        font-weight: 800;
        letter-spacing: -.055em;
        margin: 0;
    }

    .hero-copy {
        color: #c4d5eb;
        font-size: 1rem;
        max-width: 650px;
        margin-top: .85rem;
        margin-bottom: 0;
        line-height: 1.7;
    }

    .section-label {
        color: #8ebaff;
        font-size: .75rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: .12em;
        margin-bottom: .4rem;
    }

    [data-testid="stMetric"] {
        background: linear-gradient(145deg, #142844, #101d31);
        border: 1px solid var(--border);
        border-radius: 17px;
        padding: 1.1rem 1.2rem;
        box-shadow: 0 10px 30px rgba(0, 0, 0, .12);
    }

    [data-testid="stMetricLabel"] {
        color: var(--muted) !important;
    }

    [data-testid="stMetricValue"] {
        color: #8dbaff !important;
        font-weight: 800;
    }

    .stButton > button {
        border: 1px solid rgba(105, 157, 255, .35);
        border-radius: 11px;
        color: white;
        font-weight: 600;
        background: linear-gradient(100deg, #2563d9, #397ff0);
        padding: .55rem 1rem;
        transition: all .2s ease;
    }

    .stButton > button:hover {
        border-color: #80b3ff;
        background: linear-gradient(100deg, #1e55bd, #286bd5);
        transform: translateY(-1px);
        color: white;
    }

    .stButton > button:focus {
        box-shadow: 0 0 0 .15rem rgba(79, 140, 255, .25);
    }

    [data-baseweb="select"] > div,
    [data-testid="stTextInput"] input,
    [data-testid="stChatInput"] textarea,
    [data-testid="stTextArea"] textarea {
        background: #142640 !important;
        color: #edf4ff !important;
        border-color: #344d70 !important;
        border-radius: 11px !important;
    }

    [data-testid="stChatMessage"] {
        background: rgba(19, 39, 65, .88);
        border: 1px solid #263e5e;
        border-radius: 16px;
        padding: .8rem 1rem;
        margin-bottom: .8rem;
    }

    [data-testid="stVerticalBlockBorderWrapper"] {
        background: rgba(17, 33, 55, .78);
        border: 1px solid var(--border);
        border-radius: 16px;
    }

    [data-testid="stDataFrame"] {
        border: 1px solid var(--border);
        border-radius: 12px;
        overflow: hidden;
    }

    [data-testid="stExpander"] {
        background: rgba(17, 33, 55, .75);
        border: 1px solid var(--border);
        border-radius: 13px;
    }

    hr {
        border-color: #263b59;
    }

    .event-tag {
        display: inline-block;
        background: rgba(79, 140, 255, .14);
        border: 1px solid rgba(105, 157, 255, .28);
        color: #a9cbff;
        padding: .22rem .6rem;
        border-radius: 999px;
        font-size: .75rem;
        font-weight: 600;
    }

    .sidebar-footer {
        color: #7186a3;
        font-size: .75rem;
        line-height: 1.6;
    }

    footer {
        visibility: hidden;
    }

    #MainMenu {
        visibility: hidden;
    }

    @media (max-width: 768px) {
        .block-container {
            padding-top: 1rem;
            padding-left: 1rem;
            padding-right: 1rem;
        }
        .hero {
            padding: 1.4rem;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# 4. SMALL HELPER FUNCTIONS
# =========================================================

def page_heading(kicker, title, description):
    st.markdown(
        f"""
        <div style="margin-bottom: 1.4rem;">
            <div class="section-label">{kicker}</div>
            <h1 style="margin:0; font-size:2.1rem;">{title}</h1>
            <p class="muted" style="margin-top:.45rem;">{description}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def get_event_value(event, key, fallback="Not specified"):
    value = event.get(key, fallback)
    if pd.isna(value):
        return fallback
    return str(value)


def add_to_shortlist(event_id):
    if event_id not in st.session_state.shortlist:
        st.session_state.shortlist.append(event_id)
        return True
    return False


def render_event_card(event, key_prefix="event"):
    event_id = event.get("event_id")
    name = get_event_value(event, "event_name", "Campus event")
    category = get_event_value(event, "category")
    date = get_event_value(event, "date")
    time = get_event_value(event, "time")
    venue = get_event_value(event, "venue")

    with st.container(border=True):
        st.markdown(f"### {name}")
        st.markdown(
            f'<span class="event-tag">{category}</span>',
            unsafe_allow_html=True,
        )
        st.write(f"📅 **Date:** {date}  ·  🕒 **Time:** {time}")
        st.write(f"📍 **Venue:** {venue}")

        if event_id is not None:
            if event_id in st.session_state.shortlist:
                st.button(
                    "✓ Saved to shortlist",
                    key=f"{key_prefix}_{event_id}",
                    disabled=True,
                    use_container_width=True,
                )
            elif st.button(
                "♡ Add to shortlist",
                key=f"{key_prefix}_{event_id}",
                use_container_width=True,
            ):
                add_to_shortlist(event_id)
                st.success("Event added to your shortlist.")
                st.rerun()


# =========================================================
# 5. SIDEBAR NAVIGATION
# =========================================================

with st.sidebar:
    st.markdown(
        """
        <div class="brand">Campus<span>Connect</span> AI</div>
        <div class="muted">Your intelligent campus companion</div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("---")
    st.markdown("##### WORKSPACE")

    pages = [
        "Home",
        "AI Assistant",
        "Explore Events",
        "Recommendations",
        "My Shortlist",
        "My Preferences",
        "FAQs",
    ]
    requested_page = st.session_state.pop("next_page", "Home")
    default_index = pages.index(requested_page) if requested_page in pages else 0

    page = st.radio(
        "Navigate",
        pages,
        index=default_index,
        label_visibility="collapsed",
    )

    st.markdown("---")
    st.markdown(
        f"""
        <div class="sidebar-footer">
            <b>CampusConnect AI</b><br>
            Agentic campus event assistant<br><br>
            ✦ Multi-source retrieval<br>
            ✦ Personalized discovery<br>
            ✦ Gemini-powered responses
        </div>
        """,
        unsafe_allow_html=True,
    )


# =========================================================
# 6. HOME DASHBOARD
# =========================================================

if page == "Home":
    all_events = get_all_events()
    all_events_df = pd.DataFrame(all_events)
    categories = get_categories()

    st.markdown(
        """
        <div class="hero">
            <div class="hero-kicker">Your campus, connected</div>
            <div class="hero-title">Discover what's happening<br>around your campus.</div>
            <p class="hero-copy">
                Explore events, get personalized recommendations and ask
                your AI campus assistant anything about student activities.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Total Events", len(all_events_df))

    with col2:
        st.metric("Event Categories", len(categories))

    with col3:
        st.metric("Saved Events", len(st.session_state.shortlist))

    st.markdown("<br>", unsafe_allow_html=True)
    page_heading(
        "CAMPUS DISCOVERY",
        "Upcoming campus events",
        "A quick look at the events available in your campus database.",
    )

    if all_events:
        preview_events = all_events[:6]
        columns = st.columns(2)
        for index, event in enumerate(preview_events):
            with columns[index % 2]:
                render_event_card(event, key_prefix="home_save")
    else:
        st.info("No events are currently available in the event database.")

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("### ✨ What would you like to do?")

    action1, action2, action3 = st.columns(3)
    with action1:
        st.markdown("**🤖 Ask the AI assistant**")
        st.caption("Get answers about events and campus participation.")
        if st.button("Open AI Assistant", key="home_chat", use_container_width=True):
            st.session_state["next_page"] = "AI Assistant"
            st.rerun()

    with action2:
        st.markdown("**🔎 Explore events**")
        st.caption("Browse events by category and save your favourites.")
        if st.button("Browse events", key="home_events", use_container_width=True):
            st.session_state["next_page"] = "Explore Events"
            st.rerun()

    with action3:
        st.markdown("**🎯 Get recommendations**")
        st.caption("Discover events that match your interests.")
        if st.button("View recommendations", key="home_recs", use_container_width=True):
            st.session_state["next_page"] = "Recommendations"
            st.rerun()


# =========================================================
# 7. AI ASSISTANT
# =========================================================

elif page == "AI Assistant":
    page_heading(
        "CAMPUS AI",
        "Your Campus Assistant",
        "Ask questions about campus events, registration, eligibility and participation.",
    )

    st.markdown(
        """
        <div class="hero" style="padding:1.2rem 1.5rem;">
            <div style="font-size:1.05rem; font-weight:700; color:#fff;">
                👋 Hi! I'm CampusConnect AI.
            </div>
            <p class="hero-copy" style="margin-top:.35rem;">
                I can search campus event data and retrieve answers from the
                campus FAQ knowledge base. What would you like to know?
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not st.session_state.messages:
        st.markdown("#### Try asking")
        suggestions = [
            "What events are available?",
            "How can I register for an event?",
            "Are participation certificates provided?",
            "Show me upcoming technical events.",
        ]

        suggestion_cols = st.columns(2)
        for index, suggestion in enumerate(suggestions):
            with suggestion_cols[index % 2]:
                if st.button(
                    suggestion,
                    key=f"suggestion_{index}",
                    use_container_width=True,
                ):
                    st.session_state.pending_question = suggestion
                    st.rerun()

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            if message.get("source"):
                st.caption(f"Knowledge source: {message['source']}")

    pending_question = st.session_state.pop("pending_question", None)
    question = st.chat_input("Ask CampusConnect AI anything...")

    if pending_question:
        question = pending_question

    if question:
        st.session_state.messages.append(
            {"role": "user", "content": question}
        )

        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):
            with st.spinner("Searching campus knowledge sources..."):
                try:
                    result = campus_agent(
                        question,
                        st.session_state.preferences,
                    )
                    answer = result.get(
                        "answer",
                        "I couldn't generate an answer. Please try again.",
                    )
                    source = result.get("source", "Campus knowledge base")
                except Exception as error:
                    answer = (
                        "Something went wrong while processing your question. "
                        "Please try again."
                    )
                    source = "Error"
                    st.error(f"Technical details: {error}")

                st.markdown(answer)
                st.caption(f"Knowledge source: {source}")

        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": answer,
                "source": source,
            }
        )
        st.rerun()

    if st.session_state.messages:
        if st.button("Clear conversation", key="clear_chat"):
            st.session_state.messages = []
            st.rerun()


# =========================================================
# 8. EXPLORE EVENTS
# =========================================================

elif page == "Explore Events":
    page_heading(
        "EVENT DIRECTORY",
        "Explore Campus Events",
        "Find events by category and save the ones you are interested in.",
    )

    categories = ["All"] + get_categories()
    selected_category = st.selectbox(
        "Filter by event category",
        categories,
    )

    if selected_category == "All":
        filtered_events = get_all_events()
    else:
        filtered_events = filter_events(category=selected_category)

    st.caption(f"{len(filtered_events)} event(s) found.")

    if filtered_events:
        for index in range(0, len(filtered_events), 2):
            columns = st.columns(2)
            for offset, column in enumerate(columns):
                event_index = index + offset
                if event_index < len(filtered_events):
                    with column:
                        render_event_card(
                            filtered_events[event_index],
                            key_prefix="explore_save",
                        )
    else:
        st.info("No events found for this category.")


# =========================================================
# 9. PERSONALIZED RECOMMENDATIONS
# =========================================================

elif page == "Recommendations":
    page_heading(
        "FOR YOU",
        "Personalized Recommendations",
        "Discover campus events based on the interests you have saved.",
    )

    if not st.session_state.preferences:
        st.warning(
            "You haven't selected your interests yet. "
            "Open My Preferences to choose your favourite categories."
        )
        if st.button("Choose my interests"):
            st.session_state["next_page"] = "My Preferences"
            st.rerun()
    else:
        st.markdown("**Your interests:** " + " · ".join(st.session_state.preferences))

        recommendations = recommend_events(st.session_state.preferences)

        if recommendations:
            st.caption(f"{len(recommendations)} matching event(s) found.")

            for index in range(0, len(recommendations), 2):
                columns = st.columns(2)
                for offset, column in enumerate(columns):
                    event_index = index + offset
                    if event_index < len(recommendations):
                        with column:
                            render_event_card(
                                recommendations[event_index],
                                key_prefix="recommend_save",
                            )
        else:
            st.info(
                "No matching events found. Try selecting more interests "
                "in My Preferences."
            )


# =========================================================
# 10. MY SHORTLIST
# =========================================================

elif page == "My Shortlist":
    page_heading(
        "YOUR SAVED EVENTS",
        "My Shortlist",
        "All the campus events you have saved in this session.",
    )

    all_events_df = pd.DataFrame(get_all_events())

    if not st.session_state.shortlist:
        st.info(
            "Your shortlist is empty. Explore campus events and save "
            "the ones you want to revisit."
        )
    elif all_events_df.empty or "event_id" not in all_events_df.columns:
        st.warning("The event database does not contain usable event IDs.")
    else:
        saved_events = all_events_df[
            all_events_df["event_id"].isin(st.session_state.shortlist)
        ]

        st.metric("Saved events", len(saved_events))

        for _, event in saved_events.iterrows():
            event_data = event.to_dict()
            event_id = event_data.get("event_id")

            with st.container(border=True):
                st.markdown(f"### {get_event_value(event_data, 'event_name')}")
                st.markdown(
                    f'<span class="event-tag">{get_event_value(event_data, "category")}</span>',
                    unsafe_allow_html=True,
                )
                st.write(
                    f"📅 **Date:** {get_event_value(event_data, 'date')}  ·  "
                    f"🕒 **Time:** {get_event_value(event_data, 'time')}"
                )
                st.write(f"📍 **Venue:** {get_event_value(event_data, 'venue')}")

                if st.button("Remove from shortlist", key=f"remove_{event_id}"):
                    st.session_state.shortlist.remove(event_id)
                    st.rerun()


# =========================================================
# 11. MY PREFERENCES
# =========================================================

elif page == "My Preferences":
    page_heading(
        "PERSONALIZATION",
        "My Preferences",
        "Choose the types of campus events you are most interested in.",
    )

    categories = get_categories()

    if categories:
        selected = st.multiselect(
            "Select your interests",
            categories,
            default=st.session_state.preferences,
            help="You can select more than one category.",
        )

        if st.button("Save preferences"):
            st.session_state.preferences = selected
            st.success("Your preferences have been saved.")
            st.rerun()
    else:
        st.info("No event categories are available yet.")

    st.markdown("### Your saved interests")
    if st.session_state.preferences:
        st.write(" · ".join(st.session_state.preferences))
    else:
        st.caption("No interests saved yet.")


# =========================================================
# 12. FREQUENTLY ASKED QUESTIONS
# =========================================================

elif page == "FAQs":
    page_heading(
        "HELP CENTRE",
        "Frequently Asked Questions",
        "Select a question to retrieve an answer from the campus FAQ knowledge base.",
    )

    questions = [
        "How can I register for an event?",
        "Are participation certificates provided?",
        "Can students from different departments participate?",
        "Are there registration fees?",
        "Can I participate in multiple events?",
        "Who organizes campus events?",
    ]

    for index, question in enumerate(questions):
        with st.expander(question):
            with st.spinner("Searching the campus FAQ..."):
                try:
                    result = campus_agent(
                        question,
                        st.session_state.preferences,
                    )
                    st.write(result.get("answer", "No answer was returned."))
                    st.caption(
                        "Retrieved from: "
                        + result.get("source", "Campus knowledge base")
                    )
                except Exception as error:
                    st.error("Unable to retrieve this answer right now.")
                    st.caption(str(error))


# =========================================================
# 13. FOOTER
# =========================================================

st.markdown("---")
st.markdown(
    """
    <div style="text-align:center; color:#7186a3; font-size:.78rem; padding:.5rem;">
        CampusConnect AI · Agentic Campus Event Assistant
        <br>
        Powered by campus knowledge retrieval and Gemini AI
    </div>
    """,
    unsafe_allow_html=True,
)
