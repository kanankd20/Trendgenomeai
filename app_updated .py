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
# PAGE CONFIG
# =====================================

st.set_page_config(
    page_title="TrendGenome IQ",
    page_icon="🚀",
    layout="wide"
)


# =====================================
# ANIMATIONS & UI STYLING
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


def classify_trend(score: float) -> str:
    if score >= 75:
        return "High Breakout Momentum"
    if score >= 45:
        return "Growing Trajectory"
    return "Early Niche Signal"


def check_model_connection() -> tuple[bool, str]:
    """Safely verifies whether models.py loaded an API key or client without crashing the UI."""
    try:
        if hasattr(models, "get_api_key"):
            key = models.get_api_key()
            if key:
                return True, "API key connected via models.py"
        # Check common attributes in case your models.py defines a key or client directly
        for attr in ("API_KEY", "GEMINI_API_KEY", "OPENAI_API_KEY", "api_key", "client", "model"):
            if getattr(models, attr, None):
                return True, f"Model configuration loaded ({attr})"
        return False, "API key not detected yet (set it in .env or Streamlit Secrets)"
    except Exception as exc:
        return False, str(exc)


# =====================================
# HERO HEADER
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
            Discover emerging tech momentum across GitHub repositories, ArXiv research papers, and composite trend scoring.
        </p>
    </div>
    """,
    unsafe_allow_html=True
)


# =====================================
# TOPIC INPUT & QUICK PICKS
# =====================================

if "selected_topic" not in st.session_state:
    st.session_state.selected_topic = ""

presets = ["Generative AI", "Edge Computing", "AI Agents", "Climate Tech"]
st.caption("Quick topics")
preset_cols = st.columns(len(presets))
for idx, label in enumerate(presets):
    if preset_cols[idx].button(label, key=f"preset_{idx}", use_container_width=True):
        st.session_state.selected_topic = label

topic = st.text_input(
    "Enter Technology or Topic",
    value=st.session_state.selected_topic,
    placeholder="Example: Artificial Intelligence"
).strip()


# =====================================
# ANALYZE WORKFLOW
# =====================================

if st.button("📈 Analyze Trends", type="primary"):
    if not topic:
        st.warning("Please enter a valid topic or choose one of the quick topic buttons.")
    else:
        github_trends = []
        papers = []
        score = None

        with st.status("Gathering live signals...", expanded=True) as status:
            try:
                status.write("Fetching GitHub repositories...")
                github_trends = fetch_github_trends(topic) or []
                status.write(f"Loaded {len(github_trends)} GitHub repositories.")
            except Exception as exc:
                status.write(f"GitHub fetcher issue: {exc}")

            try:
                status.write("Fetching ArXiv research papers...")
                papers = fetch_arxiv_papers(topic) or []
                status.write(f"Loaded {len(papers)} research papers.")
            except Exception as exc:
                status.write(f"ArXiv fetcher issue: {exc}")

            try:
                if github_trends or papers:
                    score = float(calculate_trends_score(github_trends, papers))
            except Exception as exc:
                st.error(f"Trend score error: {exc}")

            status.update(label="Signals ready", state="complete", expanded=False)

        # --- Score Summary & Animated Bar ---
        if score is not None:
            bounded_score = max(0.0, min(100.0, score))
            c1, c2, c3 = st.columns(3)
            c1.metric("Trend Score", f"{bounded_score:.1f} / 100")
            c2.metric("GitHub Repositories", len(github_trends))
            c3.metric("Research Papers", len(papers))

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

        # --- Result Tabs ---
        tab_gh, tab_arxiv, tab_opp = st.tabs([
            f"💻 GitHub ({len(github_trends)})",
            f"📚 Research ({len(papers)})",
            "🤖 AI & Opportunity Notes"
        ])

        with tab_gh:
            if not github_trends:
                st.info("No GitHub repositories found for this topic.")
            for repo in github_trends:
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
            if not papers:
                st.info("No research papers found for this topic.")
            for paper in papers:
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

        with tab_opp:
            is_connected, status_msg = check_model_connection()
            badge_text = "🟢 Ready" if is_connected else "🟡 Standby"
            st.markdown(
                f"""
                <div class="result-card">
                    <h4>AI Model & Opportunity Engine ({badge_text})</h4>
                    <p><strong>Model Status:</strong> {status_msg}</p>
                    <p>Live GitHub and ArXiv trend collection plus trend scoring are active. Connect your generation function inside <code>models.py</code> to output automated opportunity briefs and demand predictions here.</p>
                </div>
                """,
                unsafe_allow_html=True
            )


# =====================================
# FOOTER
# =====================================

st.divider()
st.caption("Developed by Kanan | Powered by Streamlit, GitHub API & ArXiv API")