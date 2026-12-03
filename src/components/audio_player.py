from __future__ import annotations

import base64
import html
import hashlib
import json
import streamlit as st
import streamlit.components.v1 as components
from src.services.text_to_speech_service import TextToSpeechService, SpeechResult

VOICES = {'British — Sonia (Female)': 'en-GB-SoniaNeural', 'British — Ryan (Male)': 'en-GB-RyanNeural', 'American — Jenny (Female)': 'en-US-JennyNeural', 'American — Guy (Male)': 'en-US-GuyNeural'}


def _transcript_html(result: SpeechResult) -> str:
    parts = []
    cursor = 0
    for i, word in enumerate(result.words):
        parts.append(html.escape(result.text[cursor:word.char_start]))
        parts.append(f'<span id="w{i}">{html.escape(result.text[word.char_start:word.char_end])}</span>')
        cursor = word.char_end
    parts.append(html.escape(result.text[cursor:]))
    return ''.join(parts)


def player_html(result: SpeechResult) -> str:
    return mini_player_html(result, highlight_words=True)


def render_audio_player(text: str, key: str, *, compact: bool = False) -> None:
    """Native transcript and a separate, fixed-height audio control row."""
    if not text.strip():
        return
    popover_key = f"{key}_voice_settings_open"
    voice_key = f"{key}_mini_voice"
    cache_key = f"{key}_mini_speech"
    panel_id = "translation_" + hashlib.sha256(key.encode()).hexdigest()[:24]
    voice = VOICES[st.session_state.get(voice_key, next(iter(VOICES)))]
    cached = st.session_state.get(cache_key)
    result = cached[2] if cached and cached[:2] == (text, voice) and cached[2].audio else None

    def close_voice_settings() -> None:
        st.session_state[popover_key] = False

    with st.container(key=f"translation_panel_{key}"):
        transcript = _transcript_html(result) if result else html.escape(text)
        st.markdown(
            f'<div id="{panel_id}" class="english-text translation-preview" dir="ltr">{transcript}</div>',
            unsafe_allow_html=True,
        )
        with st.container(key=f"mini_audio_{key}_translation_row"):
            left, right = st.columns([5, 1], gap="small", vertical_alignment="center")
            with right:
                with st.popover("⚙︎", help="Voice settings", use_container_width=True,
                                key=popover_key, on_change="rerun"):
                    st.selectbox("Voice", list(VOICES), key=voice_key,
                                 on_change=close_voice_settings)
                    st.caption("Text is sent to Microsoft's online speech service when audio is generated.")
            with left:
                slot = st.empty()
                if result:
                    components.html(translation_controls_html(result, panel_id), height=40, scrolling=False)
                elif slot.button("▶ Listen", key=f"{key}_mini_generate", use_container_width=True):
                    with slot.container():
                        components.html(mini_loading_html(), height=40, scrolling=False)
                    try:
                        result = TextToSpeechService.synthesize(text, voice)
                        if not result.audio:
                            raise ValueError("Empty audio")
                        st.session_state[cache_key] = (text, voice, result)
                    except Exception as exc:
                        slot.error(f"Audio generation failed: {type(exc).__name__}. Try Listen again.")
                    else:
                        st.rerun()


def translation_controls_html(result: SpeechResult, panel_id: str) -> str:
    """Reuse the mini player; synchronize the native transcript in the parent page."""
    document = mini_player_html(result)
    timings = json.dumps([[w.start, w.end] for w in result.words])
    script = """
    const panelId = PANEL_ID;
    const times = TIMINGS;
    let activeWord = null, highlightFrame = null;
    function highlight(){
      try {
        const panel = window.parent.document.getElementById(panelId);
        if (!panel) return;
        const next = audio.ended ? -1 : times.findIndex(([s,e])=>audio.currentTime>=s&&audio.currentTime<e);
        const word = next < 0 ? null : panel.querySelector('#w'+next);
        if (word === activeWord) return;
        activeWord?.classList.remove('active');
        word?.classList.add('active');
        activeWord = word;
      } catch (_) { /* Playback remains available if parent access is restricted. */ }
    }
    function tick(){highlight();highlightFrame=audio.paused||audio.ended?null:requestAnimationFrame(tick);}
    audio.addEventListener('play',()=>{if(highlightFrame===null)tick();});
    for(const event of ['pause','seeked','timeupdate','ended'])audio.addEventListener(event,highlight);
    window.addEventListener('pagehide',()=>{activeWord?.classList.remove('active');});
    """.replace('PANEL_ID', json.dumps(panel_id)).replace('TIMINGS', timings)
    return document.replace('</script>', script + '</script>', 1)


