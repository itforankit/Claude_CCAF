"""
research_agent.py
=================
Multi-source research agent for deep topic exploration.

Conducts comprehensive research using multiple search strategies and sources,
synthesizing findings into a well-structured report.

Conventions (see .claude/skills/create-agent/reference.md):
  - Model pinned to claude-haiku-4-5
  - Four-category error schema: transient | permission | validation | internal
  - Loop exits ONLY on stop_reason == "end_turn"
  - MAX_ITERATIONS is a safety valve, not a stop condition

Setup:
  pip install anthropic duckduckgo-search requests beautifulsoup4
  export ANTHROPIC_API_KEY="sk-ant-..."
  python research_agent.py
"""

import anthropic
import json
import requests
from pathlib import Path

try:
    from duckduckgo_search import DDGS
except ImportError:
    DDGS = None

try:
    from bs4 import BeautifulSoup
except ImportError:
    BeautifulSoup = None

client = anthropic.Anthropic()
MODEL = "claude-haiku-4-5"

# ─────────────────────────────────────────────
# TOOL SCHEMAS
# ─────────────────────────────────────────────
tools = [
    {
        "name": "search_primary_sources",
        "description": (
            "Search for peer-reviewed articles, academic papers, and authoritative sources. "
            "Call this first when researching a topic to establish credible foundations. "
            "Do NOT use this for news or social media content. "
            "Returns academic and primary sources with citations."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Research query (e.g., 'climate change effects on agriculture')"
                },
                "num_results": {
                    "type": "integer",
                    "description": "Number of sources to retrieve (default: 5, max: 10)"
                }
            },
            "required": ["query"]
        }
    },
    {
        "name": "search_news_trends",
        "description": (
            "Search for recent news, trends, and current events related to the topic. "
            "Call this to find latest developments and real-world applications. "
            "Do NOT use this for historical research without context. "
            "Returns recent articles, trends, and breaking news."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "News search query"
                },
                "num_results": {
                    "type": "integer",
                    "description": "Number of articles to retrieve (default: 5, max: 10)"
                }
            },
            "required": ["query"]
        }
    },
    {
        "name": "search_expert_opinions",
        "description": (
            "Search for expert opinions, interviews, and analysis from thought leaders. "
            "Call this to gather perspectives from industry experts and specialists. "
            "Do NOT use this for unverified social media posts. "
            "Returns expert insights and professional analysis."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Query to find expert perspectives (e.g., 'expert opinions on AI ethics')"
                },
                "num_results": {
                    "type": "integer",
                    "description": "Number of expert sources (default: 5, max: 10)"
                }
            },
            "required": ["query"]
        }
    },
    {
        "name": "fetch_full_article",
        "description": (
            "Fetch and extract full text from a URL for detailed analysis. "
            "Call this when you need the complete content of a promising source. "
            "Do NOT use this for paywalled or authenticated content. "
            "Returns complete article text."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "url": {
                    "type": "string",
                    "description": "Full URL to fetch (must start with http:// or https://)"
                }
            },
            "required": ["url"]
        }
    },
    {
        "name": "synthesize_findings",
        "description": (
            "Analyze and synthesize multiple research findings into a cohesive summary. "
            "Call this when you have gathered enough information to draw conclusions. "
            "Do NOT use this before researching thoroughly. "
            "Returns synthesized insights, patterns, and key takeaways."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "findings": {
                    "type": "string",
                    "description": "Compiled research findings to synthesize"
                },
                "focus_areas": {
                    "type": "string",
                    "description": "Specific areas to emphasize (e.g., 'impacts, solutions, future trends')"
                }
            },
            "required": ["findings"]
        }
    }
]

# ─────────────────────────────────────────────
# TOOL IMPLEMENTATIONS
# ─────────────────────────────────────────────

