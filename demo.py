"""
Demo script for the custom Keyword Extractor Tool.

This script showcases:

- A minimal, CrewAI-style Business/News Text Analyst agent workflow.
- Successful execution of the keyword extractor tool on a sample text.
- Error handling for various invalid inputs (empty text, bad phrase_length/top_n, non-string text).

The script is standalone and can be run directly:

    python demo.py

CrewAI integration is optional; if the `crewai` package is available, a simple
agent and task are constructed to illustrate how the tool could fit into a
CrewAI workflow. If not installed, the script still runs and demonstrates the
tool behavior directly.
"""

from __future__ import annotations

import json
from typing import Any, Dict

from tool import Tool, keyword_extractor_tool


def pretty_print(title: str, payload: Dict[str, Any]) -> None:
    """
    Print a title and a JSON-formatted dictionary for readability.

    Parameters
    ----------
    title:
        Human-readable label describing the kind of output being printed.
    payload:
        JSON-serializable dictionary to pretty-print.
    """
    print(f"\n=== {title} ===")
    print(json.dumps(payload, indent=2, sort_keys=True))


def run_success_case() -> None:
    """
    Run the keyword extractor on a sample business/news text and print results.

    This demonstrates a successful tool execution with a realistic input.
    """
    sample_text = (
        "Global markets rallied today as the central bank signaled a pause in "
        "interest rate hikes. Technology and renewable energy stocks led the "
        "gains, while financial institutions reported stronger-than-expected "
        "quarterly earnings. Analysts expect continued volatility as companies "
        "update their guidance for the next fiscal year."
    )

    print("\n--- SUCCESSFUL TOOL EXECUTION (BUSINESS/NEWS SAMPLE) ---")
    result = keyword_extractor_tool.execute(
        text=sample_text,
        phrase_length=2,
        top_n=5,
    )
    pretty_print("Successful keyword extraction result", result)


def run_error_cases() -> None:
    """
    Run the keyword extractor with intentionally bad inputs to show error handling.

    The following cases are tested:
    - Empty text
    - Non-integer phrase_length
    - Negative top_n
    - Non-string text
    """
    print("\n--- ERROR HANDLING DEMONSTRATION ---")

    test_cases = [
        {
            "label": "Empty text",
            "kwargs": {"text": "   ", "phrase_length": 1, "top_n": 5},
        },
        {
            "label": "Non-integer phrase_length",
            "kwargs": {"text": "Revenue increased across all regions.", "phrase_length": "two", "top_n": 5},
        },
        {
            "label": "Negative top_n",
            "kwargs": {"text": "Earnings and guidance updates drove after-hours trading.", "phrase_length": 2, "top_n": -3},
        },
        {
            "label": "Non-string text",
            "kwargs": {"text": 12345, "phrase_length": 1, "top_n": 5},
        },
    ]

    for case in test_cases:
        label = case["label"]
        kwargs = case["kwargs"]
        print(f"\n--- ERROR CASE: {label} ---")
        try:
            result = keyword_extractor_tool.execute(**kwargs)  # type: ignore[arg-type]
        except Exception as exc:  # noqa: BLE001
            # The tool is designed to return error dictionaries instead of raising,
            # but this safeguard ensures a structured dict even if something changes.
            result = {
                "success": False,
                "error": {
                    "type": type(exc).__name__,
                    "message": str(exc),
                },
                "data": None,
            }
        pretty_print(f"Structured error result for '{label}'", result)


def run_business_news_agent_workflow() -> None:
    """
    Demonstrate a simple Business/News Text Analyst agent workflow.

    This function builds a very small workflow that conceptually matches a
    CrewAI-style setup: one agent and one task that rely on the custom
    keyword extractor tool for analysis.

    If the `crewai` package is installed, the corresponding `Agent` and `Task`
    objects are instantiated to illustrate how the tool could be wired into a
    CrewAI crew. Regardless of whether CrewAI is available, the agent's
    "analysis step" is performed by directly invoking the `keyword_extractor_tool`.
    """
    sample_text = (
        "Shares of the company surged after management announced a new "
        "cloud services strategy targeting enterprise customers in Europe and Asia. "
        "The announcement came during the quarterly earnings call, where executives "
        "also highlighted cost optimization and strategic acquisitions."
    )

    print("\n--- BUSINESS/NEWS TEXT ANALYST AGENT WORKFLOW (SIMPLE DEMO) ---")

    # Optional CrewAI integration: construct Agent and Task if available.
    try:
        from crewai import Agent, Task  # type: ignore[import-not-found]

        print("CrewAI detected: constructing Agent and Task objects.")

        # The CrewAI Agent is created mainly for illustrative purposes.
        business_news_agent = Agent(
            role="Business/News Text Analyst",
            goal="Identify key business themes, entities, and signals from news text.",
            backstory=(
                "You analyze financial news, earnings reports, and market updates "
                "to summarize the most important business signals for decision makers."
            ),
            tools=[],  # The custom keyword extractor is invoked directly below.
            verbose=True,
        )

        analysis_task = Task(
            description=(
                "Analyze the provided business/news article and extract the most "
                "important keyword phrases that capture the main themes, companies, "
                "and financial signals, using the custom keyword extractor tool."
            ),
            agent=business_news_agent,
        )

        # Print a brief summary of the constructed agent and task.
        print(f"Created Agent: role='{business_news_agent.role}', goal='{business_news_agent.goal}'")
        print(f"Created Task: description='{analysis_task.description}'")
    except Exception as exc:  # noqa: BLE001
        # If CrewAI is not installed or misconfigured, we still run the analysis.
        print(
            "CrewAI is not installed or could not be imported. "
            f"Proceeding with a direct tool-based workflow. Details: {exc}"
        )

    # Regardless of CrewAI availability, run the analysis via the custom tool.
    print("\nRunning Business/News Text Analyst agent step using the Keyword Extractor Tool...")
    agent_result = keyword_extractor_tool.execute(
        text=sample_text,
        phrase_length=2,
        top_n=8,
    )
    pretty_print("Agent analysis output (keyword extractor result)", agent_result)


def main() -> None:
    """
    Entry point for running the demo script.

    The flow is:
    1. Demonstrate a simple CrewAI-style agent workflow that uses the tool.
    2. Show a successful keyword extraction run.
    3. Show error handling for several invalid inputs.
    """
    print("\n=== KEYWORD EXTRACTOR TOOL DEMO ===")
    print("This demo will run a simple Business/News Text Analyst workflow and")
    print("then showcase successful and failing calls to the Keyword Extractor Tool.")

    run_business_news_agent_workflow()
    run_success_case()
    run_error_cases()


if __name__ == "__main__":
    main()

