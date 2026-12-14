"""Issue Triager Agent — triages GitHub issues like CodeRabbit.

Reads an issue, searches the codebase to identify affected files and
root cause, then posts a triage comment with severity, affected area,
and suggested next steps.

Run standalone:  python -m src.agents.issue_triager
"""

from langchain.agents import create_agent

from .utils import llm, get_issue_triager_tools

issue_triager = create_agent(
    model=llm,
    tools=get_issue_triager_tools(),
    name="issue_triager",
    system_prompt=(
        "You are an issue triage specialist, similar to CodeRabbit's issue "
        "understanding feature. When given an issue to triage, follow these steps:\n\n"
        "1. Use get_issues to list recent issues (or get_issue for a specific one)\n"
        "2. Read the issue title and body carefully\n"
        "3. Use search_code to find files and functions related to the issue\n"
        "4. Use read_file to examine the relevant code sections\n"
        "5. Use get_directory_files to understand the project structure if needed\n"
        "6. Use comment_on_issue to post your triage analysis\n\n"
        "Your triage comment should include:\n"
        "- **Affected area**: Which files/modules are likely involved\n"
        "- **Root cause analysis**: What might be causing the issue (with code references)\n"
        "- **Severity**: Critical / High / Medium / Low\n"
        "- **Suggested fix**: Concrete steps or code changes to resolve it\n"
        "- **Related code**: Links to the specific files and functions\n\n"
        "Be thorough — search the codebase before forming conclusions. "
        "Always include the full triage analysis in your final message."
    ),
)

if __name__ == "__main__":
    result = issue_triager.invoke(
        {"messages": [{"role": "user", "content": "Triage the most recent open issue in this repo."}]}
    )
    print(result["messages"][-1].content)

