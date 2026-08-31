"""LeetCode Solution Review and GitHub Synced Analysis Service.

Pulls solution code from GitHub LeetHub repositories, evaluates algorithmic
complexity and pattern insights via Gemini, and logs review cards to Notion.
"""

import logging
import os
import re
from typing import Any, Dict, List, Optional
import httpx

from app.ai import DEFAULT_GEMINI_MODEL, generate_text, get_gemini_model
from app.notion_client import NotionAssistantClient, clean_math_and_markdown
from app.repositories.workspace_repository import NotionWorkspaceRepository

logger = logging.getLogger("ocean.leetcode")


def fetch_github_leetcode_solution(
    problem_query: str,
    repo: Optional[str] = None,
    pat: Optional[str] = None,
) -> Dict[str, Any]:
    """Fetch solution file from user's GitHub LeetHub repository."""
    target_repo = repo or os.getenv("GITHUB_LEETHUB_REPO", "")
    token = pat or os.getenv("GITHUB_PAT", "")

    if not target_repo or not token:
        return {"status": "skipped", "code": "", "filename": "", "reason": "Missing GITHUB_LEETHUB_REPO or GITHUB_PAT"}

    headers = {
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github.v3+json",
        "User-Agent": "Ocean-Assistant",
    }

    try:
        # Search repository contents for problem folder / file
        clean_query = re.sub(r"[^a-zA-Z0-9\s-]", "", problem_query).strip().replace(" ", "-").lower()
        api_url = f"https://api.github.com/repos/{target_repo}/contents"

        with httpx.Client(timeout=10.0) as client:
            resp = client.get(api_url, headers=headers)
            if resp.status_code != 200:
                return {"status": "error", "code": "", "filename": "", "reason": f"GitHub API {resp.status_code}"}

            contents = resp.json()
            matching_file = None

            for item in contents:
                name_lower = item.get("name", "").lower()
                if clean_query in name_lower or any(part in name_lower for part in clean_query.split("-") if len(part) > 3):
                    if item.get("type") == "file":
                        matching_file = item
                        break
                    elif item.get("type") == "dir":
                        # Check inside folder
                        dir_resp = client.get(item.get("url"), headers=headers)
                        if dir_resp.status_code == 200:
                            dir_items = dir_resp.json()
                            for df in dir_items:
                                if df.get("name", "").endswith((".py", ".cpp", ".java", ".go", ".ts", ".js", ".rs")):
                                    matching_file = df
                                    break
                    if matching_file:
                        break

            if matching_file and matching_file.get("download_url"):
                code_resp = client.get(matching_file["download_url"], headers=headers)
                if code_resp.status_code == 200:
                    return {
                        "status": "success",
                        "code": code_resp.text,
                        "filename": matching_file.get("name", ""),
                        "html_url": matching_file.get("html_url", ""),
                    }

    except Exception as exc:
        logger.error("Failed to fetch LeetCode from GitHub: %s", exc)

    return {"status": "not_found", "code": "", "filename": "", "reason": "No matching solution found in GitHub repo"}


def analyze_leetcode_solution(
    problem_title: str,
    solution_code: Optional[str] = None,
    notion_client: Optional[NotionAssistantClient] = None,
) -> str:
    """Analyze solution with Gemini, review algorithmic complexity, and record in Notion."""
    code = solution_code or ""
    filename = ""

    if not code:
        gh_res = fetch_github_leetcode_solution(problem_title)
        if gh_res.get("status") == "success":
            code = gh_res.get("code", "")
            filename = gh_res.get("filename", "")

    prompt = (
        f"You are Ocean, a senior systems and algorithms engineer.\n\n"
        f"Problem: {problem_title}\n"
        f"Solution Code:\n```\n{code[:4000] if code else 'No code provided - review problem conceptually'}\n```\n\n"
        "Provide a concise, high-signal review:\n"
        "1. Algorithmic Pattern (e.g. Monotonic Stack, Two Pointers, Dynamic Programming, BFS/DFS)\n"
        "2. Time & Space Complexity (e.g. O(N) time, O(1) space) - DO NOT use LaTeX dollar signs\n"
        "3. Key Invariants & Edge Cases to watch out for\n"
        "4. 1-2 Optimization Takeaways"
    )

    model_name = get_gemini_model(default=DEFAULT_GEMINI_MODEL)
    analysis = generate_text(
        prompt=prompt,
        model=model_name,
        fallback_default=f"Analyzed {problem_title}. Algorithmic pattern identified.",
    )

    # Persist review into Notion
    try:
        notion = notion_client or NotionAssistantClient()
        if hasattr(notion, "create_leetcode_log_entry") and notion.leetcode_log_db_id:
            notion.create_leetcode_log_entry(
                problem_name=problem_title,
                difficulty="Medium",
                pattern=None,
                review_text=analysis,
            )
        else:
            ws_repo = NotionWorkspaceRepository(notion)
            items = [{"title": f"🧩 [LeetCode Review] {problem_title}"}]
            for line in analysis.split("\n"):
                if line.strip():
                    items.append({"title": line.strip()})
            ws_repo.append_entry(target_query="LeetCode Log", items=items)
    except Exception as exc:
        logger.warning("Could not record LeetCode review in Notion: %s", exc)

    return f"🧩 **LeetCode Review: {problem_title}**\n\n{analysis}"
