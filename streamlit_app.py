from pathlib import Path
import streamlit as st
from src.core.logging_config import configure_logging
from src.database.db_context import Database
from src.models.learning_models import CEFRLevel
from src.services.profile_service import ProfileService
from src.views import dashboard, daily_diary, history, vocabulary

st.set_page_config(page_title="DailyEnglishCoach", page_icon="📚", layout="wide", initial_sidebar_state="collapsed")
configure_logging()
@st.cache_resource
def initialize_database():
    Database.initialize()
    return True
initialize_database()
css = (Path(__file__).parent / "static/css/theme.css").read_text(encoding="utf-8")
st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
st.markdown('<div class="brand"><span class="brand-icon">✦</span> DailyEnglishCoach <small>PERSONAL AI LANGUAGE COACH</small></div>', unsafe_allow_html=True)
pages = ["Dashboard", "Daily Diary", "Vocabulary", "History", "Settings"]
if "navigation" not in st.session_state:
    st.session_state.navigation = "Dashboard"
with st.container(key="coach_nav"):
    cols = st.columns(len(pages), gap="small")
    for col, name in zip(cols, pages):
        col.button(name, key=f"nav_{name}", type="primary" if st.session_state.navigation == name else "secondary", use_container_width=True, on_click=lambda n=name: st.session_state.update(navigation=n))
page = st.session_state.navigation
profile = ProfileService.get_profile()
challenge = st.session_state.setdefault("challenge_preference", True)
if page == "Settings":
    st.header("Learning settings")
    with st.container(border=True):
        selected = st.selectbox("Current English level", list(CEFRLevel), index=list(CEFRLevel).index(profile.current_level), format_func=lambda x: x.value)
        if selected != profile.current_level:
            profile = ProfileService.set_current_level(selected)
        challenge = st.toggle("Challenge mode", value=challenge)
        st.session_state["challenge_preference"] = challenge
        st.caption("Self-selected level, not a placement test result.")
        st.metric("Target level", ProfileService.get_target_level(current_level=selected, challenge=challenge).value)
        st.caption("AI Model: gemma4:e2b")
elif page == "Dashboard":
    dashboard.render(profile, challenge, ProfileService.get_target_level(current_level=profile.current_level, challenge=challenge))
elif page == "Daily Diary":
    daily_diary.render(challenge)
elif page == "Vocabulary":
    vocabulary.render()
elif page == "History":
    history.render()
st.caption("DailyEnglishCoach v1.0.0 · MVP · Local AI Learning")
