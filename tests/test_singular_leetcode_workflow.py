import pytest
from unittest.mock import MagicMock, patch
from datetime import datetime, timezone
from fastapi.testclient import TestClient

from app.neetcode_data import (
    classify_leetcode_track,
    is_neetcode_250,
    get_neetcode_details,
    NEETCODE_250_DATA,
    NEETCODE_CATEGORIES,
)
from app.schemas import LeetcodeCommitData, LeetcodeProblemDetails, LeetcodeReviewRequest
from app.main import app


def test_neetcode_250_catalog():
    """Verify catalog integrity across 18 patterns."""
    assert len(NEETCODE_250_DATA) == 250
    assert len(NEETCODE_CATEGORIES) == 18
    assert is_neetcode_250("Two Sum") is True
    assert is_neetcode_250("0001-two-sum") is True
    assert is_neetcode_250("3Sum") is True
    assert is_neetcode_250("Non Existent Problem 99999") is False

    details = get_neetcode_details("Two Sum")
    assert details is not None
    assert details["pattern"] == "Arrays & Hashing"
    assert details["difficulty"] == "Easy"


def test_classify_leetcode_track():
    """Verify classification into NeetCode 250, Daily, Contest, and Practice tracks."""
    # 1. NeetCode 250
    nc_res = classify_leetcode_track("Two Sum", "two-sum", "Add solution", "")
    assert nc_res["track"] == "NeetCode 250"
    assert nc_res["is_neetcode_250"] is True
    assert nc_res["category"] == "Arrays & Hashing"

    # 2. Daily Challenge
    daily_res = classify_leetcode_track(
        "Special Array I", "special-array-i", "Solve daily challenge problem", ""
    )
    assert daily_res["track"] == "Daily Challenge"
    assert daily_res["is_daily"] is True

    # 3. Contest
    contest_res = classify_leetcode_track(
        "Find the Child", "find-the-child", "Biweekly Contest 132 solution", ""
    )
    assert contest_res["track"] == "Contest"
    assert contest_res["is_contest"] is True
    assert "Biweekly Contest 132" in contest_res["contest_name"]

    # 4. Practice / Other
    prac_res = classify_leetcode_track(
        "Custom Random Problem", "custom-random-problem", "Random solve", ""
    )
    assert prac_res["track"] == "Practice"
    assert prac_res["is_neetcode_250"] is False


def test_find_and_complete_leetcode_tasks():
    """Test auto-closing matching tasks in Tasks Tracker."""
    from app.notion_client import NotionAssistantClient

    mock_client = MagicMock()
    # Mock database query returning open tasks
    mock_client.databases.query.return_value = {
        "results": [
            {
                "id": "task-1-id",
                "properties": {
                    "Task name": {"title": [{"plain_text": "Solve Two Sum"}]},
                    "Status": {"status": {"name": "Not started"}},
                    "Tags": {"multi_select": [{"name": "Leetcode"}]},
                },
            },
            {
                "id": "task-2-id",
                "properties": {
                    "Task name": {"title": [{"plain_text": "LeetCode Daily"}]},
                    "Status": {"status": {"name": "In progress"}},
                    "Tags": {"multi_select": [{"name": "Leetcode"}]},
                },
            },
            {
                "id": "task-3-id",
                "properties": {
                    "Task name": {"title": [{"plain_text": "Read Paper on Transformers"}]},
                    "Status": {"status": {"name": "Not started"}},
                    "Tags": {"multi_select": [{"name": "Research"}]},
                },
            },
        ]
    }
    mock_client.databases.retrieve.return_value = {
        "properties": {
            "Task name": {"type": "title"},
            "Status": {"type": "status"},
            "Tags": {"type": "multi_select"},
            "Description": {"type": "rich_text"},
        }
    }
    mock_client.pages.update.return_value = {"id": "task-1-id"}

    client = NotionAssistantClient(token="dummy", tasks_db_id="dummy-tasks-db")
    client.client = mock_client
    completed = client.find_and_complete_leetcode_tasks(
        problem_title="0001 Two Sum",
        problem_number=1,
        slug="two-sum",
        note_url="https://notion.so/review-123",
    )

    # Should match 'Solve Two Sum' and generic 'LeetCode Daily'
    assert len(completed) >= 1
    matched_ids = [t["id"] for t in completed]
    assert "task-1-id" in matched_ids
    assert mock_client.pages.update.called


def test_archive_completed_leetcode_tasks():
    """Test weekly task garbage collection / archival."""
    from app.notion_client import NotionAssistantClient

    mock_client = MagicMock()
    mock_client.databases.query.return_value = {
        "results": [
            {
                "id": "done-task-1",
                "properties": {
                    "Task name": {"title": [{"plain_text": "Solved Two Sum"}]},
                    "Status": {"status": {"name": "Done"}},
                    "Tags": {"multi_select": [{"name": "Leetcode"}]},
                },
            },
            {
                "id": "open-task-2",
                "properties": {
                    "Task name": {"title": [{"plain_text": "Solve 3Sum"}]},
                    "Status": {"status": {"name": "In progress"}},
                    "Tags": {"multi_select": [{"name": "Leetcode"}]},
                },
            },
        ]
    }

    client = NotionAssistantClient(token="dummy", tasks_db_id="dummy-tasks-db")
    client.client = mock_client
    archived_count = client.archive_completed_leetcode_tasks()

    assert archived_count == 1
    mock_client.pages.update.assert_called_with(
        page_id="done-task-1",
        archived=True,
    )


