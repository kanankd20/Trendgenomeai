import streamlit as st

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

import models
from utils.github_fetcher import fetch_github_trends
from utils.arxiv_fetcher import fetch_arxiv_papers
from utils.trends_score import calculate_trends_score


# =====================================
# 1. PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="TrendGenome IQ",
    page_icon="🚀",
    layout="wide"
)


# =====================================
# 2. ANIMATIONS & CARD STYLING
# =====================================

st.markdown(
    """
    <style>
        @keyframes cardEntrance {
            0% {
                opacity: 0;
                transform: translateY(14px) scale(0.99);
            }
            100% {
                opacity: 1;
                transform: translateY(0) scale(1);
            }
        }

        @keyframes pulseDot {
            0%, 100% {
                transform: scale(1);
                opacity: 0.75;
            }
            50% {
                transform: scale(1.25);
                opacity: 1;
            }
        }

        .hero-box {
            padding: 20px 22px;
            border-radius: 16px;
            border: 1px solid rgba(120, 119, 198, 0.28);
            background: linear-gradient(135deg, rgba(99, 102, 241, 0.08), rgba(16, 185, 129, 0.06));
            animation: cardEntrance 0.45s ease-out both;
            margin-bottom: 16px;
        }

        .pulse-badge {
            display: inline-flex;
            align-items: center;
            gap: 8px;
            padding: 5px 12px;
            border-radius: 999px;
            font-size: 0.85rem;
            font-weight: 600;
            background: rgba(99, 102, 241, 0.14);
            margin-bottom: 10px;
        }

        .pulse-dot {
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background: #6366f1;
            animation: pulseDot 1.6s infinite ease-in-out;
        }

        .result-card {
            border: 1px solid rgba(128, 128, 128, 0.22);
            border-radius: 14px;
            padding: 16px 18px;
            margin-bottom: 14px;
            background: rgba(255, 255, 255, 0.02);
            animation: cardEntrance 0.5s ease-out both;
            transition: transform 0.22s ease, border-color 0.22s ease, box-shadow 0.22s ease;
        }

        .result-card:nth-child(2) { animation-delay: 0.06s; }
        .result-card:nth-child(3) { animation-delay: 0.12s; }
        .result-card:nth-child(4) { animation-delay: 0.18s; }

        .result-card:hover {
            transform: translateY(-3px);
            border-color: rgba(99, 102, 241, 0.7);
            box-shadow: 0 10px 24px rgba(0, 0, 0, 0.14);
        }

        .score-track {
            width: 100%;
            height: 12px;
            border-radius: 999px;
            background: rgba(128, 128, 128, 0.18);
            overflow: hidden;
            margin-top: 8px;
        }

        .score-fill {
            height: 100%;
            border-radius: 999px;
            background: linear-gradient(90deg, #6366f1, #06b6d4, #10b981);
            transition: width 0.8s ease-out;
        }
    </style>
    """,
    unsafe_allow_html=True
)


# =====================================
# 3. AUTOMATIC SYSTEM PROMPT BUILDER
# =====================================

MODE_RULES = {
    "Trend & Opportunity Analyst": (
        "Focus on emerging momentum, market signals, practical gaps, and real-world opportunities "
        "supported by the fetched GitHub repository and ArXiv paper counts."
    ),
    "Career & Scope Evaluator": (
        "Answer career viability, realistic learning/preparation timelines, and future scope clearly. "
        "If scope or entry demand is weak/unclear, state scope risks honestly rather than overpromising."
    ),
    "Project & Startup Ideator": (
        "Suggest concrete student/builder project concepts, target users, and problem statements grounded "
        "in current developer and research activity."
    ),
    "Clear Beginner Explainer": (
        "Explain concepts in plain, structured, easy-to-follow language with clear headings and bullet points."
    ),
}


