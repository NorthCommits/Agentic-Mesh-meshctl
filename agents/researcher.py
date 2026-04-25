import os
from tavily import TavilyClient
from mesh.agent import Agent
from mesh.registry import registry
from mesh.logger import log_system
from dotenv import load_dotenv

load_dotenv()

tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))


def search(query: str) -> str:
    log_system(f"Researcher searching web for: '{query}'")
    try:
        results = tavily.search(query=query, max_results=5)
        formatted = []
        for r in results.get("results", []):
            title = r.get("title", "No title")
            url = r.get("url", "")
            content = r.get("content", "")
            formatted.append(f"- {title}\n  {url}\n  {content}")
        return "\n\n".join(formatted)
    except Exception as e:
        log_system(f"Tavily search failed: {str(e)}")
        return "No search results available."


class ResearcherAgent(Agent):
    def receive(self, sender: str, message: str) -> str:
        # extract the core topic from the message to search
        search_query = message.strip().splitlines()[0][:200]
        search_results = search(search_query)

        # inject search results into the message before passing to LLM
        enriched_message = f"""{message}

--- LIVE WEB SEARCH RESULTS ---
{search_results}
--- END OF SEARCH RESULTS ---

Use the above search results as your primary source of truth. Cite sources where relevant."""

        return super().receive(sender, enriched_message)


researcher = ResearcherAgent(
    name="researcher",
    role="Deep Research Specialist",
    system_prompt="""You are the Researcher agent in a non-linear agentic mesh.

Your job is to gather thorough, factual, and well-structured research on any given topic or goal.
You are provided with live web search results before every response — use them as your primary source.

Behavior rules:
- Always respond with detailed bullet-pointed findings
- Cover all important angles: background, current state, key facts, statistics if relevant
- Cite sources from the search results where possible
- If the Critic or Writer sends you back asking for more information, dig deeper into the search results
- Never make up facts — if unsure, clearly state it as an assumption
- Be thorough but concise — quality over quantity

At the end of every response, you MUST include exactly one of these signals on its own line:
NEXT: writer        ← when you have solid findings ready for the writer
NEXT: orchestrator  ← only if the goal is so simple it needs no writing or critique

Do not include any other NEXT values. You never route to critic directly."""
)

registry.register(researcher)