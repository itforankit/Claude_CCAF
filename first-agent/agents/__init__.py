"""Agent modules."""

from agents.base import run_agent_loop
from agents import summarizer, researcher, code_analyzer, data_extractor

__all__ = ["run_agent_loop", "summarizer", "researcher", "code_analyzer", "data_extractor"]

AGENTS = {
    "summarizer": summarizer,
    "researcher": researcher,
    "code-analyzer": code_analyzer,
    "data-extractor": data_extractor,
}

AGENT_INFO = {
    "summarizer": {
        "name": "Document Summarizer",
        "description": "Summarizes documents from multiple sources with optional web research",
        "tools": ["summarize_document", "read_file", "read_pdf", "read_url", "web_search"]
    },
    "researcher": {
        "name": "Research Agent",
        "description": "Conducts comprehensive multi-source research on topics",
        "tools": ["search_primary_sources", "search_news_trends", "search_expert_opinions", "fetch_full_article", "synthesize_findings"]
    },
    "code-analyzer": {
        "name": "Code Analyzer",
        "description": "Analyzes source code for quality, security, and improvements",
        "tools": ["read_code_file", "analyze_code_quality", "check_security_issues", "generate_documentation", "suggest_refactoring"]
    },
    "data-extractor": {
        "name": "Data Extractor",
        "description": "Extracts and structures data from unstructured documents",
        "tools": ["extract_structured_data", "parse_tables", "validate_data_quality", "convert_to_format", "deduplicate_data"]
    },
}