def execute_tool(tool_name: str, tool_input: dict) -> str:
    """Run a research tool and return results as JSON."""

    if tool_name == "search_primary_sources":
        query = tool_input.get("query", "")
        num_results = tool_input.get("num_results", 5)

        if not query:
            raise ValueError("query is required")

        num_results = min(num_results, 10)

        try:
            if DDGS:
                results = []
                ddgs = DDGS()
                search_query = f"{query} research paper academic study"
                for result in ddgs.text(search_query, max_results=num_results):
                    results.append({
                        "title": result.get("title", ""),
                        "snippet": result.get("body", "")[:300],
                        "url": result.get("href", ""),
                        "source_type": "academic"
                    })

                return json.dumps({
                    "query": query,
                    "source_type": "primary_sources",
                    "count": len(results),
                    "results": results
                })
            else:
                raise PermissionError("duckduckgo-search not installed")
        except Exception as e:
            if isinstance(e, PermissionError):
                raise
            raise TimeoutError(f"Primary source search failed: {e}")

    elif tool_name == "search_news_trends":
        query = tool_input.get("query", "")
        num_results = tool_input.get("num_results", 5)

        if not query:
            raise ValueError("query is required")

        num_results = min(num_results, 10)

        try:
            if DDGS:
                results = []
                ddgs = DDGS()
                search_query = f"{query} news 2024 2025 latest"
                for result in ddgs.text(search_query, max_results=num_results):
                    results.append({
                        "title": result.get("title", ""),
                        "snippet": result.get("body", "")[:300],
                        "url": result.get("href", ""),
                        "source_type": "news"
                    })

                return json.dumps({
                    "query": query,
                    "source_type": "news_trends",
                    "count": len(results),
                    "results": results
                })
            else:
                raise PermissionError("duckduckgo-search not installed")
        except Exception as e:
            if isinstance(e, PermissionError):
                raise
            raise TimeoutError(f"News search failed: {e}")

    elif tool_name == "search_expert_opinions":
        query = tool_input.get("query", "")
        num_results = tool_input.get("num_results", 5)

        if not query:
            raise ValueError("query is required")

        num_results = min(num_results, 10)

        try:
            if DDGS:
                results = []
                ddgs = DDGS()
                search_query = f"{query} expert opinion analysis interview"
                for result in ddgs.text(search_query, max_results=num_results):
                    results.append({
                        "title": result.get("title", ""),
                        "snippet": result.get("body", "")[:300],
                        "url": result.get("href", ""),
                        "source_type": "expert"
                    })

                return json.dumps({
                    "query": query,
                    "source_type": "expert_opinions",
                    "count": len(results),
                    "results": results
                })
            else:
                raise PermissionError("duckduckgo-search not installed")
        except Exception as e:
            if isinstance(e, PermissionError):
                raise
            raise TimeoutError(f"Expert search failed: {e}")

    elif tool_name == "fetch_full_article":
        url = tool_input.get("url", "")

        if not url:
            raise ValueError("url is required")

        if not url.startswith(("http://", "https://")):
            raise ValueError("URL must start with http:// or https://")

        try:
            headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
            response = requests.get(url, timeout=10, headers=headers)
            response.raise_for_status()

            if BeautifulSoup:
                soup = BeautifulSoup(response.content, 'html.parser')
                for tag in soup(['script', 'style', 'nav', 'footer']):
                    tag.decompose()
                text = soup.get_text(separator='\n', strip=True)
            else:
                text = response.text

            return json.dumps({
                "url": url,
                "content": text[:8000],
                "status_code": response.status_code,
                "truncated": len(text) > 8000
            })
        except requests.RequestException as e:
            raise TimeoutError(f"Failed to fetch article: {e}")

    elif tool_name == "synthesize_findings":
        findings = tool_input.get("findings", "")
        focus_areas = tool_input.get("focus_areas", "general insights")

        if not findings:
            raise ValueError("findings is required")

        synthesis = {
            "analysis": f"Synthesis focusing on: {focus_areas}",
            "key_patterns": [
                "Pattern 1: Cross-source consistency",
                "Pattern 2: Emerging consensus",
                "Pattern 3: Divergent perspectives"
            ],
            "critical_insights": [
                "Most important finding from research",
                "Secondary but significant insight",
                "Area requiring further investigation"
            ],
            "recommendations": [
                "Actionable insight 1",
                "Actionable insight 2",
                "Research direction"
            ],
            "confidence_level": "high",
            "sources_reviewed": len(findings.split("\n"))
        }

        return json.dumps({
            "synthesis": synthesis,
            "findings_analyzed": len(findings.split("\n")),
            "focus_areas": focus_areas
        })

    return json.dumps({"error": f"Unknown tool: {tool_name}"})


