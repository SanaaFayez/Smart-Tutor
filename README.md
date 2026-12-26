# SmartTutor · ICT Learning Assistant

**Sanaa Fayez Ismail** | Python · Streamlit · OpenAI SDK · SerpAPI

SmartTutor extends my original ICT learning assistant coursework into a reproducible educational prototype. It supports two distinct workflows: finding learning resources from a question and generating an interactive multiple-choice quiz.

## Features

- **Resource search:** transforms a student question into a search-friendly query and returns a short list of resource links.
- **Quiz practice:** produces a structured four-option question, checks the selected answer, and explains the answer.
- **Offline demonstration:** runs without API keys, network calls to AI/search providers, or paid usage. Four ICT topics (Python, SQL, Networking, Git) use explicitly labeled, hand-authored fixtures.
- **Optional live integration:** OpenAI SDK for search-query generation and quiz generation; SerpAPI for resource discovery. Live mode is disabled by default.
- **Reliability:** input validation, quiz schema validation, deduplicated HTTPS links, bounded requests with timeouts, and safe user-facing failure messages.
- **Testing:** deterministic workflow tests, mocked provider tests and Streamlit AppTest UI tests.

## Architecture

```text
                         Streamlit UI
                               |
               +---------------+---------------+
               |                               |
          Search workflow                  Quiz workflow
               |                               |
         Validate question                  Validate topic
               |                               |
         Generate search query              Generate quiz JSON
               |                               |
         Search provider                    Validate schema
               |                               |
         Filter resource links              Render options
               |                               |
         Display query & results            Check answer & feedback

          Offline fixtures OR explicitly enabled live providers
```

This is a multi-step LLM/API integration design, not a vector-retrieval RAG system or an autonomous agent. Live search results are displayed as links, not fetched webpage contents or independently verified facts.

## Run locally (Windows)

Requires Python 3.12. Extract the source ZIP or clone the repository, then open Command Prompt in the project folder.

```cmd
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run streamlit_app.py
```

Open http://localhost:8501. Use these example inputs:

| Resource question | Quiz topic |
|---|---|
| How do Python lists work? | Python |
| How do SQL joins work? | SQL |
| What is DNS? | Networking |
| How does Git commit work? | Git |

The default mode uses curated examples only. Clicking a resource opens its external website; the app does not retrieve its contents.

On Linux/macOS, use `python3 -m venv .venv` and `.venv/bin/python` for the subsequent commands.

## Tests

```cmd
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

**Verified: 20 automated tests passed.** The local Streamlit server also returned healthy status and HTTP 200. The automated tests exercise offline topics, unknown inputs, question validation, quiz answer checking, invalid schemas, link filtering, mocked AI and search providers, provider failures, live configuration gates, Streamlit resource and quiz interactions, and SDK client construction. **No live API requests are made during testing.**

## Optional live mode (not required for the demo)

Live mode is an opt-in local development feature. You must already have authorized provider accounts and access to a compatible OpenAI chat-completions model supporting JSON output. Set these four environment variables locally, replacing the placeholder values with your own credentials and model:

```cmd
set SMARTTUTOR_ENABLE_LIVE=1
set "OPENAI_API_KEY=YOUR_KEY_HERE"
set "SERPAPI_API_KEY=YOUR_KEY_HERE"
set "OPENAI_MODEL=YOUR_COMPATIBLE_MODEL"
.\.venv\Scripts\python.exe -m streamlit run streamlit_app.py
```

Choose **Live providers** from the sidebar. Do not commit keys, paste them into chat, or enter private student information. Live calls can incur charges; generated search queries may be passed to the search provider. The demo is not a live-service performance benchmark. Live requests were not executed during portfolio testing; provider calls were verified with test doubles, and the SDK client was constructed locally.

## Project structure

```text
streamlit_app.py       # UI, session state and interaction
utils/tutor_bot.py     # Workflows, validation, provider adapters
utils/fixtures.py      # Hand-authored offline demo content
utils/__init__.py
tests/test_tutor.py    # Workflow and mocked provider tests
tests/test_ui.py       # Streamlit AppTest scenarios
.streamlit/config.toml # Local server and theme, telemetry disabled
requirements.txt
.gitignore
```

## Responsible use & limitations

- Use fictional or general ICT questions, never real student records or credentials.
- Offline responses are fixtures, not AI-generated answers or current search results. Unsupported topics return a clear message rather than fabricating results.
- In live mode, returned links and generated quizzes can be inaccurate or inappropriate. Teachers should review materials before using them with students. Input handling and output validation do not establish complete safety or factual correctness.
- The project does not claim vector RAG, autonomous agents, learner analytics, production deployment, or measured real-world learning gains.

## Documentation

- [OpenAI Python API reference](https://developers.openai.com/api/reference/python)
- [SerpAPI search API](https://serpapi.com/search-api)
- [Streamlit app testing](https://docs.streamlit.io/develop/concepts/app-testing)

This separate portfolio version was adapted from the original SmartTutor coursework with AI-assisted development and new test coverage.
