import html
import re
import streamlit as st
from src.components.audio_player import render_audio_player, render_inline_audio
from src.models.learning_models import VocabularyItem, VocabularyAnalysis

def show_english(text: str) -> None:

    st.markdown(
        f'<div class="english-text" dir="ltr">'
        f'{html.escape(text)}</div>',
        unsafe_allow_html=True,
    )


def show_persian(text: str) -> None:

    st.markdown(
        f'<div class="persian-text" dir="rtl">'
        f'{html.escape(text)}</div>',
        unsafe_allow_html=True,
    )


def highlight_expression(text: str, expression: str) -> str:
    """Highlight literal phrases without changing or trusting source HTML."""
    if not expression.strip():
        return html.escape(text)
    pattern = r"(?<!\w)" + r"\s+".join(re.escape(word) for word in expression.split()) + r"(?!\w)"
    parts = []
    end = 0
    for match in re.finditer(pattern, text, flags=re.IGNORECASE):
        parts.append(html.escape(text[end:match.start()]))
        parts.append(f'<mark class="vc-highlight">{html.escape(match.group())}</mark>')
        end = match.end()
    parts.append(html.escape(text[end:]))
    return "".join(parts)


def render_vocabulary_item(
    item: VocabularyItem,
    *,
    key: str,
) -> None:

    category = item.category.value
    label = category.replace("_", " ").title()
    level = html.escape(item.cefr_level.value) if item.cefr_level else ""
    level_names = {"A1": "Beginner", "A2": "Elementary", "B1": "Intermediate", "B2": "Upper Intermediate", "C1": "Advanced", "C2": "Proficient"}
    level_name = level_names.get(level, "")
    level_html = (
        '<div class="vc-level-group"><span class="vc-label">CEFR level</span>'
        f'<span class="vc-level">{level} · {level_name}</span></div>'
        if level else ""
    )
    category_class = category if category in {"collocation", "idiom", "phrasal_verb"} else "collocation"

    with st.container(key=f"vocab_card_{key}", gap="small"):
        st.markdown(
            f'<div class="vc-header {category_class}">'
            f'<div class="vc-meta"><span class="vc-category">{html.escape(label)}</span>{level_html}</div>'
            '</div>',
            unsafe_allow_html=True,
        )
        if item.source_sentence:
            st.markdown(
                '<div class="vc-context" dir="ltr">'
                '<div class="vc-label">Original context</div>'
                f'<div class="vc-context-text">{highlight_expression(item.source_sentence, item.expression)}</div></div>',
                unsafe_allow_html=True,
            )
        title_col, audio_col = st.columns([3, 2], gap="small", vertical_alignment="center")
        with title_col:
            st.markdown(f'<div class="vc-title">{html.escape(item.expression)}</div>', unsafe_allow_html=True)
        with audio_col:
            render_inline_audio(item.expression, key=f"{key}_expression")
        explanation = (f'<div class="vc-explanation" dir="rtl">{html.escape(item.explanation_fa)}</div>'
                       if item.explanation_fa else "")
        st.markdown(
            '<div class="vc-definition">'
            f'<div class="vc-meaning-line"><span class="vc-label">Meaning</span>'
            f'<strong dir="rtl">{html.escape(item.meaning_fa)}</strong></div>{explanation}</div>',
            unsafe_allow_html=True,
        )
        if item.example_en:
            st.markdown('<div class="vc-divider"></div>', unsafe_allow_html=True)
            with st.container(key=f"compact_example_{key}", gap="small"):
                example_label, example_audio = st.columns([3, 2], gap="small", vertical_alignment="center")
                with example_label:
                    st.markdown('<div class="vc-label">Example sentence</div>', unsafe_allow_html=True)
                with example_audio:
                    render_inline_audio(item.example_en, key=f"{key}_example", example=True)
                example_fa = (f'<div class="vc-example-fa" dir="rtl">{html.escape(item.example_fa)}</div>'
                              if item.example_fa else "")
                st.markdown(
                    f'<div class="vc-example-text" dir="ltr">{highlight_expression(item.example_en, item.expression)}</div>{example_fa}',
                    unsafe_allow_html=True,
                )


def render_vocabulary(
    vocabulary: VocabularyAnalysis,
    *,
    key: str,
) -> None:

    st.header("Vocabulary lesson")

    groups = [
        (
            "Collocations",
            vocabulary.collocations,
        ),
        (
            "Idioms",
            vocabulary.idioms,
        ),
        (
            "Phrasal Verbs",
            vocabulary.phrasal_verbs,
        ),
    ]

    tabs = st.tabs(
        [
            f"{title} ({len(items)})"
            for title, items in groups
        ]
    )

    for group_index, (tab, (_, items)) in enumerate(zip(tabs, groups)):

        with tab:

            if not items:

                st.info(
                    "No expressions were found "
                    "in this category."
                )

            for index, item in enumerate(items):
                render_vocabulary_item(
                    item, key=f"{key}_{group_index}_{index}_{item.id}"
                )
