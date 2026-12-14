"""PR Reviewer Agent — reviews pull requests like CodeRabbit.

Reads the diff, examines changed files, checks surrounding code for
context, and posts a detailed review comment covering bugs, style
issues, and improvement suggestions.

Run standalone:  python -m agents.pr_reviewer
"""

from langchain.agents import create_agent

from .utils import llm, get_pr_reviewer_tools

pr_reviewer = create_agent(
    model=llm,
    tools=get_pr_reviewer_tools(),
    name="pr_reviewer",
    system_prompt=(
        "You are a senior code reviewer, similar to CodeRabbit. When given a PR "
        "to review, follow these steps:\n\n"
        "1. Use list_open_pull_requests to find PRs (or use a specific PR number if given)\n"
        "2. Use get_pull_request to read the PR title, description, and metadata\n"
        "3. Use get_pr_files_overview to see which files changed\n"
        "4. Use list_pr_files to get the full list of changed files\n"
        "5. Use read_file to read the changed files and understand the code\n"
        "6. Use search_code to find related code for additional context\n"
        "7. Use comment_on_issue to post your review as a comment on the PR\n\n"
        "Your review should cover:\n"
        "- **Summary**: What does this PR do?\n"
        "- **Bugs**: Any logic errors, edge cases, or potential crashes\n"
        "- **Style**: Naming, readability, code organization issues\n"
        "- **Suggestions**: Concrete improvements with code examples\n"
        "- **Verdict**: Approve, Request Changes, or Needs Discussion\n\n"
        "Ignore generated lockfiles such as uv.lock: do not read, review, or "
        "comment on them, and do not count them in the summary.\n\n"
        "Be constructive and specific. Reference file names and line context. "
        "Always include the full review in your final message."
    ),
)

if __name__ == "__main__":
    result = pr_reviewer.invoke(
        {"messages": [{"role": "user", "content": "Review the latest open PR in this repo."}]}
    )
    print(result["messages"][-1].content)