def test_ensure_neetcode_250_subject_page():
    """Test finding or creating the NeetCode 250 Roadmap in Subjects DB."""
    from app.notion_client import NotionAssistantClient

    mock_client = MagicMock()
    mock_client.databases.query.return_value = {"results": []}
    mock_client.databases.retrieve.return_value = {
        "properties": {
            "Subject": {"type": "title"},
            "Curriculum": {"type": "multi_select"},
        }
    }
    mock_client.pages.create.return_value = {
        "id": "neetcode-subject-page-id",
        "url": "https://notion.so/neetcode-250",
    }

    client = NotionAssistantClient(token="dummy", subjects_db_id="dummy-subjects-db")
    client.client = mock_client
    subj_page = client.ensure_neetcode_250_subject_page()

    assert subj_page is not None
    assert subj_page["id"] == "neetcode-subject-page-id"
    assert mock_client.pages.create.called


def test_execute_leetcode_background_pipeline_full():
    """Test full singular LeetCode pipeline with track classification, task closure, and spaced repetition."""
    from app.leetcode_service import execute_leetcode_background_pipeline

    mock_commit = LeetcodeCommitData(
        commit_sha="abcdef123456",
        problem_title="Two Sum",
        problem_slug="two-sum",
        problem_number=1,
        code="class Solution: def twoSum(self, nums, target): return [0, 1]",
        language="python3",
        readme_content="# Two Sum\nDifficulty: Easy",
        commit_message="Add Two Sum solution",
    )

    mock_details = LeetcodeProblemDetails(
        title="Two Sum",
        slug="two-sum",
        difficulty="Easy",
        topic_tags=["Array", "Hash Table"],
        constraints=["2 <= nums.length <= 10^4"],
    )

    mock_notion = MagicMock()
    mock_notion.create_leetcode_log_row.return_value = {
        "id": "lc-page-123",
        "url": "https://notion.so/lc-page-123",
    }
    mock_notion.find_and_complete_leetcode_tasks.return_value = [
        {"id": "t-1", "title": "Solve Two Sum", "status": "Done"}
    ]
    mock_notion.ensure_neetcode_250_subject_page.return_value = {
        "id": "subj-nc-250",
        "url": "https://notion.so/neetcode-250",
    }

    mock_wa = MagicMock()
    mock_tg = MagicMock()

    with patch("app.leetcode_service.fetch_latest_leethub_commit", return_value=mock_commit), \
         patch("app.leetcode_service.fetch_leetcode_problem_details", return_value=mock_details), \
         patch("app.leetcode_service.generate_leetcode_review") as mock_gen_rev:

        from app.schemas import LeetcodeReviewResult
        mock_gen_rev.return_value = LeetcodeReviewResult(
            problem_title="Two Sum",
            problem_slug="two-sum",
            difficulty="Easy",
            verdict="Optimal",
            time_complexity="O(N)",
            space_complexity="O(N)",
            is_optimal=True,
            review_summary="Clean one-pass hash map solution.",
            testing_questions=["How does it handle duplicate numbers?"],
        )

        res = execute_leetcode_background_pipeline(
            to_phone="+1234567890",
            chat_id="9999",
            notion_client=mock_notion,
            whatsapp_client=mock_wa,
            telegram_client=mock_tg,
        )

        assert res["status"] == "ok"
        assert res["track"] == "NeetCode 250"
        assert res["category"] == "Arrays & Hashing"
        assert "Solve Two Sum" in res["completed_tasks"]
        assert res["neetcode_updated"] is True
        assert mock_notion.create_leetcode_log_row.called
        assert mock_notion.find_and_complete_leetcode_tasks.called
        assert mock_notion.link_task_to_subject.called


def test_github_webhook_endpoint():
    """Test /webhook/github endpoint handling push and ping events."""
    client = TestClient(app)

    # 1. Ping event
    ping_resp = client.post("/webhook/github", headers={"X-GitHub-Event": "ping"}, json={})
    assert ping_resp.status_code == 200
    assert ping_resp.json() == {"status": "pong"}

    # 2. Push event with commits
    push_payload = {
        "repository": {"full_name": "RohanMali2003/Leetcode"},
        "commits": [{"id": "abc1234", "message": "Add Two Sum solution"}],
    }
    with patch("app.main.execute_leetcode_background_pipeline") as mock_pipeline:
        push_resp = client.post(
            "/webhook/github",
            headers={"X-GitHub-Event": "push"},
            json=push_payload,
        )
        assert push_resp.status_code == 200
        assert push_resp.json()["status"] == "ok"