def build_system_prompt(
    mode: str,
    topic: str,
    score: float | None,
    repo_count: int,
    paper_count: int,
) -> str:
    """
    Automatically generates and updates the system prompt whenever the user changes
    their selected mode, topic, or live trend metrics.
    No system/file/device permissions are granted to the assistant.
    """
    active_topic = topic.strip() if topic and topic.strip() else "General Emerging Tech"
    score_text = f"{score:.1f}/100" if score is not None else "Not yet calculated"
    mode_rule = MODE_RULES.get(mode, MODE_RULES["Trend & Opportunity Analyst"])

    return (
        "You are the TrendGenome IQ assistant.\n"
        f"Active Mode: {mode}\n"
        f"Current Topic: {active_topic}\n"
        f"Live Signal Snapshot: Trend Score = {score_text} | GitHub Repos = {repo_count} | ArXiv Papers = {paper_count}\n\n"
        "Behavioral Rules:\n"
        f"1. {mode_rule}\n"
        "2. Do not claim access to local files, private folders, device controls, or external accounts.\n"
        "3. Keep explanations structured, accurate, and easy to scan with clear headings or bullet points."
    )


def classify_trend(score: float) -> str:
    if score >= 75:
        return "High Breakout Momentum"
    if score >= 45:
        return "Growing Trajectory"
    return "Early Niche Signal"


# =====================================
# 4. SESSION STATE INITIALIZATION
# =====================================

st.session_state.setdefault("selected_topic", "")
st.session_state.setdefault("github_trends", [])
st.session_state.setdefault("papers", [])
st.session_state.setdefault("trend_score", None)
st.session_state.setdefault("chat_messages", [])


# =====================================
# 5. HERO HEADER
# =====================================

st.markdown(
    """
    <div class="hero-box">
        <div class="pulse-badge">
            <span class="pulse-dot"></span>
            <span>Live Trend & Opportunity Radar</span>
        </div>
        <h1 style="margin: 0 0 6px 0;">🚀 TrendGenome IQ</h1>
        <p style="margin: 0; opacity: 0.88;">
            Analyze emerging tech momentum across GitHub and ArXiv, track Trend Strength, and chat with an auto-adapting prompt assistant.
        </p>
    </div>
    """,
    unsafe_allow_html=True
)


# =====================================
# 6. CONTROLS: MODE, QUICK TOPICS & SEARCH
# =====================================

col_mode, col_topic = st.columns([1.2, 2.8])
with col_mode:
    assistant_mode = st.selectbox(
        "Assistant System Mode",
        list(MODE_RULES.keys()),
        index=0
    )

presets = ["Generative AI", "Edge Computing", "AI Agents", "Data Analytics"]
st.caption("Quick topics")
preset_cols = st.columns(len(presets))
for idx, label in enumerate(presets):
    if preset_cols[idx].button(label, key=f"preset_{idx}", use_container_width=True):
        st.session_state.selected_topic = label

with col_topic:
    topic = st.text_input(
        "Enter Technology or Topic",
        value=st.session_state.selected_topic,
        placeholder="Example: AI Agents or Data Analytics"
    ).strip()

if st.button("📈 Analyze Trends", type="primary"):
    if not topic:
        st.warning("Please enter a topic or select one of the quick topic buttons.")
    else:
        st.session_state.selected_topic = topic
        github_trends = []
        papers = []
        score = None

        with st.status("Gathering live signals...", expanded=True) as status:
            try:
                status.write("Fetching GitHub repositories...")
                github_trends = fetch_github_trends(topic) or []
                status.write(f"Loaded {len(github_trends)} GitHub repositories.")
            except Exception as exc:
                status.write(f"GitHub fetcher notice: {exc}")

            try:
                status.write("Fetching ArXiv research papers...")
                papers = fetch_arxiv_papers(topic) or []
                status.write(f"Loaded {len(papers)} research papers.")
            except Exception as exc:
                status.write(f"ArXiv fetcher notice: {exc}")

            try:
                if github_trends or papers:
                    score = float(calculate_trends_score(github_trends, papers))
            except Exception as exc:
                st.error(f"Trend score error: {exc}")

            status.update(label="Signals ready", state="complete", expanded=False)

        st.session_state.github_trends = github_trends
        st.session_state.papers = papers
        st.session_state.trend_score = score


