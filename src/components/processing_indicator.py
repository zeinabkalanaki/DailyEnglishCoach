from pathlib import Path
import time
import streamlit.components.v1 as components

CSS_PATH = Path(__file__).resolve().parents[2] / "static" / "css" / "processing_indicator.css"

STAGES = ("Translation", "Vocabulary", "Saving")
MESSAGES = (
    "Translating your diary into natural English...",
    "Discovering useful English expressions...",
    "Saving your personalized lesson...",
)
PROGRESS_MESSAGES = {
    "در حال ترجمه خاطرات به انگلیسی...": 0,
    "در حال استخراج و آموزش عبارات انگلیسی...": 1,
    "در حال ذخیره اطلاعات در دیتابیس...": 2,
}

class ProcessingIndicator:
    def __init__(self, placeholder):
        self.placeholder = placeholder
        self.started_at = time.perf_counter()
        self.css = CSS_PATH.read_text(encoding="utf-8")

    def update(self, message: str) -> None:
        stage = PROGRESS_MESSAGES.get(message)
        if stage is not None:
            self.render(stage)

    def render(self, stage: int = 0) -> None:
        elapsed = time.perf_counter() - self.started_at
        steps = "".join(
            f'<div class="dp-step {"done" if i < stage else "current" if i == stage else ""}">'
            f'<b>{"✓" if i < stage else i + 1}</b>{label}</div>'
            for i, label in enumerate(STAGES)
        )
        html = f"""<!doctype html><html lang="en"><head>
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <style>{self.css}</style></head><body>
        <div class="dp" role="status">
          <div class="dp-top">
            <div class="dp-icon"><div class="dp-spinner"></div></div>
            <div class="dp-copy"><div class="dp-title">Creating your English lesson</div>
            <div class="dp-sub">{MESSAGES[stage]}</div></div>
            <div class="dp-clock"><div id="elapsed">00:00</div><div class="dp-sub">Elapsed time</div></div>
          </div>
          <div class="dp-track" aria-hidden="true"><span></span></div>
          <div class="dp-steps">{steps}</div>
        </div>
        <script>
        const initial = {elapsed:.6f};
        const started = performance.now();
        function tick() {{
            const seconds = Math.floor(initial + (performance.now()-started)/1000);
            document.getElementById("elapsed").textContent =
                String(Math.floor(seconds/60)).padStart(2,"0") + ":" +
                String(seconds%60).padStart(2,"0");
        }}
        tick(); setInterval(tick, 250);
        </script></body></html>"""
        with self.placeholder.container():
            components.html(html, height=174, scrolling=False)

    def clear(self) -> None:
        self.placeholder.empty()