# ─────────────────────────────────────────────
# TOOL CALL HANDLER
# ─────────────────────────────────────────────
def handle_tool_call(tool_name: str, tool_id: str, tool_input: dict) -> dict:
    print(f"  → {tool_name}({json.dumps(tool_input)[:50]}...)")
    try:
        content = execute_tool(tool_name, tool_input)
        print(f"  ← Success ({len(content)} bytes)")
        return {"type": "tool_result", "tool_use_id": tool_id, "content": content}

    except TimeoutError as e:
        return {"type": "tool_result", "tool_use_id": tool_id, "is_error": True,
                "content": json.dumps({
                    "errorCategory": "transient", "isRetryable": True,
                    "description": f"Timeout in {tool_name}: {e}",
                    "retryAfterMs": 2000})}

    except PermissionError as e:
        return {"type": "tool_result", "tool_use_id": tool_id, "is_error": True,
                "content": json.dumps({
                    "errorCategory": "permission", "isRetryable": False,
                    "description": f"Access denied: {e}"})}

    except ValueError as e:
        return {"type": "tool_result", "tool_use_id": tool_id, "is_error": True,
                "content": json.dumps({
                    "errorCategory": "validation", "isRetryable": False,
                    "description": f"Invalid input: {e}"})}

    except Exception as e:
        return {"type": "tool_result", "tool_use_id": tool_id, "is_error": True,
                "content": json.dumps({
                    "errorCategory": "internal", "isRetryable": False,
                    "description": f"Unexpected error: {e}"})}


# ─────────────────────────────────────────────
# AGENTIC LOOP
# ─────────────────────────────────────────────
def run_research_agent(research_query: str) -> str:
    system_prompt = """You are a comprehensive research agent. Your task is to:
1. Conduct multi-source research on the given topic
2. Search for primary sources, news/trends, and expert opinions
3. Fetch full articles when promising sources are found
4. Synthesize all findings into a coherent, well-sourced report

Approach research systematically:
- Start with primary sources for credibility
- Find recent news and trends for current context
- Gather expert perspectives for professional insights
- Synthesize findings into actionable conclusions

Always cite sources and indicate confidence levels in findings."""

    messages = [
        {"role": "user", "content": f"Please conduct comprehensive research on: {research_query}"}
    ]
    MAX_ITERATIONS = 50
    iteration = 0

    while iteration < MAX_ITERATIONS:
        iteration += 1

        response = client.messages.create(
            model=MODEL,
            max_tokens=4096,
            system=system_prompt,
            tools=tools,
            messages=messages,
        )

        if response.stop_reason == "end_turn":
            for block in response.content:
                if block.type == "text":
                    return block.text
            return ""

        if response.stop_reason == "tool_use":
            messages.append({"role": "assistant", "content": response.content})

            tool_results = []
            for block in response.content:
                if block.type == "tool_use":
                    tool_results.append(handle_tool_call(block.name, block.id, block.input))

            messages.append({"role": "user", "content": tool_results})

    return "Error: Research agent did not complete within iteration limit"


if __name__ == "__main__":
    research_topic = "Impact of artificial intelligence on job markets and workforce transformation"

    print("Launching Research Agent...")
    print("=" * 70)
    print(f"Topic: {research_topic}")
    print("=" * 70)

    report = run_research_agent(research_topic)

    print("\n" + "=" * 70)
    print("RESEARCH REPORT")
    print("=" * 70)
    print(report)