# Automatically build the system prompt from current mode, topic, and live metrics
auto_system_prompt = build_system_prompt(
    mode=assistant_mode,
    topic=topic or st.session_state.selected_topic,
    score=st.session_state.trend_score,
    repo_count=len(st.session_state.github_trends),
    paper_count=len(st.session_state.papers),
)

with st.expander("🧠 Auto-Updated System Prompt (Read-Only View)", expanded=False):
    st.code(auto_system_prompt, language="text")


# =====================================
# 7. TREND SCORE & ANIMATED BAR
# =====================================

if st.session_state.trend_score is not None:
    bounded_score = max(0.0, min(100.0, float(st.session_state.trend_score)))
    c1, c2, c3 = st.columns(3)
    c1.metric("Trend Score", f"{bounded_score:.1f} / 100")
    c2.metric("GitHub Repositories", len(st.session_state.github_trends))
    c3.metric("Research Papers", len(st.session_state.papers))

    st.markdown(
        f"""
        <div class="result-card">
            <strong>Signal Stage:</strong> {classify_trend(bounded_score)}
            <div class="score-track">
                <div class="score-fill" style="width: {bounded_score:.1f}%;"></div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


# =====================================
# 8. RESULTS & CHATBOT TABS
# =====================================

tab_gh, tab_arxiv, tab_chat = st.tabs([
    f"💻 GitHub ({len(st.session_state.github_trends)})",
    f"📚 Research ({len(st.session_state.papers)})",
    "💬 Trend Assistant Chat"
])

with tab_gh:
    if not st.session_state.github_trends:
        st.info("Run a topic analysis to view GitHub repositories.")
    for repo in st.session_state.github_trends:
        desc = repo.get("description") or "No description provided."
        st.markdown(
            f"""
            <div class="result-card">
                <h4>{repo.get("name", "Untitled Repository")}</h4>
                <p>⭐ Stars: <strong>{repo.get("stars", 0)}</strong>  |  💻 Language: <strong>{repo.get("language") or "N/A"}</strong></p>
                <p>{desc}</p>
                <a href="{repo.get("url", "#")}" target="_blank">Open on GitHub →</a>
            </div>
            """,
            unsafe_allow_html=True
        )

with tab_arxiv:
    if not st.session_state.papers:
        st.info("Run a topic analysis to view ArXiv research papers.")
    for paper in st.session_state.papers:
        authors = paper.get("authors") or []
        authors_text = ", ".join(authors) if isinstance(authors, list) else str(authors)
        summary_preview = (paper.get("summary") or "")[:420]
        st.markdown(
            f"""
            <div class="result-card">
                <h4>{paper.get("title", "Untitled Paper")}</h4>
                <p>👨‍🔬 Authors: <strong>{authors_text or "Unknown"}</strong></p>
                <p>{summary_preview}...</p>
                <a href="{paper.get("url", "#")}" target="_blank">Read Paper →</a>
            </div>
            """,
            unsafe_allow_html=True
        )

with tab_chat:
    st.caption(f"System prompt active for mode: **{assistant_mode}**")

    for msg in st.session_state.chat_messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    user_prompt = st.chat_input("Ask about this trend, opportunities, or career scope...")
    if user_prompt:
        st.session_state.chat_messages.append({"role": "user", "content": user_prompt})
        with st.chat_message("user"):
            st.markdown(user_prompt)

        with st.chat_message("assistant"):
            with st.spinner("Generating response with updated system prompt..."):
                try:
                    reply = models.generate_chat_reply(
                        user_message=user_prompt,
                        system_instruction=auto_system_prompt,
                        chat_history=st.session_state.chat_messages[:-1],
                    )
                except Exception as exc:
                    reply = f"Unable to generate AI reply right now: {exc}"
            st.markdown(reply)

        st.session_state.chat_messages.append({"role": "assistant", "content": reply})


# =====================================
# 9. FOOTER
# =====================================

st.divider()
st.caption("Developed by Kanan ♥️ | Powered by Streamlit, GitHub API & ArXiv API")