def render_inline_audio(text: str, key: str, *, example: bool = False) -> None:
    """Keep the same slot for idle, loading and ready states."""
    if not text.strip():
        return
    container_key = f"mini_audio_{key}" + ("_example_row" if example else "")
    with st.container(key=container_key):
        left, right = st.columns([5, 1], gap="small", vertical_alignment="center")
        popover_key = f"{key}_voice_settings_open"

        def close_voice_settings() -> None:
            st.session_state[popover_key] = False

        with right:
            with st.popover(
                "⚙︎",
                help="Voice settings",
                use_container_width=True,
                key=popover_key,
                on_change="rerun",
            ):
                label = st.selectbox(
                    "Voice",
                    list(VOICES),
                    key=f"{key}_mini_voice",
                    on_change=close_voice_settings,
                )
                st.caption("Text is sent to Microsoft's online speech service when audio is generated.")
        voice = VOICES[label]
        cache_key = f"{key}_mini_speech"
        cached = st.session_state.get(cache_key)
        with left:
            slot = st.empty()
            if cached and cached[:2] == (text, voice) and cached[2].audio:
                with slot.container():
                    components.html(mini_player_html(cached[2]), height=40, scrolling=False)
            elif slot.button("▶ Listen", key=f"{key}_mini_generate", use_container_width=True):
                with slot.container():
                    components.html(mini_loading_html(), height=40, scrolling=False)
                try:
                    result = TextToSpeechService.synthesize(text, voice)
                    if not result.audio:
                        raise ValueError("Empty audio")
                    st.session_state[cache_key] = (text, voice, result)
                except Exception as exc:
                    slot.error(f"Audio generation failed: {type(exc).__name__}. Try Listen again.")
                else:
                    st.rerun()


def mini_loading_html() -> str:
    return """<!doctype html><html><head><style>
    *{box-sizing:border-box}body{margin:0;padding:2px 0;font:12px system-ui,sans-serif}
    .pill{height:36px;border-radius:999px;background:#f0e9fc;color:#7138ed;display:flex;align-items:center;justify-content:center;gap:8px}
    i{width:12px;height:12px;border:1.5px solid #d8c8f7;border-top-color:#7138ed;border-radius:50%;animation:spin .8s linear infinite}@keyframes spin{to{transform:rotate(360deg)}}
    </style></head><body><div class="pill" role="status"><i></i>Preparing audio...</div></body></html>"""


