# AI Research Agent

A beginner-friendly, single-agent research application built with CrewAI,
Groq, DuckDuckGo search, and Streamlit.

## Features

- One CrewAI research agent and one research task
- Groq model: `openai/gpt-oss-120b`
- DuckDuckGo web search
- Structured Markdown research reports
- Download reports as `.md` files

## Project files

- `app.py` — Streamlit user interface
- `agent.py` — CrewAI agent and DuckDuckGo search tool
- `requirements.txt` — Python dependencies

## Deploy on Streamlit Community Cloud

1. Upload these files to a GitHub repository.
2. In Streamlit Community Cloud, create an app from that repository.
3. Set the main file path to `app.py`.
4. Select Python 3.12 in the advanced settings, if available.
5. Add the following under the app's Secrets:

```toml
GROQ_API_KEY = "your_groq_api_key"
```

6. Deploy the app.

Never commit your real API key to GitHub.

## Notes

DuckDuckGo search availability and rate limits can change. Search results
usually provide snippets rather than the full contents of webpages. Verify
important claims against the original sources before relying on the report.
Groq API usage is subject to the limits and pricing of your Groq account.
