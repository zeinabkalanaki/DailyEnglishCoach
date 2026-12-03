import streamlit as st
from src.components.processing_indicator import ProcessingIndicator
from src.components.learning_cards import show_english, show_persian, render_vocabulary, render_vocabulary_item
from src.components.audio_player import render_audio_player
from src.database.diary_repository import DiaryRepository
from src.database.vocabulary_repository import VocabularyRepository
from src.models.learning_models import VocabularyCategory, VocabularyAnalysis
from datetime import date
from src.services.diary_service import DiaryService
from src.core.logging_config import get_logger
logger = get_logger("DailyDiary")
MAX_INPUT_LENGTH = 1000
MODEL_NAME = "gemma4:e2b"

def _start_learning() -> None:
    if st.session_state.get("diary_busy", False):
        return
    text = st.session_state.get("diary_input_text", "")
    if not text.strip():
        st.session_state["diary_error"] = "Please enter your diary."
        return
    st.session_state["diary_pending"] = (text, st.session_state.get("diary_input_date", date.today()))
    st.session_state.pop("diary_learning_result", None)
    st.session_state.pop("diary_error", None)
    st.session_state["diary_busy"] = True


def render(challenge: bool):
    busy = st.session_state.get("diary_busy", False)
    pending = st.session_state.get("diary_pending")
    if busy and pending is not None:
        st.session_state["diary_input_text"] = pending[0]
        st.session_state["diary_input_date"] = pending[1]
    st.markdown(
        '<div class="diary-heading"><span class="diary-eyebrow">YOUR DAILY PRACTICE</span>'
        '<h1>Daily diary</h1><p>Turn today’s moments into tomorrow’s English skills.</p></div>',
        unsafe_allow_html=True,
    )

    with st.container(key="diary_editor"):
        with st.form("diary_form", border=False):
            date_col, info_col = st.columns([1, 2], gap="medium")
            with date_col:
                diary_date = st.date_input(
                    "Diary date", value=date.today(), format="YYYY/MM/DD",
                    key="diary_input_date", disabled=busy,
                )
            with info_col:
                st.markdown(
                    '<div class="diary-tip"><strong>Make it personal</strong>'
                    '<span>Write naturally in Persian. We’ll turn your story into an English lesson.</span></div>',
                    unsafe_allow_html=True,
                )
            persian_text = st.text_area(
                label="What happened today?",
                placeholder="امروز صبح زود بیدار شدم و...",
                height=240,
                max_chars=MAX_INPUT_LENGTH,
                key="diary_input_text", disabled=busy,
            )
            st.caption("Your diary will be translated and useful expressions will be extracted.")
            with st.container(key="diary_submit"):
                st.form_submit_button(
                    "Preparing your lesson..." if busy else "Start learning →",
                    type="primary",
                    use_container_width=False,
                    disabled=busy,
                    on_click=_start_learning,
                )

        if busy:
            st.markdown(
                """<style>
                .st-key-diary_submit button:disabled {
                    background:#eee7fc!important;
                    color:#7138ed!important;
                    border-color:#e5d9fa!important;
                }
                </style>""",
                unsafe_allow_html=True,
            )
            progress_slot = st.empty()

    if busy:
        try:
            indicator = ProcessingIndicator(progress_slot)
            indicator.render()
            if pending is None:
                raise ValueError("Please submit your diary again.")
            result = DiaryService.process(
                persian_text=pending[0],
                diary_date=pending[1],
                challenge=challenge,
                model_name=MODEL_NAME,
                on_progress=indicator.update,
            )
            st.session_state["diary_learning_result"] = result
        except Exception as exception:
            logger.exception("Diary processing failed")
            st.session_state["diary_error"] = (
                f"Unable to process the diary ({type(exception).__name__})."
            )

        finally:
            progress_slot.empty()
            st.session_state["diary_busy"] = False
            st.session_state.pop("diary_pending", None)
        st.rerun()

    error = st.session_state.get("diary_error")
    if error:
        st.warning(error)

    result = st.session_state.get(
        "diary_learning_result"
    )

    if result is not None:

        st.success(
            "Diary and expressions saved."
        )

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Expressions",
            result.total_vocabulary,
        )

        col2.metric(
            "Processing time",
            f"{result.elapsed_time:.1f}s",
        )

        col3.metric(
            "Target level",
            (
                result.translation.target_level.value
                if result.translation.target_level
                else "-"
            ),
        )

        st.header("Persian diary")

        with st.container(border=True):

            show_persian(
                result.diary_entry.persian_text
            )

        st.header("English translation")

        with st.container(border=True):

            render_audio_player(
                result.translation.translated_text, key="daily_audio"
            )

        render_vocabulary(
            result.vocabulary, key=f"daily_vocab_{result.diary_entry.id}"
        )
