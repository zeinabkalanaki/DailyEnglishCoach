import html
from pathlib import Path

import streamlit as st
from src.components.learning_cards import render_vocabulary_item
from src.components.audio_player import render_inline_audio
from src.database.vocabulary_repository import VocabularyRepository
from src.models.learning_models import VocabularyCategory, CEFRLevel

CSS_PATH = Path(__file__).resolve().parents[2] / 'static' / 'css' / 'vocabulary.css'
PAGE_SIZE = 10
OPEN_KEY = 'library_open_vocabulary_id'


def _close_details():
    st.session_state.pop(OPEN_KEY, None)


@st.dialog('Expression details', width='large', on_dismiss=_close_details)
def _details(item_id):
    item = VocabularyRepository.get_by_id(item_id)
    if item is None:
        st.warning('This expression no longer exists.')
    else:
        render_vocabulary_item(item, key=f'library_detail_{item_id}')
    if st.button('Close', key='library_close_details'):
        _close_details()
        st.rerun()


def _category_label(category):
    return category.value.replace('_', ' ').title() if category else 'All categories'


def render():
    st.markdown(f'<style>{CSS_PATH.read_text(encoding="utf-8")}</style>', unsafe_allow_html=True)
    with st.container(key='vocabulary_library', gap='small'):
        st.markdown('<div class="vl-heading">Vocabulary library</div><div class="vl-subtitle">Build your vocabulary, one expression at a time.</div>', unsafe_allow_html=True)
        all_items = VocabularyRepository.get_all()
        stats = [(VocabularyCategory.COLLOCATION, 'Collocations'), (VocabularyCategory.IDIOM, 'Idioms'), (VocabularyCategory.PHRASAL_VERB, 'Phrasal verbs')]
        st.markdown('<div class="vl-stats">' + ''.join(
            f'<div class="vl-stat {category.value}"><span>{label}</span><strong>{sum(i.category == category for i in all_items)}</strong></div>'
            for category, label in stats
        ) + '</div>', unsafe_allow_html=True)
        search = st.text_input('Search', placeholder='Search expressions or meanings…', key='library_search').strip().casefold()
        a, b, c = st.columns(3, gap='small')
        category = a.selectbox('Category', [None, *VocabularyCategory], format_func=_category_label, key='library_category')
        level = b.selectbox('CEFR level', [None, *CEFRLevel], format_func=lambda x: x.value if x else 'All levels', key='library_level')
        sort = c.selectbox('Sort', ['Newest first', 'Oldest first', 'A–Z'], key='library_sort')
        signature = (search, category, level, sort)
        if st.session_state.get('library_signature') != signature:
            st.session_state['library_page'] = 1
            st.session_state['library_signature'] = signature
        items = [i for i in all_items if (category is None or i.category == category) and (level is None or i.cefr_level == level) and (search in i.expression.casefold() or search in i.meaning_fa.casefold())]
        if sort == 'Oldest first':
            items.reverse()
        elif sort == 'A–Z':
            items.sort(key=lambda i: i.expression.casefold())
        total = len(items)
        pages = max(1, (total + PAGE_SIZE - 1) // PAGE_SIZE)
        page = min(max(1, st.session_state.get('library_page', 1)), pages)
        st.session_state['library_page'] = page
        st.caption(f'{total} matching expressions')
        if not items:
            st.info('No matching expressions.' if all_items else 'Your vocabulary library is empty.')
        else:
            with st.container(key='library_list', gap=None):
                for item in items[(page-1)*PAGE_SIZE:page*PAGE_SIZE]:
                    with st.container(key=f'library_row_{item.id}', gap='small'):
                        copy, meta, audio, view = st.columns([4, 2, 3, 1], gap='small', vertical_alignment='center')
                        with copy:
                            st.markdown(f'<div class="vl-copy"><div class="vl-en" dir="ltr">{html.escape(item.expression)}</div><div class="vl-fa" dir="rtl">{html.escape(item.meaning_fa)}</div></div>', unsafe_allow_html=True)
                        with meta:
                            level_text = item.cefr_level.value if item.cefr_level else '—'
                            st.markdown(f'<div class="vl-meta"><span class="vl-category {item.category.value}">{_category_label(item.category)}</span><span class="vl-level">{level_text}</span></div>', unsafe_allow_html=True)
                        with audio:
                            render_inline_audio(item.expression, key=f'library_list_{item.id}')
                        if view.button('View', key=f'library_view_{item.id}', use_container_width=True):
                            st.session_state[OPEN_KEY] = item.id
            prev, info, nxt = st.columns([1, 3, 1], vertical_alignment='center')
            if prev.button('Previous', key='library_prev', disabled=page == 1, use_container_width=True):
                st.session_state['library_page'] = page - 1
                st.rerun()
            info.markdown(f'<div class="vl-pagination">{(page-1)*PAGE_SIZE+1}–{min(page*PAGE_SIZE,total)} of {total} · Page {page}/{pages}</div>', unsafe_allow_html=True)
            if nxt.button('Next', key='library_next', disabled=page == pages, use_container_width=True):
                st.session_state['library_page'] = page + 1
                st.rerun()
        if (item_id := st.session_state.get(OPEN_KEY)) is not None:
            _details(item_id)
