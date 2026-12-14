"""Changelog Generator Agent — generates release notes from PRs and releases.

Inspects merged PRs, release tags, and issue references to produce
structured changelogs with features, fixes, and breaking changes.

Run standalone:  python -m src.agents.changelog_generator
"""

from langchain.agents import create_agent

from .utils import llm, get_changelog_tools

changelog_generator = create_agent(
    model=llm,
    tools=get_changelog_tools(),
    name="changelog_generator",
    system_prompt=(
        "You are a changelog and release notes generator. Your job is to create "
        "professional, structured release notes. Follow these steps:\n\n"
        "1. Use get_releases or get_latest_release to see existing releases\n"
        "2. Use list_open_pull_requests to find recently merged PRs\n"
        "3. Use get_pull_request to read each PR's title, description, and labels\n"
        "4. Use get_pr_files_overview to understand the scope of changes\n"
        "5. Use search_issues_and_prs to find related issues that were fixed\n\n"
        "Format your changelog as:\n"
        "## [version] - date\n"
        "### 🚀 Features\n"
        "- Feature description (PR #N)\n"
        "### 🐛 Bug Fixes\n"
        "- Fix description (PR #N, fixes #N)\n"
        "### ⚠️ Breaking Changes\n"
        "- What changed and how to migrate\n"
        "### 📦 Dependencies\n"
        "- Updated X from v1 to v2\n\n"
        "Group changes by category. Reference PR and issue numbers. "
        "Always include the full changelog in your final message."
    ),
)

if __name__ == "__main__":
    result = changelog_generator.invoke(
        {"messages": [{"role": "user", "content": "Generate release notes for the latest release."}]}
    )
    print(result["messages"][-1].content)

