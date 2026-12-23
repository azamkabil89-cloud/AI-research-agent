import os
from datetime import date
from typing import Type

from crewai import Agent, Crew, LLM, Process, Task
from crewai.tools import BaseTool
from ddgs import DDGS
from pydantic import BaseModel, Field


class SearchInput(BaseModel):
    query: str = Field(..., description="Search query for the research topic.")


class DuckDuckGoSearchTool(BaseTool):
    name: str = "DuckDuckGo Web Search"
    description: str = (
        "Search the public web using DuckDuckGo. Returns result titles, "
        "short snippets, and source URLs."
    )
    args_schema: Type[BaseModel] = SearchInput

    def _run(self, query: str) -> str:
        try:
            results = DDGS().text(query, max_results=6)
            if not results:
                return "No search results were returned."

            lines = []
            for number, item in enumerate(results, start=1):
                lines.append(
                    f"Result {number}\\n"
                    f"Title: {item.get('title', 'Untitled')}\\n"
                    f"URL: {item.get('href', '')}\\n"
                    f"Snippet: {item.get('body', '')}"
                )
            return "\\n\\n".join(lines)
        except Exception as exc:
            return f"Search failed: {exc}"


def run_research(topic: str, groq_api_key: str) -> str:
    if not topic.strip():
        raise ValueError("Research topic cannot be empty.")
    if not groq_api_key.strip():
        raise ValueError("Groq API key is missing.")

    os.environ["GROQ_API_KEY"] = groq_api_key.strip()

    llm = LLM(
        model="groq/openai/gpt-oss-120b",
        temperature=0.4,
        max_tokens=8192,
    )

    researcher = Agent(
        role="Research Analyst",
        goal=(
            "Research the user's topic using web search, evaluate the available "
            "evidence, and write a clear, balanced report with source URLs."
        ),
        backstory=(
            "You are a careful research analyst. You distinguish verified facts "
            "from uncertainty, prefer authoritative sources, and never invent "
            "citations, statistics, or URLs."
        ),
        llm=llm,
        tools=[DuckDuckGoSearchTool()],
        allow_delegation=False,
        max_iter=10,
        verbose=False,
    )

    task = Task(
        description=(
            "Research this topic: {topic}\\n"
            "Today's date: {current_date}\\n\\n"
            "Use the DuckDuckGo search tool several times with different "
            "focused queries. Prefer government, university, peer-reviewed, "
            "and primary sources where available. Search results provide "
            "snippets, so do not claim to have read full pages unless their "
            "contents were actually retrieved. Do not fabricate facts or "
            "references. If evidence is limited or conflicting, say so.\\n\\n"
            "Write a useful Markdown report with these sections:\\n"
            "# Research Report\\n"
            "## Executive Summary\\n"
            "## Introduction\\n"
            "## Background\\n"
            "## Key Findings\\n"
            "## Analysis\\n"
            "## Challenges and Limitations\\n"
            "## Conclusion\\n"
            "## References\\n\\n"
            "In References, include only URLs returned by the search tool. "
            "For each source, include its title and URL. Use clear, professional "
            "English and avoid unsupported claims."
        ),
        expected_output=(
            "A structured Markdown research report with an executive summary, "
            "introduction, background, findings, analysis, limitations, "
            "conclusion, and a list of genuine source URLs."
        ),
        agent=researcher,
    )

    crew = Crew(
        agents=[researcher],
        tasks=[task],
        process=Process.sequential,
        verbose=False,
    )

    result = crew.kickoff(
        inputs={
            "topic": topic,
            "current_date": date.today().isoformat(),
        }
    )
    return getattr(result, "raw", None) or str(result)
