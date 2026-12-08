#!/usr/bin/env python
"""
Test runner for all agents with sample data.
Demonstrates each agent's capabilities.
"""

from agent import run_agent
from research_agent import run_research_agent
from code_analyzer import run_code_analyzer
from data_extractor import run_data_extractor
from pathlib import Path

def print_header(title):
    print("\n" + "=" * 80)
    print(f"  {title}")
    print("=" * 80 + "\n")

def test_document_summarizer():
    """Test Document Summarizer with file reading"""
    print_header("TEST 1: DOCUMENT SUMMARIZER")

    file_path = "samples/research_paper.txt"
    request = f"Read the file {file_path} and summarize its content with key points"

    print(f"Request: {request}\n")
    result = run_agent(request)

    print("Result (first 1000 chars):")
    print(result[:1000])
    print("\n[Full output available - truncated for display]")

def test_research_agent():
    """Test Research Agent on a topic"""
    print_header("TEST 2: RESEARCH AGENT")

    topic = "Applications of machine learning in healthcare diagnostics"

    print(f"Topic: {topic}\n")
    result = run_research_agent(topic)

    print("Result (first 1000 chars):")
    print(result[:1000])
    print("\n[Full output available - truncated for display]")

def test_code_analyzer():
    """Test Code Analyzer with sample code"""
    print_header("TEST 3: CODE ANALYZER")

    file_path = "samples/sample_code.py"
    request = f"Read and analyze {file_path} for code quality, security issues, and suggest improvements"

    print(f"Request: {request}\n")
    result = run_code_analyzer(request)

    print("Result (first 1000 chars):")
    print(result[:1000])
    print("\n[Full output available - truncated for display]")

def test_data_extractor():
    """Test Data Extractor with structured data"""
    print_header("TEST 4: DATA EXTRACTOR")

    # Read the actual file content
    file_path = Path("samples/company_data.txt")
    if file_path.exists():
        content = file_path.read_text()
        request = f"Extract all contacts (names, emails, phones), financial data, and meetings. Format as JSON and validate quality. Here's the data:\n\n{content}"
    else:
        request = "Extract contacts and financial data from a company directory and format as JSON"

    print(f"Request: Extract structured data from company directory\n")
    result = run_data_extractor(request)

    print("Result (first 1000 chars):")
    print(result[:1000])
    print("\n[Full output available - truncated for display]")

def main():
    """Run all agent tests"""
    print("\n" + "=" * 80)
    print("  MULTI-AGENT SUITE TEST RUNNER")
    print("  Testing all 4 agents with sample data")
    print("=" * 80)

    try:
        test_document_summarizer()
        test_research_agent()
        test_code_analyzer()
        test_data_extractor()

        print_header("ALL TESTS COMPLETED")
        print("✅ All 4 agents executed successfully!")
        print("\nAgent Capabilities Demonstrated:")
        print("  1. Document Summarizer: File reading + Web search + Summarization")
        print("  2. Research Agent: Multi-source research + Synthesis")
        print("  3. Code Analyzer: Quality analysis + Security scanning + Documentation")
        print("  4. Data Extractor: Structured data extraction + Format conversion + Validation")
        print("\n" + "=" * 80)

    except Exception as e:
        print(f"\n❌ Error during testing: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
