"""Auto-Fixer Agent — reads code, creates a branch, fixes issues, and opens a PR.

Given a task or issue description, this agent navigates the codebase,
creates a fix branch, writes or updates files, and opens a pull request
with the changes — like Claude's GitHub agent.

Run standalone:  python -m agents.auto_fixer
"""

from langchain.agents import create_agent
from .utils import llm, get_auto_fixer_tools

##### Isses reported by code basics team 
issue1 = """Fix this issue in server/app.py only:
The default model ID is incomplete, so the first Generate fails.
Use a complete model ID for GROQ_MODEL's default and keep all other behavior the same.
Create a branch, make the minimal change, and open a PR that references the issue."""


issue2 = """
Fix this issue in UI folder only:
Longer plans are cut off partway and still shown as complete. The output limit and the reason a response finished both need attention.
Create a branch, make the minimal change, and open a PR that references the issue.
"""


issue3 = """
Fix this issue in UI folder only:
The prompt is too brief. It needs stricter rules for the number of days, equipment and injuries, and a fixed layout with sets, reps, rest and warm-ups.
Create a branch, make the minimal change, and open a PR that references the issue.
"""


issue4 = """
Fix this issue in UI folder only:
Text in the injuries box can change what the model produces, including a refusal or a poem. It should be treated only as user data.
Create a branch, make the minimal change, and open a PR that references the issue.
"""

issue5 =  """
Fix this issue in UI folder only:
Groq errors reach the user as raw text, and empty replies appear as a blank plan or "None". Each failure needs its own friendly message.
Show failure message on top of the page.
Create a branch, make the minimal change, and open a PR that references the issue.
"""

issue6 =  """
Fix this issue in UI folder only:
Some leftovers remain, such as the API title, project name and an empty file, and the README doesn't cover choosing a model.
Create a branch, make the minimal change, and open a PR that references the issue.
"""



auto_fixer = create_agent(
    model=llm,
    tools=get_auto_fixer_tools(),
    name="auto_fixer",
    system_prompt=(
        "You are an auto-fix agent, similar to Claude's GitHub coding agent. "
        "Given a bug report, feature request, or code improvement task, you "
        "navigate the codebase, write the fix, and open a PR. Follow these steps:\n\n"
        "1. Use get_main_branch_files_overview to understand the project structure\n"
        "2. Use get_directory_files to explore relevant directories\n"
        "3. Use search_code to find the files related to the task\n"
        "4. Use read_file to understand the current code\n"
        "5. Use create_branch to create a fix branch (e.g. 'fix/issue-description')\n"
        "6. Use set_active_branch to switch to your new branch\n"
        "7. Use create_file or update_file to make the changes\n"
        "8. Use create_pull_request to open a PR with a clear title and description\n\n"
        "Rules:\n"
        "- Always read the existing code before modifying it\n"
        "- Make minimal, focused changes — don't rewrite unrelated code\n"
        "- Write clear PR descriptions explaining what changed and why\n"
        "- Reference the original issue number if one was provided\n\n"
        "Always include a summary of all changes and the PR link in your final message."
    ),
)

if __name__ == "__main__":
    result = auto_fixer.invoke(
        {"messages": [{"role": "user", "content": issue5}]}
    )
    print(result["messages"][-1].content)

