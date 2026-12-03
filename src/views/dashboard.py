from datetime import date, timedelta
import html
import streamlit as st
from src.database.statistics_repository import StatisticsRepository
from src.database.diary_repository import DiaryRepository
from src.services.streak_service import calculate_streak


def card(content):
    st.markdown(f'<section class="coach-card">{content}</section>', unsafe_allow_html=True)


def render(profile, challenge, target):
    today = date.today()
    diaries, activity, categories = StatisticsRepository.snapshot()
    streak = calculate_streak(activity, today)
    total = sum(categories.values())
    st.markdown('<div class="welcome">Welcome back! <span style="color:#7138ed">✦</span></div><div class="subtitle">Small steps today, big changes tomorrow.</div>', unsafe_allow_html=True)
    left, right = st.columns([1.85, 1], gap="medium")
    with left:
        st.markdown('<div class="hero"><small>YOUR DAILY ENGLISH JOURNEY</small><h2>Make English a daily habit.</h2><p>Turn your everyday experiences into English lessons.</p></div>', unsafe_allow_html=True)
        with st.container(key="hero_action"):
            st.button("Write a new diary →", type="primary", use_container_width=True, on_click=lambda: st.session_state.update(navigation="Daily Diary"))
        stats = [
            ("Total diaries", diaries, "Your daily stories", "diary", '<path d="M4 19V5a2 2 0 0 1 2-2h14v18H6a2 2 0 0 1 0-4h14M8 7h8M8 11h6"/>'),
            ("Expressions", total, "Vocabulary collected", "words", '<path d="M3 19 9 5l6 14M5 15h8M16 12h5M18.5 9v10"/>'),
            ("Active days", streak.active_days, "Days of learning", "days", '<rect x="3" y="5" width="18" height="16" rx="3"/><path d="M7 3v4M17 3v4M3 10h18m-13 5 3 3 5-5"/>'),
        ]
        tiles = []
        for label, value, detail, kind, paths in stats:
            icon = f'<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{paths}</svg>'
            tiles.append(f'<div class="stat-tile {kind}"><div class="stat-icon">{icon}</div><div class="stat-label">{label}</div><div class="stat-value">{value}</div><div class="stat-detail">{detail}</div></div>')
        st.markdown('<div class="stat-grid">'+''.join(tiles)+'</div>', unsafe_allow_html=True)
        period = st.selectbox("Activity period", ["Last 6 months", "Last 12 months", "Last 12 weeks"], key="activity_period")
        weeks = {"Last 6 months": 27, "Last 12 months": 53, "Last 12 weeks": 12}[period]
        start = today - timedelta(days=today.weekday(), weeks=weeks-1)
        cells, months = [], []
        for w in range(weeks):
            monday = start + timedelta(weeks=w)
            if w == 0 or monday.month != (monday-timedelta(weeks=1)).month:
                months.append(f'<span x="{24+w*12}" y="11">{monday:%b}</span>')
            for i in range(7):
                d = monday + timedelta(days=i)
                if d > today:
                    continue
                n = activity.get(d, 0)
                color = ["#eeebf5", "#cbb6fc", "#aa85f8", "#9565f5", "#7138ed"][min(n,4)]
                cells.append(f'<rect x="{24+w*12}" y="{19+i*12}" width="9.5" height="9.5" rx="2" fill="{color}"><title>{d.isoformat()}: {n} diaries</title></rect>')
        labels = ''.join(months).replace('<span ', '<text ').replace('</span>', '</text>')
        weekdays = ''.join(f'<text x="0" y="{27+i*12}">{label}</text>' for i,label in [(0,"M"),(2,"W"),(4,"F")])
        svg = f'<svg class="activity-svg" viewBox="0 0 {24+weeks*12} 104" role="img" aria-label="Diary activity calendar"><g fill="#77758a" font-size="9">{labels}{weekdays}</g>{"".join(cells)}</svg>'
        legend = ''.join(f'<span class="heat heat-{i}"></span>' for i in range(5))
        card('<h3>Learning activity</h3><div class="muted activity-caption">Diary registrations · '+period+'</div>'+svg+'<div class="heat-legend">Less '+legend+' More</div>')
        recent = []
        for entry in DiaryRepository.get_all(limit=5):
            text = entry.persian_text
            preview = html.escape(text[:120] + ('…' if len(text)>120 else ''))
            recent.append(f'<div class="recent"><div class="recent-date"><b>{entry.diary_date.day:02}</b><small>{entry.diary_date:%b %Y}</small></div><div class="persian-text" dir="rtl">{preview}</div></div>')
        card('<h3>Recent diaries</h3>'+(''.join(recent) or '<div class="muted">No diaries yet. Start your first lesson!</div>'))
    with right:
        week = today - timedelta(days=today.weekday())
        cells = []
        for i in range(7):
            d = week + timedelta(days=i)
            active = d <= today and d in activity
            cls = ('done' if active else 'idle') + (' today' if d == today else '')
            cells.append(f'<div class="day"><small>{d:%a}</small><span class="{cls}" title="{d.isoformat()}">{"✓" if active else d.day}</span></div>')
        card(f'<h3>Learning streak</h3><div class="streak-number">🔥 {streak.current} <small>days</small></div><div class="week">{"".join(cells)}</div><div class="muted">Personal best: <b>{streak.longest} days</b></div>')
        card(f'<h3>Your English level</h3><div class="muted">Current level → Target level</div><div class="level">{profile.current_level.value} → <span>{target.value}</span></div><div class="muted">Self-selected level, not a placement test.</div><div class="mode">Challenge mode: {"On" if challenge else "Off"}</div>')
        rows = []
        for key,label,color in [("collocation","Collocations","#7138ed"),("idiom","Idioms","#e5a13b"),("phrasal_verb","Phrasal verbs","#16a784")]:
            n = categories.get(key,0)
            rows.append(f'<div class="vocab-row"><div class="vocab-label"><span>{label}</span><b>{n}</b></div><div class="track"><span style="width:{100*n/total if total else 0:.2f}%;background:{color}"></span></div></div>')
        card('<h3>Vocabulary collection</h3><div class="muted">Saved expressions by category</div>'+''.join(rows))
