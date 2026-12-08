"""Tests for agent modules."""

import json
from agents import summarizer, researcher, code_analyzer, data_extractor


def test_summarizer_tools():
    """Verify summarizer has all required tools."""
    tool_names = {t["name"] for t in summarizer.tools}
    expected = {"summarize_document", "read_file", "read_pdf", "read_url", "web_search"}
    assert tool_names == expected


def test_researcher_tools():
    """Verify researcher has all required tools."""
    tool_names = {t["name"] for t in researcher.tools}
    expected = {
        "search_primary_sources", "search_news_trends", "search_expert_opinions",
        "fetch_full_article", "synthesize_findings"
    }
    assert tool_names == expected


def test_code_analyzer_tools():
    """Verify code analyzer has all required tools."""
    tool_names = {t["name"] for t in code_analyzer.tools}
    expected = {
        "read_code_file", "analyze_code_quality", "check_security_issues",
        "generate_documentation", "suggest_refactoring"
    }
    assert tool_names == expected


def test_data_extractor_tools():
    """Verify data extractor has all required tools."""
    tool_names = {t["name"] for t in data_extractor.tools}
    expected = {
        "extract_structured_data", "parse_tables", "validate_data_quality",
        "convert_to_format", "deduplicate_data"
    }
    assert tool_names == expected


def test_summarizer_execute_tool():
    """Test summarizer tool execution."""
    result = summarizer.execute_tool("summarize_document", {
        "document_text": "This is a test document with important information.",
        "max_length": 10
    })
    parsed = json.loads(result)
    assert "summary" in parsed
    assert "key_points" in parsed
    assert "word_count" in parsed


def test_code_analyzer_execute_tool():
    """Test code analyzer tool execution."""
    result = code_analyzer.execute_tool("analyze_code_quality", {
        "code": "def hello(): pass",
        "language": "python"
    })
    parsed = json.loads(result)
    assert "metrics" in parsed
    assert "quality_score" in parsed


def test_data_extractor_execute_tool():
    """Test data extractor tool execution."""
    result = data_extractor.execute_tool("extract_structured_data", {
        "text": "John Doe, john@example.com, (555) 123-4567",
        "data_types": "contacts"
    })
    parsed = json.loads(result)
    assert "extracted" in parsed
    assert "entities" in parsed["extracted"]


def test_error_handling():
    """Test error handling with invalid inputs."""
    try:
        summarizer.execute_tool("summarize_document", {})
        assert False, "Should raise ValueError"
    except ValueError as e:
        assert "document_text is required" in str(e)


if __name__ == "__main__":
    test_summarizer_tools()
    test_researcher_tools()
    test_code_analyzer_tools()
    test_data_extractor_tools()
    test_summarizer_execute_tool()
    test_code_analyzer_execute_tool()
    test_data_extractor_execute_tool()
    test_error_handling()
    print("✅ All tests passed!")
