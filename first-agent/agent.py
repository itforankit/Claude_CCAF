"""
document_summarizer.py
======================
Single-agent loop for document summarization with file/URL support and real web search.

Conventions (see .claude/skills/create-agent/reference.md):
  - Model pinned to claude-haiku-4-5
  - Four-category error schema: transient | permission | validation | internal
  - Loop exits ONLY on stop_reason == "end_turn"
  - MAX_ITERATIONS is a safety valve, not a stop condition

Setup:
  pip install anthropic requests beautifulsoup4 duckduckgo-search pypdf
  export ANTHROPIC_API_KEY="sk-ant-..."
  python agent.py
"""

import anthropic
import json
import requests
from typing import Optional
from pathlib import Path

try:
    from duckduckgo_search import DDGS
except ImportError:
    DDGS = None

try:
    from PyPDF2 import PdfReader
except ImportError:
    PdfReader = None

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
        "name": "summarize_document",
        "description": (
            "Summarize the provided document text into a concise overview. "
            "Call this when the user provides a document that needs summarization. "
            "Do NOT use this for real-time data or external searches. "
            "Returns a structured JSON with key points, main topics, and a brief summary."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "document_text": {
                    "type": "string",
                    "description": "The full text of the document to summarize"
                },
                "max_length": {
                    "type": "integer",
                    "description": "Maximum length of summary in words (default: 150)"
                }
            },
            "required": ["document_text"]
        }
    },
    {
        "name": "read_file",
        "description": (
            "Read and extract text from a local file. "
            "Call this to load documents from disk (.txt, .md files). "
            "Do NOT use this for binary files or sensitive system files. "
            "Returns the file contents as text."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "Path to the file (relative or absolute)"
                }
            },
            "required": ["file_path"]
        }
    },
    {
        "name": "read_pdf",
        "description": (
            "Extract text from a PDF file. "
            "Call this when you need to read PDF documents. "
            "Do NOT use this for scanned PDFs (image-based). "
            "Returns extracted text from all pages."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "Path to the PDF file"
                }
            },
            "required": ["file_path"]
        }
    },
    {
        "name": "read_url",
        "description": (
            "Fetch and extract text from a web page. "
            "Call this to retrieve and parse content from URLs. "
            "Do NOT use this for protected/authenticated pages. "
            "Returns cleaned text content from the page."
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
        "name": "web_search",
        "description": (
            "Search the web for information related to the document topic using DuckDuckGo. "
            "Call this when you need to find additional context or validate information. "
            "Do NOT use this for personal data or private information. "
            "Returns search results with titles, snippets, and URLs."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Search query to find relevant information"
                },
                "num_results": {
                    "type": "integer",
                    "description": "Number of results to return (default: 5, max: 10)"
                }
            },
            "required": ["query"]
        }
    }
]

# ─────────────────────────────────────────────
# TOOL IMPLEMENTATIONS
# ─────────────────────────────────────────────

def execute_tool(tool_name: str, tool_input: dict) -> str:
    """Run a tool and return its result as a JSON string."""

    if tool_name == "summarize_document":
        document_text = tool_input.get("document_text", "")
        max_length = tool_input.get("max_length", 150)

        if not document_text:
            raise ValueError("document_text is required")

        lines = document_text.split("\n")
        key_points = [line.strip() for line in lines if line.strip() and len(line.strip()) > 10][:5]

        words = document_text.split()
        summary = " ".join(words[:max_length])

        result = {
            "summary": summary + "...",
            "key_points": key_points,
            "word_count": len(words),
            "line_count": len(lines)
        }
        return json.dumps(result)

    elif tool_name == "read_file":
        file_path = tool_input.get("file_path", "")

        if not file_path:
            raise ValueError("file_path is required")

        try:
            path = Path(file_path)
            if not path.exists():
                raise FileNotFoundError(f"File not found: {file_path}")

            if path.suffix not in ['.txt', '.md', '.py', '.json', '.xml']:
                raise ValueError(f"Unsupported file type: {path.suffix}")

            content = path.read_text(encoding='utf-8')
            return json.dumps({
                "file_path": file_path,
                "content": content[:5000],
                "size_bytes": len(content),
                "truncated": len(content) > 5000
            })
        except (FileNotFoundError, ValueError) as e:
            raise ValueError(str(e))

    elif tool_name == "read_pdf":
        file_path = tool_input.get("file_path", "")

        if not file_path:
            raise ValueError("file_path is required")

        if not PdfReader:
            raise PermissionError("PyPDF2 not installed. Run: pip install PyPDF2")

        try:
            path = Path(file_path)
            if not path.exists():
                raise FileNotFoundError(f"PDF not found: {file_path}")

            reader = PdfReader(str(path))
            text = ""
            for page in reader.pages:
                text += page.extract_text() + "\n"

            return json.dumps({
                "file_path": file_path,
                "content": text[:5000],
                "pages": len(reader.pages),
                "truncated": len(text) > 5000
            })
        except Exception as e:
            raise ValueError(f"Failed to read PDF: {e}")

    elif tool_name == "read_url":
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
                for tag in soup(['script', 'style']):
                    tag.decompose()
                text = soup.get_text(separator='\n', strip=True)
            else:
                text = response.text

            return json.dumps({
                "url": url,
                "content": text[:5000],
                "status_code": response.status_code,
                "truncated": len(text) > 5000
            })
        except requests.RequestException as e:
            raise TimeoutError(f"Failed to fetch URL: {e}")

    elif tool_name == "web_search":
        query = tool_input.get("query", "")
        num_results = tool_input.get("num_results", 5)

        if not query:
            raise ValueError("query is required")

        num_results = min(num_results, 10)

        try:
            if DDGS:
                results = []
                ddgs = DDGS()
                for result in ddgs.text(query, max_results=num_results):
                    results.append({
                        "title": result.get("title", ""),
                        "snippet": result.get("body", "")[:200],
                        "url": result.get("href", "")
                    })

                return json.dumps({
                    "query": query,
                    "results_count": len(results),
                    "results": results
                })
            else:
                raise PermissionError("duckduckgo-search not installed. Run: pip install duckduckgo-search")
        except Exception as e:
            if isinstance(e, PermissionError):
                raise
            raise TimeoutError(f"Web search failed: {e}")

    return json.dumps({"error": f"Unknown tool: {tool_name}"})