def mini_player_html(result: SpeechResult, *, highlight_words: bool = False) -> str:
    """Single-row player without a duplicate transcript."""
    audio = base64.b64encode(result.audio).decode("ascii")
    document = """<!doctype html><html><head><meta charset="utf-8"><style>
    *{box-sizing:border-box}body{margin:0;padding:2px 0;font:12px system-ui,sans-serif;color:#77718a;overflow:hidden;direction:ltr}
    .player{height:36px;display:flex;align-items:center;gap:8px;padding:4px 5px;background:#f0e9fc;border-radius:999px}
    button{border:0;cursor:pointer;flex:none;font:inherit;display:grid;place-items:center;padding:0}
    #play{width:28px;height:28px;border-radius:50%;background:#7138ed;color:white;box-shadow:0 2px 5px #7138ed30}
    #play svg{width:17px;height:17px;display:block;margin:auto} .speed-wrap{position:relative;flex:none;width:48px;height:26px;display:flex;align-items:center;border-radius:999px;background:#e6dafb}
    .speed-wrap svg{position:absolute;left:5px;width:10px;height:10px;pointer-events:none;color:#7138ed}
    #speed{display:flex;align-items:center;justify-content:center;padding-left:10px;gap:3px;width:100%;height:100%;border-radius:999px;background:transparent;color:#7138ed;font:500 11px system-ui,sans-serif}
    .speed-menu{display:none;align-items:center;gap:3px;width:100%;height:28px;min-width:0}
    .speed-menu button{flex:1;min-width:0;height:26px;border-radius:999px;background:transparent;color:#7138ed;font-size:10px;white-space:nowrap}
    .speed-menu button:hover{background:#e1d4fa}.speed-menu button[aria-pressed="true"]{background:#7138ed;color:white}
    .player.choosing > :not(.speed-menu){display:none}.player.choosing .speed-menu{display:flex}
    .speed-menu .close-speed{flex:0 0 18px;font-size:15px}
    #play{order:4} #seek{order:3} #time{order:2} .speed-wrap{order:1}

    input{appearance:none;flex:1;min-width:12px;width:0;height:4px;border-radius:99px;background:linear-gradient(to right,#7138ed var(--progress,0%),#d9cdef var(--progress,0%));margin:0;cursor:pointer}
    input::-webkit-slider-thumb{appearance:none;width:5px;height:5px;border-radius:50%;background:#7138ed}input::-moz-range-thumb{width:8px;height:8px;border:0;border-radius:50%;background:#7138ed}
    output{font-size:11px;font-variant-numeric:tabular-nums;white-space:nowrap}button:hover{filter:brightness(.96)}:focus-visible{outline:2px solid #7138ed;outline-offset:1px}
    </style></head><body><audio id="audio" preload="metadata" src="data:audio/mpeg;base64,""" + audio + '"' + """></audio>
    <div class="player"><button id="play" aria-label="Play" title="Play"></button>
    <input id="seek" type="range" min="0" max="100" step="0.1" value="0" aria-label="Playback position">
    <output id="time">0:00</output><div class="speed-wrap"><svg viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="1.5"><path d="m3 4.5 3 3 3-3"/></svg><button id="speed" aria-label="Playback speed" aria-expanded="false"><span id="speed-label">1×</span></button></div><div class="speed-menu" role="group" aria-label="Choose playback speed"><button data-rate="0.75" aria-pressed="false">0.75×</button><button data-rate="1" aria-pressed="true">1×</button><button data-rate="1.25" aria-pressed="false">1.25×</button><button data-rate="1.5" aria-pressed="false">1.5×</button><button data-rate="2" aria-pressed="false">2×</button><button class="close-speed" aria-label="Close speed choices">×</button></div></div>
    <script>
    const audio=document.getElementById('audio'), play=document.getElementById('play'), seek=document.getElementById('seek'), time=document.getElementById('time'), speed=document.getElementById('speed');

    function update(){const t=Math.floor(audio.currentTime||0);time.textContent=Math.floor(t/60)+':'+String(t%60).padStart(2,'0');seek.value=Number.isFinite(audio.duration)&&audio.duration>0?100*audio.currentTime/audio.duration:0;seek.style.setProperty('--progress',seek.value+'%');}
    function state(){const paused=audio.paused||audio.ended;play.innerHTML=paused?'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7"><circle cx="12" cy="12" r="9"/><path d="M10 8.5 15 12 10 15.5Z" fill="currentColor" stroke="none"/></svg>':'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7"><circle cx="12" cy="12" r="9"/><path d="M10 8v8m4-8v8"/></svg>';play.title=paused?'Play':'Pause';play.setAttribute('aria-label',play.title);update();}
    play.addEventListener('click',()=>{if(audio.paused||audio.ended){audio.play().catch(()=>{time.textContent='Error';});}else audio.pause();});
    seek.addEventListener('input',()=>{if(Number.isFinite(audio.duration))audio.currentTime=Number(seek.value)*audio.duration/100;});
    const player=document.querySelector('.player'), choices=[...document.querySelectorAll('[data-rate]')];
    function closeSpeed(){player.classList.remove('choosing');speed.setAttribute('aria-expanded','false');speed.focus({preventScroll:true});}
    speed.addEventListener('click',()=>{player.classList.add('choosing');speed.setAttribute('aria-expanded','true');(choices.find(b=>b.getAttribute('aria-pressed')==='true')||choices[0]).focus();});
    choices.forEach(button=>button.addEventListener('click',()=>{audio.playbackRate=Number(button.dataset.rate);document.getElementById('speed-label').textContent=button.textContent;choices.forEach(b=>b.setAttribute('aria-pressed',String(b===button)));closeSpeed();}));
    document.querySelector('.close-speed').addEventListener('click',closeSpeed);
    document.addEventListener('keydown',e=>{if(e.key==='Escape'&&player.classList.contains('choosing'))closeSpeed();});
    for(const event of ['play','pause','ended','loadedmetadata','timeupdate','seeked'])audio.addEventListener(event,state);state();
    </script></body></html>"""

    if not highlight_words:
        return document
    transcript = _transcript_html(result)
    timings = json.dumps([[w.start, w.end] for w in result.words])
    document = document.replace('</style>', """
    html,body{height:auto;min-height:0}body{display:flex;flex-direction:column;gap:12px;padding:0 0 0;overflow:auto}
    .transcript{flex:0 0 auto;min-height:0;max-height:340px;overflow:auto;white-space:pre-wrap;overflow-wrap:anywhere;
      font:16px/1.8 Arial,sans-serif;color:#202034;background:#f8f6fc;border:1px solid #ebe8f1;
      border-radius:14px;padding:12px 14px;text-align:left}
    .transcript .active{background:#e5d6ff;color:#5925c7;border-radius:4px}
    .player{flex:none;width:min(240px,100%);align-self:flex-end;margin-bottom:0}
    </style>""", 1)
    document = document.replace('<div class="player">',
        '<div class="transcript" dir="ltr">' + transcript + '</div><div class="player">', 1)
    highlight_script = """
    // Resize only this HTML iframe, not the vocabulary mini players.
    function fitFrame(){
      const height = Math.ceil(document.body.getBoundingClientRect().height);
      try {
        const frame = window.frameElement;
        if(frame && height > 0 && frame.style.height !== height + 'px'){
          frame.style.setProperty('height', height + 'px', 'important');
          // Streamlit can reserve the original height on the element wrapper.
          const wrapper = frame.closest('[data-testid="stElementContainer"]');
          if(wrapper){
            wrapper.style.setProperty('height', 'auto', 'important');
            wrapper.style.setProperty('min-height', '0', 'important');
          }
        }
      } catch (_) { /* Keep the initial scrollable iframe as fallback. */ }
    }
    if(typeof ResizeObserver !== 'undefined'){
      const observer = new ResizeObserver(fitFrame);
      observer.observe(document.body);
    }
    window.addEventListener('resize', fitFrame);
    window.addEventListener('load', fitFrame);
    requestAnimationFrame(fitFrame);
    const times = TIMINGS;
    let activeWord = -1, highlightFrame = null;
    function highlight(){
      const next = audio.ended ? -1 : times.findIndex(([s,e])=>audio.currentTime>=s&&audio.currentTime<e);
      if(next===activeWord)return;
      if(activeWord>=0)document.getElementById('w'+activeWord)?.classList.remove('active');
      if(next>=0){
        const word=document.getElementById('w'+next);
        word?.classList.add('active');
        const panel=document.querySelector('.transcript');
        if(word){const w=word.getBoundingClientRect(),p=panel.getBoundingClientRect();
          if(w.bottom>p.bottom||w.top<p.top)panel.scrollTop+=w.top-p.top-panel.clientHeight/3;}
      }
      activeWord=next;
    }
    function highlightTick(){highlight();highlightFrame=audio.paused||audio.ended?null:requestAnimationFrame(highlightTick);}
    audio.addEventListener('play',()=>{if(highlightFrame===null)highlightTick();});
    for(const event of ['pause','seeked','timeupdate','ended'])audio.addEventListener(event,highlight);
    """.replace('TIMINGS', timings)
    return document.replace('</script>', highlight_script + '</script>', 1)
