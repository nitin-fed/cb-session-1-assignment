"""Shared GitHub toolkit setup and tool-filtering helpers.

Every agent file imports from here so the GitHub API wrapper and
toolkit are created exactly once.
"""

from typing import List

from dotenv import load_dotenv
from langchain_community.agent_toolkits.github.toolkit import GitHubToolkit
from langchain_community.utilities.github import GitHubAPIWrapper
from langchain_core.tools import Tool
from langchain_groq import ChatGroq

load_dotenv()

# ── Shared resources (created once, imported everywhere) ───────────
llm = ChatGroq(model="openai/gpt-oss-120b")
github = GitHubAPIWrapper() # Wrapper provided by langchain community
toolkit = GitHubToolkit.from_github_api_wrapper(github, include_release_tools=True)

# Rename tools so they have clean, snake_case names
TOOL_NAME_MAPPING = {
    "Get Issues": "get_issues",
    "Get Issue": "get_issue",
    "Comment on Issue": "comment_on_issue",
    "List open pull requests (PRs)": "list_open_pull_requests",
    "Get Pull Request": "get_pull_request",
    "Overview of files included in PR": "get_pr_files_overview",
    "Create Pull Request": "create_pull_request",
    "List Pull Requests' Files": "list_pr_files",
    "Create File": "create_file",
    "Read File": "read_file",
    "Update File": "update_file",
    "Delete File": "delete_file",
    "Overview of existing files in Main branch": "get_main_branch_files_overview",
    "Overview of files in current working branch": "get_current_branch_files_overview",
    "List branches in this repository": "list_branches",
    "Set active branch": "set_active_branch",
    "Create a new branch": "create_branch",
    "Get files from a directory": "get_directory_files",
    "Search issues and pull requests": "search_issues_and_prs",
    "Search code": "search_code",
    "Create review request": "create_review_request",
    "Get Latest Release": "get_latest_release",
    "Get Releases": "get_releases",
    "Get Release": "get_release",
}


def _rename_tool(tool: Tool) -> Tool:
    if tool.name in TOOL_NAME_MAPPING:
        tool.name = TOOL_NAME_MAPPING[tool.name]
    return tool


all_tools: List[Tool] = [_rename_tool(t) for t in toolkit.get_tools()]


# ── Tool-filtering helpers ─────────────────────────────────────────
def _pick(names: List[str]) -> List[Tool]:
    """Return only the tools whose names are in *names*."""
    return [t for t in all_tools if t.name in names]


def get_pr_reviewer_tools() -> List[Tool]:
    """PR Reviewer: read diffs, changed files, surrounding code, post comments."""
    return _pick([
        "list_open_pull_requests",
        "get_pull_request",
        "get_pr_files_overview",
        "list_pr_files",
        "read_file",
        "search_code",
        "comment_on_issue",
    ])


def get_issue_triager_tools() -> List[Tool]:
    """Issue Triager: read issues, search codebase for context, post triage."""
    return _pick([
        "get_issues",
        "get_issue",
        "search_code",
        "read_file",
        "get_directory_files",
        "comment_on_issue",
    ])


def get_changelog_tools() -> List[Tool]:
    """Changelog Generator: inspect releases and merged PRs."""
    return _pick([
        "get_releases",
        "get_latest_release",
        "get_release",
        "list_open_pull_requests",
        "get_pull_request",
        "get_pr_files_overview",
        "search_issues_and_prs",
    ])


def get_auto_fixer_tools() -> List[Tool]:
    """Auto-Fixer: read code, branch, write files, open PR."""
    return _pick([
        "search_code",
        "read_file",
        "get_main_branch_files_overview",
        "get_directory_files",
        "create_branch",
        "set_active_branch",
        "create_file",
        "update_file",
        "delete_file",
        "create_pull_request",
    ])