# ─────────────────────────────────────────────
# TOOL CALL HANDLER
# All errors become structured tool_result responses
# ─────────────────────────────────────────────
def handle_tool_call(tool_name: str, tool_id: str, tool_input: dict) -> dict:
    print(f"  → Calling tool: {tool_name}({json.dumps(tool_input)[:60]}...)")
    try:
        content = execute_tool(tool_name, tool_input)
        print(f"  ← Result: {content[:100]}...")
        return {"type": "tool_result", "tool_use_id": tool_id, "content": content}

    except TimeoutError as e:
        return {"type": "tool_result", "tool_use_id": tool_id, "is_error": True,
                "content": json.dumps({
                    "errorCategory": "transient", "isRetryable": True,
                    "description": f"Timeout calling {tool_name}: {e}",
                    "retryAfterMs": 2000})}

    except PermissionError as e:
        return {"type": "tool_result", "tool_use_id": tool_id, "is_error": True,
                "content": json.dumps({
                    "errorCategory": "permission", "isRetryable": False,
                    "description": f"Access denied for {tool_name}: {e}"})}

    except ValueError as e:
        return {"type": "tool_result", "tool_use_id": tool_id, "is_error": True,
                "content": json.dumps({
                    "errorCategory": "validation", "isRetryable": False,
                    "description": f"Invalid input for {tool_name}: {e}"})}

    except Exception as e:
        return {"type": "tool_result", "tool_use_id": tool_id, "is_error": True,
                "content": json.dumps({
                    "errorCategory": "internal", "isRetryable": False,
                    "description": f"Unexpected error in {tool_name}: {e}"})}


# ─────────────────────────────────────────────
# AGENTIC LOOP
# Loop until stop_reason == "end_turn". MAX_ITERATIONS is the safety valve.
# ─────────────────────────────────────────────
def run_agent(user_message: str) -> str:
    messages = [{"role": "user", "content": user_message}]
    MAX_ITERATIONS = 50
    iteration = 0

    while iteration < MAX_ITERATIONS:
        iteration += 1

        response = client.messages.create(
            model=MODEL,
            max_tokens=4096,
            tools=tools,
            messages=messages,
        )

        if response.stop_reason == "end_turn":
            for block in response.content:
                if block.type == "text":
                    return block.text
            return ""

        if response.stop_reason == "tool_use":
            # 1) append assistant message FIRST
            messages.append({"role": "assistant", "content": response.content})

            # 2) run all tools
            tool_results = []
            for block in response.content:
                if block.type == "tool_use":
                    tool_results.append(handle_tool_call(block.name, block.id, block.input))

            # 3) append tool_results as a single user message
            messages.append({"role": "user", "content": tool_results})

    return "Error: agent did not complete within the iteration limit"


if __name__ == "__main__":
    sample_document = """
    Machine learning is a subset of artificial intelligence that enables systems to learn and improve from experience
    without being explicitly programmed. It focuses on developing computer programs that can access data and use it to
    learn for themselves. The process begins with observation or data to look for patterns in data and make better decisions
    based on the examples that are provided to the machine. ML uses algorithms and statistical models to analyze patterns
    in data, enabling the system to discover relationships between variables.
    """

    user_query = f"""Please summarize the following document and also search the web for more information about machine learning
    to provide context:

    {sample_document}
    """

    print("Running document summarizer agent...")
    print("=" * 60)
    answer = run_agent(user_query)
    print("\n" + "=" * 60)
    print(f"Final answer:\n{answer}")
