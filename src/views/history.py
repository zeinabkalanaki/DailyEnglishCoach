import html
import logging
from datetime import date
from pathlib import Path

import streamlit as st
from src.components.learning_cards import show_english, show_persian, render_vocabulary
from src.components.audio_player import render_audio_player
from src.database.diary_repository import DiaryRepository
from src.database.vocabulary_repository import VocabularyRepository
from src.models.learning_models import VocabularyCategory, VocabularyAnalysis

CSS_PATH = Path(__file__).resolve().parents[2] / 'static' / 'css' / 'history.css'
PAGE_SIZE = 10
logger = logging.getLogger('DailyEnglishCoach.History')


def _preview(text, length):
    text = ' '.join((text or '').split())
    return html.escape(text[:length] + ('…' if len(text) > length else ''))


def _clear_details():
    st.session_state.pop('history_open_diary_id', None)


@st.dialog('Diary details', width='large', on_dismiss=_clear_details)
def _details(diary_id):
    entry = DiaryRepository.get_by_id(diary_id)
    if entry is None:
        st.warning('This diary no longer exists.')
    else:
        items = VocabularyRepository.get_by_diary(diary_id)
        st.caption(f'{entry.diary_date:%d %B %Y} · {len(items)} expressions')
        st.subheader('Persian diary')
        with st.container(border=True):
            show_persian(entry.persian_text)
        st.subheader('English translation')
        with st.container(border=True):
            if entry.english_translation:
                render_audio_player(entry.english_translation, key=f'history_audio_{diary_id}')
            else:
                show_english('No translation available.')
        vocabulary = VocabularyAnalysis(
            collocations=[i for i in items if i.category == VocabularyCategory.COLLOCATION],
            idioms=[i for i in items if i.category == VocabularyCategory.IDIOM],
            phrasal_verbs=[i for i in items if i.category == VocabularyCategory.PHRASAL_VERB],
        )
        render_vocabulary(vocabulary, key=f'history_vocab_{diary_id}')
    if st.button('Close', key=f'history_close_{diary_id}'):
        _clear_details()
        st.rerun()


@st.dialog('Delete this diary?')
def _confirm_delete(diary_id):
    entry = DiaryRepository.get_by_id(diary_id)
    if entry is None:
        st.warning('This diary no longer exists.')
        if st.button('Close', key='history_missing_close'):
            st.rerun()
        return
    st.warning('This diary, its vocabulary and associated review records will be permanently deleted. This cannot be undone.')
    st.caption(str(entry.diary_date))
    show_persian(entry.persian_text)
    cancel, confirm = st.columns(2)
    if cancel.button('Cancel', key='history_cancel', use_container_width=True):
        st.rerun()
    if confirm.button('Delete diary', key='history_confirm', type='primary', use_container_width=True):
        try:
            deleted = DiaryRepository.delete(diary_id)
        except Exception as exc:
            logger.error('Diary deletion failed: %s', type(exc).__name__)
            st.error('Unable to delete the diary. Please try again.')
            return
        st.session_state['history_notice'] = 'Diary deleted.' if deleted else 'Diary already removed.'
        st.rerun()


def render():
    st.markdown(f'<style>{CSS_PATH.read_text(encoding="utf-8")}</style>', unsafe_allow_html=True)
    with st.container(key='history_archive', gap='small'):
        st.markdown('<div class="dh-heading">Diary history</div><div class="dh-subtitle">Every story is a step forward.</div>', unsafe_allow_html=True)
        if notice := st.session_state.pop('history_notice', None):
            st.success(notice)
        stats = DiaryRepository.history_stats()
        st.markdown('<div class="dh-stats">' + ''.join(
            f'<div class="dh-stat"><span>{label}</span><strong>{stats[key]}</strong></div>'
            for label, key in [('Total diaries', 'diaries'), ('Saved expressions', 'expressions'), ('Diary days', 'days')]
        ) + '</div>', unsafe_allow_html=True)
        if not stats['diaries']:
            st.info('No diaries yet. Write your first diary to start learning.')
            return
        search_col, month_col, sort_col = st.columns([3, 2, 2], vertical_alignment='bottom')
        search = search_col.text_input('Search', placeholder='Search Persian or English…', key='history_search')
        month = month_col.selectbox('Month', [None, *DiaryRepository.history_months()], format_func=lambda m: m or 'All dates', key='history_month')
        sort = sort_col.selectbox('Sort', ['Newest first', 'Oldest first'], key='history_sort')
        signature = (search, month, sort)
        if st.session_state.get('history_signature') != signature:
            st.session_state['history_page'] = 1
            st.session_state['history_signature'] = signature
        total = DiaryRepository.history_count(search, month)
        pages = max(1, (total + PAGE_SIZE - 1) // PAGE_SIZE)
        page = min(max(1, st.session_state.get('history_page', 1)), pages)
        st.session_state['history_page'] = page
        st.caption(f'{total} matching diaries')
        if not total:
            st.info('No matching diaries. Try another search or month.')
            return
        rows = DiaryRepository.history_page(search, month, newest=sort == 'Newest first', limit=PAGE_SIZE, offset=(page - 1) * PAGE_SIZE)
        for row in rows:
            diary_id = row['id']
            day = date.fromisoformat(row['diary_date'])
            with st.container(key=f'history_entry_{diary_id}', gap='small'):
                content, view, delete = st.columns([7, 1.4, 1.2], vertical_alignment='center', gap='small')
                with content:
                    st.markdown(f'<div class="dh-entry"><div class="dh-date"><strong>{day.day:02}</strong><span>{day:%b %Y}</span></div><div class="dh-copy"><div class="dh-en" dir="ltr">{_preview(row["english_translation"] or "No translation available", 105)}</div><div class="dh-fa" dir="rtl">{_preview(row["persian_text"], 125)}</div><div class="dh-meta">{row["expression_count"]} expressions · {html.escape(row["estimated_level"] or "Not assessed")} text level</div></div></div>', unsafe_allow_html=True)
                if view.button('View', key=f'history_view_{diary_id}', use_container_width=True):
                    st.session_state['history_open_diary_id'] = diary_id
                if delete.button('Delete', key=f'history_delete_{diary_id}', use_container_width=True):
                    _clear_details()
                    _confirm_delete(diary_id)
        prev, info, nxt = st.columns([1, 3, 1], vertical_alignment='center')
        if prev.button('Previous', disabled=page == 1, key='history_prev', use_container_width=True):
            st.session_state['history_page'] = page - 1
            st.rerun()
        info.markdown(f'<div class="dh-pagination">{(page-1)*PAGE_SIZE+1}–{min(page*PAGE_SIZE,total)} of {total} · Page {page}/{pages}</div>', unsafe_allow_html=True)
        if nxt.button('Next', disabled=page == pages, key='history_next', use_container_width=True):
            st.session_state['history_page'] = page + 1
            st.rerun()

        open_diary_id = st.session_state.get('history_open_diary_id')
        if open_diary_id is not None:
            _details(open_diary_id)
