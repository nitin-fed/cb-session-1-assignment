"""GitHub Coordinator — a multiagent system that delegates to subagents.

This is the final file you teach. It imports the four standalone agents
learners already understand and wires them together via tool wrappers
so a single coordinator LLM can delegate work.

Run:  python -m src.agents.coordinator
"""

from typing import Annotated

from langchain.agents import create_agent
from langchain.tools import tool, InjectedToolCallId
from langchain_core.messages import ToolMessage
from langgraph.types import Command

from .utils import llm
from .pr_reviewer import pr_reviewer
from .issue_triager import issue_triager
from .changelog_generator import changelog_generator
from .auto_fixer import auto_fixer


# ── Wrap each subagent as a tool the coordinator can call ──────────

@tool(
    "pr_reviewer",
    description=(
        "Reviews a pull request: reads the diff, examines changed files, "
        "checks surrounding code, and posts a detailed review comment. "
        "Pass a task like 'Review PR #3' or 'Review the latest open PR'."
    ),
)
def call_pr_reviewer(
    task: str,
    tool_call_id: Annotated[str, InjectedToolCallId],
) -> Command:
    result = pr_reviewer.invoke({"messages": [{"role": "user", "content": task}]})
    return Command(update={
        "messages": [ToolMessage(content=result["messages"][-1].content, tool_call_id=tool_call_id)]
    })


@tool(
    "issue_triager",
    description=(
        "Triages a GitHub issue: reads the issue, searches the codebase for "
        "related files, identifies root cause and severity, and posts a triage "
        "comment. Pass a task like 'Triage issue #12' or 'Triage all recent issues'."
    ),
)
def call_issue_triager(
    task: str,
    tool_call_id: Annotated[str, InjectedToolCallId],
) -> Command:
    result = issue_triager.invoke({"messages": [{"role": "user", "content": task}]})
    return Command(update={
        "messages": [ToolMessage(content=result["messages"][-1].content, tool_call_id=tool_call_id)]
    })


@tool(
    "changelog_generator",
    description=(
        "Generates structured release notes from merged PRs and releases. "
        "Categorizes changes into features, bug fixes, and breaking changes. "
        "Pass a task like 'Generate changelog for the latest release'."
    ),
)
def call_changelog_generator(
    task: str,
    tool_call_id: Annotated[str, InjectedToolCallId],
) -> Command:
    result = changelog_generator.invoke({"messages": [{"role": "user", "content": task}]})
    return Command(update={
        "messages": [ToolMessage(content=result["messages"][-1].content, tool_call_id=tool_call_id)]
    })


@tool(
    "auto_fixer",
    description=(
        "Fixes code issues autonomously: reads the codebase, creates a branch, "
        "writes or updates files, and opens a PR with the changes. "
        "Pass a task like 'Fix issue #5' or 'Add a CONTRIBUTING.md file'."
    ),
)
def call_auto_fixer(
    task: str,
    tool_call_id: Annotated[str, InjectedToolCallId],
) -> Command:
    result = auto_fixer.invoke({"messages": [{"role": "user", "content": task}]})
    return Command(update={
        "messages": [ToolMessage(content=result["messages"][-1].content, tool_call_id=tool_call_id)]
    })


# ── The coordinator itself ─────────────────────────────────────────

github_agent = create_agent(
    model=llm,
    tools=[
        call_pr_reviewer,
        call_issue_triager,
        call_changelog_generator,
        call_auto_fixer,
    ],
    system_prompt=(
        "You are a GitHub project assistant (like CodeRabbit or Claude's "
        "GitHub agent) that delegates tasks to specialized subagents.\n\n"
        "Available subagents:\n"
        "- pr_reviewer: Reviews pull requests — reads diffs, examines code, "
        "posts detailed review comments\n"
        "- issue_triager: Triages issues — finds affected code, analyzes root "
        "cause, posts triage comments\n"
        "- changelog_generator: Generates structured release notes from PRs "
        "and releases\n"
        "- auto_fixer: Fixes code — creates branches, writes changes, opens "
        "PRs\n\n"
        "Rules:\n"
        "- Delegate each task to the most appropriate subagent\n"
        "- Invoke one subagent at a time\n"
        "- For complex tasks, chain agents: e.g. triage an issue → auto-fix it\n"
        "- Do not perform any GitHub operations yourself — always delegate\n"
        "- Summarize the results to the user after each delegation"
    ),
)


if __name__ == "__main__":
    result = github_agent.invoke({
        "messages": [
            {"role": "user", "content": "Review the latest open PR and triage any recent issues."}
        ]
    })
    print(result["messages"][-1].content)
