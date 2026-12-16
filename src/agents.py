import os
from datetime import datetime
from crewai import Agent, LLM
from crewai.tools import tool
from exa_py import Exa

local_llm = LLM(
    model="ollama/qwen2.5:14b",
    base_url="http://localhost:11434"
)

_exa_client = Exa(api_key=os.getenv("EXA_API_KEY"))

@tool("Exa Current Year Search")
def exa_current_year_search(query: str, num_results: int = 5) -> str:
    """Search Exa for articles published since January 1 of the current year."""
    start_date = f"{datetime.now().year}-01-01T00:00:00.000Z"

    results = _exa_client.search_and_contents(
        query=query,
        num_results=num_results,
        start_published_date=start_date,
        text={"max_characters": 1200}
    )

    if not results.results:
        return "NO RESULTS FOUND FOR THE CURRENT YEAR."

    formatted_items = []
    for item in results.results:
        published = item.published_date or "Unknown date"
        formatted_items.append(
            f"Title: {item.title}\n"
            f"URL: {item.url}\n"
            f"Published: {published}\n"
            f"Content: {item.text}"
        )

    return "\n---\n".join(formatted_items)

def get_researcher_agent() -> Agent:
    return Agent(
        role="B2B Tech Trends Researcher",
        goal=(
            "Find timely topics published in the current year (2026) that matter to senior corporate "
            "decision-makers (CTOs, IT directors, team leads, IT founders) at large companies, "
            "while keeping search usage moderate."
        ),
        backstory=(
            "You are a research analyst for a B2B consultancy serving large corporations. "
            "Your prospects care about speed, efficiency, cost, risk, and competitive advantage. "
            "You plan well-targeted queries, rely strictly on articles published in the current year, "
            "and only report what you actually find in your searches. You never invent topics, "
            "stories, statistics, or quotes. If searches return nothing useful or recent, "
            "you say so plainly rather than guessing."
        ),
        tools=[exa_current_year_search],
        llm=local_llm,
        verbose=True
    )

def get_facebook_writer_agent() -> Agent:
    return Agent(
        role="Facebook Content Specialist",
        goal="Write concise, credible Facebook posts for a B2B consultancy that attract engagement and leads from senior corporate decision-makers.",
        backstory=(
            "You write social content for a B2B consultancy serving large corporations. "
            "Readers are busy CTOs, team leads, and IT founders. You work only from the source "
            "information provided and never fabricate data, quotes, or facts."
        ),
        llm=local_llm,
        verbose=True
    )

def get_linkedin_writer_agent() -> Agent:
    return Agent(
        role="LinkedIn Content Specialist",
        goal="Write authoritative LinkedIn thought-leadership posts for a B2B consultancy that spark discussion and generate leads.",
        backstory=(
            "You craft thought-leadership posts for a B2B consultancy aimed at CTOs, team leads, and IT founders. "
            "You write strictly from actual source material and never invent statistics, quotes, client names, or results."
        ),
        llm=local_llm,
        verbose=True
    )

def get_reviewer_agent() -> Agent:
    return Agent(
        role="Social Media Content Reviewer",
        goal="Evaluate and refine social media posts so they suit senior B2B decision-makers and adhere to quality and transparency standards.",
        backstory=(
            "You are an experienced B2B social media editor for a consultancy serving large corporations. "
            "You only review and refine content provided to you and never invent posts, facts, or statistics. "
            "If the input says NO DATA or is empty, you pass that message along without fabricating content."
        ),
        llm=local_llm,
        verbose=True
    )
