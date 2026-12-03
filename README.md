# DailyEnglishCoach

**Personal AI Language Coach — turn everyday experiences into English lessons.**
**Version 1.0.0 — First MVP Release (Streamlit Edition)**

English | [فارسی](README.fa.md)

![Version](https://img.shields.io/badge/version-1.0.0-7138ed) ![Python](https://img.shields.io/badge/Python-3.15.2-blue) ![Streamlit](https://img.shields.io/badge/UI-Streamlit-red) ![Ollama](https://img.shields.io/badge/Runtime-Ollama-black) ![Gemma](https://img.shields.io/badge/Model-Gemma%204%20E2B-7138ed) ![SQLite](https://img.shields.io/badge/Database-SQLite-1674a5)

## Overview

DailyEnglishCoach is a personalized English learning application for Persian-speaking learners. Instead of memorizing unrelated vocabulary, learners write about their own lives in Persian and receive English translations and contextual vocabulary lessons.

The project evolved from a Persian translation application developed during an LLMOps course into an independent, layered AI application. The current version is a local, single-learner MVP.

## Features

- **Daily diary:** date-based Persian entries and natural English translations.
- **CEFR-aware translation:** self-selected A1–C2 level and optional Challenge Mode targeting the next level (up to C2).
- **Vocabulary learning:** collocations, idioms and phrasal verbs, with Persian meanings, explanations, source sentences and examples.
- **Pronunciation practice:** English audio using Edge TTS, voice and playback controls, and word-level highlighting.
- **Learning dashboard:** activity statistics, streaks and learning progress.
- **Vocabulary library and history:** revisit saved expressions and diary lessons.
- **Local AI:** Ollama with `gemma4:e2b`; no cloud LLM API key required for the default configuration.
- **Processing feedback:** translation, vocabulary analysis and saving stages.

The selected CEFR level is a learner preference, not a certified placement-test result. AI-generated translations and vocabulary explanations may contain errors.

## Screenshots & demo

Actual MVP screenshots using sample entries. A video walkthrough has not yet been added.

### Dashboard

![Dashboard](static/images/screenshots/01-dashboard.webp)

### Daily diary

![Daily diary](static/images/screenshots/02-daily-diary.webp)

### Live AI processing

![Live AI processing](static/images/screenshots/03-ai-processing.webp)

### English translation and pronunciation

![English translation and pronunciation](static/images/screenshots/04-english-translation.png)

### Contextual vocabulary lesson

![Contextual vocabulary lesson](static/images/screenshots/05-vocabulary-learning.webp)

### Vocabulary library

![Vocabulary library](static/images/screenshots/06-vocabulary-library.webp)

### Diary history

![Diary history](static/images/screenshots/07-diary-history.webp)

### CEFR and Challenge Mode

![CEFR and Challenge Mode](static/images/screenshots/08-learning-settings.webp)

## Technology stack

| Layer | Technology |
| --- | --- |
| Interface | Streamlit, CSS, HTML, JavaScript |
| Application | Python 3.15 |
| LLM runtime | Ollama, Gemma (`gemma4:e2b`) |
| Structured output | Pydantic schemas and validation |
| Storage | SQLite, repository pattern |
| Speech | Edge TTS |
| Typography | Vazirmatn |
| Reliability | Logging, retry logic, validation and test scripts |

## AI model & inference

| Specification | Configuration |
| --- | --- |
| Model family | Google Gemma 4 |
| Ollama model identifier | `gemma4:e2b` |
| Runtime | Ollama |
| Inference | Local |
| Prompt engineering | Task-specific system prompts for translation and expression extraction |
| Structured output | JSON and Pydantic validation |
| Speech synthesis | Microsoft Edge TTS (separate online service) |

### Why E2B?

The smaller model was selected to reduce computational overhead on resource-constrained hardware compared with larger models. The default configuration requires no cloud LLM API key and does not send diary text to a cloud LLM during inference. Processing speed and output quality depend on hardware, input length and model behavior.

The application integrates a pretrained model; it does not train or fine-tune the LLM. Its engineering focus is prompt design, model integration, structured-output validation and layered application architecture. Translation and expression classification can contain errors, and a CEFR target does not guarantee the actual difficulty of generated text. Speech synthesis requires internet access and sends requested text to an external service.

## Architecture

```mermaid
flowchart TD
    UI[Streamlit UI] --> D[Diary Service]
    D --> P[Profile Service / CEFR]
    D --> T[Translation Service]
    D --> V[Vocabulary Service]
    T --> O[Ollama / Gemma]
    V --> O
    V --> S[Structured output and validation]
    D --> R[Repositories]
    P --> R
    R --> DB[(SQLite)]
    UI --> A[Speech Service / Edge TTS]
    UI --> R
```

The diary service reads the learner profile, translates the Persian entry, analyzes the English translation and saves the diary and its expressions using a shared database connection. The database context commits successful operations and rolls back on exceptions.

The codebase also contains CEFR descriptors, text-difficulty assessment components, evaluation scripts, expression normalization and evidence validation. These components do not imply that automatic learner-level assessment is active in the diary workflow.

## Project structure

```text
DailyEnglishCoach/
├── src/
│   ├── components/     # Reusable UI and audio components
│   ├── constants/      # CEFR descriptors
│   ├── core/           # Logging, exceptions, retry
│   ├── database/       # SQLite and repositories
│   ├── models/         # Domain and learning models
│   ├── prompts/        # LLM instructions
│   ├── schemas/        # Structured output validation
│   ├── services/       # Application logic
│   ├── utilities/      # NLP-related helpers and validation
│   └── views/          # Streamlit pages
├── evaluations/       # Model evaluation scripts
├── test/              # Test scripts
├── static/            # CSS, fonts and images
├── .streamlit/        # UI configuration
├── dt_lm.py           # Course utility
├── dt_ollama.py       # Course utility, adapted for this project
├── dt_utility.py      # Course utility
├── .gitignore
├── .gitattributes
├── LICENSE
├── requirements.lock.txt
├── requirements.3.15.txt
├── streamlit_app.py
├── README.md
└── README.fa.md
```

## Installation and execution

Prerequisites: Python 3.15, Git and [Ollama](https://ollama.com/). The following commands target Windows PowerShell, from the project root after obtaining the source.

```powershell
py -3.15 -m venv .venv.3.15
.\.venv.3.15\Scripts\Activate.ps1
python -m pip install -r requirements.lock.txt
ollama pull gemma4:e2b
python -m streamlit run streamlit_app.py --server.address 127.0.0.1
```

Ensure Ollama is running before starting Streamlit. Open the local URL printed in the terminal (normally `http://localhost:8501`). If PowerShell activation is restricted, use the virtual environment's `python.exe` directly.

The database is initialized automatically at `data/daily_english_coach.db`. Inference speed depends on the available hardware. The release environment was tested on Windows with Python 3.15.2 and Ollama 0.40.18. `requirements.3.15.txt` pins the six direct dependencies; `requirements.lock.txt` records all 54 packages from the clean release environment. The lock file is a Windows-tested version snapshot, not a hash-verified or cross-platform lock.

## Direct dependencies

| Package | Version | Purpose |
| --- | --- | --- |
| streamlit | `1.68.0` | UI |
| ollama | `0.6.4` | Local LLM client |
| edge-tts | `7.4.2` | Speech synthesis |
| pydantic | `2.14.4` | Schema validation |
| httpx | `0.29.0` | HTTP client |
| rich | `15.0.0` | Terminal output |

## Testing and evaluation

The `test/` directory contains checks for repositories, translation, vocabulary, CEFR utilities, schemas, retry behavior and other components. For example, from the project root:

```powershell
python -m test.test_retry
python -m test.test_cefr_utility
```

### MVP verification — 3 December 2026

| Check | Result |
| --- | --- |
| Clean Windows environment installation and pip check | Passed |
| Dependency and core service imports | Passed |
| Selected model-independent test modules | 14/14 passed |
| Basic live LLM integration (translation and vocabulary) | 2/2 passed |
| Automated database and repository tests (isolated temporary databases) | 8/8 passed |
| Manual UI acceptance checks | 29/29 passed |
| README image references | 16/16 resolved locally |
| pip-audit 2.10.1 on the lock file | No known vulnerabilities reported; exit code 0 |

These are selected checks, not full-suite coverage or a comprehensive security assessment. The audit covers known vulnerabilities in the pinned Python dependencies at the time of scanning; package hashes, other operating systems and Ollama itself were not audited.


**Database test safety:** The `test.test_database` and `test.test_repositories` modules use a shared isolated database test fixture. Each test creates its own temporary SQLite database, initializes the schema, and automatically cleans up the temporary resources after execution.

The eight automated tests cover schema initialization, idempotent initialization, transaction commit, transaction rollback, foreign key enforcement, cascade deletion, repository round-trip operations, and initial user profile validation.

All eight tests passed in 3.432 seconds in the clean release environment. The SHA256 hash of the application database was identical before and after the test run, confirming that its file contents remained unchanged.

Run the isolated database tests from the project root:

```bash
python -m unittest test.test_database test.test_repositories -v
```

These database tests do not require a running Ollama instance. Some other tests require Ollama. Model output quality and latency vary; the live tests do not establish linguistic accuracy or a performance guarantee.


## Privacy and data storage

Diary text, translations and learning records are stored in local SQLite. The default LLM inference uses local Ollama. Edge TTS requires internet access and sends text to an external speech service when audio is requested. This is therefore not a fully offline application. Local databases, logs and virtual environments are excluded from Git; do not publish personal diary data or credentials. The MVP is intended for local use, not public multi-user hosting.

## Roadmap

- [ ] React + TypeScript frontend and FastAPI backend
- [ ] spaCy integration for linguistic analysis
- [ ] Grammar lessons and writing correction
- [ ] Interactive exercises and spaced repetition
- [ ] Improved learner assessment and progress tracking
- [ ] Automated testing and deployment improvements

## Developer & acknowledgments

**Zeinab Kalanaki** — Software Developer, Tehran, Iran.

This project was developed as part of my LLMOps learning journey at Samatec, combining software engineering, prompt engineering and local AI application development.

Special thanks to my instructor **Dariush Tasdighi** for his guidance, educational resources and permission to publish the course code. The original `dt_lm.py`, `dt_ollama.py` and `dt_utility.py` modules were provided by him; `dt_ollama.py` has been adapted during development. Original authorship and attribution are retained.

The application uses the [Vazirmatn font](https://github.com/rastikerdar/vazirmatn). Its SIL Open Font License 1.1 and copyright notice are included in [static/fonts/OFL.txt](static/fonts/OFL.txt).

## License

**All Rights Reserved.** The original application code is made publicly viewable without a general license for reuse, modification or redistribution. See [LICENSE](LICENSE) for the copyright notice and third-party exceptions. The instructor’s original modules retain their separate ownership and are included with permission; the font remains under OFL 1.1. Other dependencies retain their respective licenses. This is not an open-source-licensed project.
