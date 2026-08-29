"""Sunday Evening Life & Study Velocity Executive Digest Service for Ocean."""

from datetime import datetime, timedelta, timezone
import logging
import os
import re
from typing import Any, Dict, List, Optional, Tuple

from app.ai import DEFAULT_GEMINI_MODEL, generate_structured, get_gemini_client, get_gemini_model
from app.notion_client import NotionAssistantClient, clean_math_and_markdown
from app.notion_utils import (
    extract_page_title as _extract_page_title,
    extract_page_url as _extract_page_url,
)
from app.notifier import send_notification
from app.schemas import WeeklyVelocityReport
from app.telegram_client import TelegramAssistantClient
from app.whatsapp_client import WhatsAppAssistantClient

logger = logging.getLogger(__name__)



WEEKLY_DIGEST_SYSTEM_INSTRUCTION = (
    "You are an elite executive coach, research mentor, and velocity strategist for Ocean.\n"
    "Your objective is to evaluate the user's past week across Tasks, Research & Learning Subjects, Problem Solving, and Deep-Dives.\n\n"
    "Strict Requirements:\n"
    "1. Calculate an accurate Velocity Score (0 to 100) reflecting momentum, completion rate, and intellectual depth.\n"
    "2. Provide an honest, inspiring Verdict phrase (e.g. 'High Momentum', 'Steady Execution', 'Breakthrough Week', 'Rebalancing Needed').\n"
    "3. Synthesize:\n"
    "   - A 1-sentence Executive Headline\n"
    "   - Key Milestones & Completed Highlights\n"
    "   - Learning & Research Progress (Subjects, papers, concepts mastered)\n"
    "   - Algorithmic / LeetCode Summary (if present)\n"
    "   - Bottlenecks / Stalled Tasks carried over\n"
    "   - Top 3 High-Leverage Strategic Priorities for Next Week\n"
    "4. FORMATTING RULES:\n"
    "   - DO NOT use LaTeX math notation or dollar signs (write O(N), 10^9, N directly, NEVER $O(N)$ or $10^9$).\n"
    "   - DO NOT use double asterisks (**). Use clean standard markdown formatting.\n"
)



def _is_system_generated_page(title: str, tags: List[str]) -> bool:
    """Detect automated / system review pages so they are never counted as user tasks."""
    norm = title.lower().strip()
    if any(
        kw in norm
        for kw in (
            "weekly velocity review",
            "notion cleanup & duplicate review",
            "cleanup & duplicate review",
            "duplicate review",
            "system docs",
            "weekly review",
        )
    ):
        return True
    if any(t.lower() in ("system", "review", "audit", "meta", "digest") for t in tags):
        return True
    return False


def fetch_past_week_workspace_activity(
    notion_client: Optional[NotionAssistantClient] = None,
    days: int = 7,
) -> Dict[str, Any]:
    """Query Notion databases to aggregate activity, completions, and roadmaps from the past week."""
    notion = notion_client or NotionAssistantClient()
    client = notion.client
    if client is None:
        raise RuntimeError("Notion client is not initialized")

    cutoff_dt = datetime.now(timezone.utc) - timedelta(days=days)
    cutoff_iso = cutoff_dt.isoformat()

    tasks_completed = []
    tasks_in_progress = []
    tasks_pending = []
    tasks_overdue = []

    subjects_active = []
    resources_logged = []
    daily_notes = []

    # 1. Fetch Tasks
    if notion.tasks_db_id:
        try:
            res = notion._query_database(
                database_id=notion.tasks_db_id,
                page_size=100,
            )
            for page in res.get("results", []):
                title = _extract_page_title(page)
                url = _extract_page_url(page)
                props = page.get("properties", {})
                status = ""
                if "Status" in props and props["Status"].get("status"):
                    status = props["Status"]["status"].get("name", "")

                due_date = ""
                if "Due Date" in props and props["Due Date"].get("date"):
                    due_date = props["Due Date"]["date"].get("start", "")

                tags = []
                if "Tags" in props and props["Tags"].get("multi_select"):
                    tags = [t.get("name", "") for t in props["Tags"]["multi_select"]]

                # Exclude internal system review pages from user accomplishments & metrics
                if _is_system_generated_page(title, tags):
                    continue

                task_obj = {
                    "id": page.get("id"),
                    "title": title,
                    "url": url,
                    "status": status,
                    "due_date": due_date,
                    "tags": tags,
                }

                if status == "Done":
                    tasks_completed.append(task_obj)
                elif status == "In progress":
                    tasks_in_progress.append(task_obj)
                else:
                    tasks_pending.append(task_obj)

                # Check if overdue
                if due_date and status != "Done":
                    try:
                        due_dt = datetime.fromisoformat(due_date.split("T")[0]).replace(tzinfo=timezone.utc)
                        if due_dt < datetime.now(timezone.utc):
                            tasks_overdue.append(task_obj)
                    except Exception:
                        pass
        except Exception as exc:
            logger.error("Failed to query tasks for weekly digest: %s", exc)

    # 2. Fetch Subjects & Roadmaps
    if notion.subjects_db_id:
        try:
            res = notion._query_database(
                database_id=notion.subjects_db_id,
                page_size=50,
            )
            for page in res.get("results", []):
                title = _extract_page_title(page)
                url = _extract_page_url(page)
                props = page.get("properties", {})
                status = ""
                if "Status" in props and props["Status"].get("status"):
                    status = props["Status"]["status"].get("name", "")

                created_time = page.get("created_time", "")
                subjects_active.append({
                    "id": page.get("id"),
                    "title": title,
                    "url": url,
                    "status": status,
                    "created_time": created_time,
                })
        except Exception as exc:
            logger.error("Failed to query subjects for weekly digest: %s", exc)

    # 3. Fetch Resources
    if notion.resources_db_id:
        try:
            res = notion._query_database(
                database_id=notion.resources_db_id,
                page_size=50,
            )
            for page in res.get("results", []):
                title = _extract_page_title(page)
                url = _extract_page_url(page)
                props = page.get("properties", {})
                res_type = ""
                if "Type" in props and props["Type"].get("select"):
                    res_type = props["Type"]["select"].get("name", "")
                link_url = ""
                if "URL" in props and props["URL"].get("url"):
                    link_url = props["URL"].get("url", "")

                resources_logged.append({
                    "id": page.get("id"),
                    "title": title,
                    "url": url,
                    "link_url": link_url,
                    "type": res_type,
                })
        except Exception as exc:
            logger.error("Failed to query resources for weekly digest: %s", exc)

    # 4. Fetch LeetCode Logs
    leetcode_logs = []
    try:
        leetcode_logs = notion.get_recent_leetcode_logs(days=days)
    except Exception as exc:
        logger.error("Failed to query LeetCode logs for weekly digest: %s", exc)

    # 5. Fetch Finance Activity
    finance_summary = None
    try:
        from app.finance_service import query_spending_summary
        finance_summary = query_spending_summary(period="this_week", notion_client=notion)
    except Exception as fin_exc:
        logger.debug("Failed to query finance activity for weekly digest: %s", fin_exc)

    return {
        "cutoff_days": days,
        "tasks_completed": tasks_completed,
        "tasks_in_progress": tasks_in_progress,
        "tasks_pending": tasks_pending,
        "tasks_overdue": tasks_overdue,
        "subjects": subjects_active,
        "resources": resources_logged,
        "leetcode_logs": leetcode_logs,
        "finance_summary": finance_summary,
        "total_completed": len(tasks_completed),
        "total_in_progress": len(tasks_in_progress),
        "total_pending": len(tasks_pending),
        "total_overdue": len(tasks_overdue),
        "total_leetcode": len(leetcode_logs),
    }


def synthesize_velocity_digest(
    activity_data: Dict[str, Any],
) -> WeeklyVelocityReport:
    """Evaluate activity dataset via Gemini and generate structured WeeklyVelocityReport."""
    client = get_gemini_client()

    completed_list = [t["title"] for t in activity_data.get("tasks_completed", [])]
    in_progress_list = [t["title"] for t in activity_data.get("tasks_in_progress", [])]
    overdue_list = [t["title"] for t in activity_data.get("tasks_overdue", [])]
    subjects_list = [s["title"] for s in activity_data.get("subjects", [])]
    resources_list = [f"{r['title']} ({r['type']})" for r in activity_data.get("resources", [])]
    leetcode_list = [
        f"{l['title']} ({l.get('difficulty', 'Medium')}) [{l.get('track', 'Practice')}]: {l.get('verdict', 'Solved')}"
        for l in activity_data.get("leetcode_logs", [])
    ]

    prompt = (
        f"PAST {activity_data.get('cutoff_days', 7)} DAYS ACTIVITY SUMMARY:\n\n"
        f"Tasks Completed ({len(completed_list)}):\n" + "\n".join(f"- {c}" for c in completed_list[:25]) + "\n\n"
        f"Tasks In Progress ({len(in_progress_list)}):\n" + "\n".join(f"- {p}" for p in in_progress_list[:15]) + "\n\n"
        f"Tasks Overdue / Stalled ({len(overdue_list)}):\n" + "\n".join(f"- {o}" for o in overdue_list[:10]) + "\n\n"
        f"Active Study Subjects ({len(subjects_list)}):\n" + "\n".join(f"- {s}" for s in subjects_list[:10]) + "\n\n"
        f"LeetCode Problems Solved ({len(leetcode_list)}):\n" + ("\n".join(f"- {lc}" for lc in leetcode_list[:20]) if leetcode_list else "- None logged this week.") + "\n\n"
        f"Resources & Papers Logged ({len(resources_list)}):\n" + "\n".join(f"- {r}" for r in resources_list[:15]) + "\n\n"
        "Please provide your structured Weekly Velocity Report."
    )

    total_comp = len(completed_list) + len(leetcode_list)
    total_pend = len(in_progress_list) + len(overdue_list)
    score = min(100, max(40, int((total_comp / max(1, total_comp + total_pend)) * 100)))
    
    lc_summary_text = None
    if leetcode_list:
        lc_summary_text = f"Solved {len(leetcode_list)} LeetCode problem(s) across NeetCode 250, Dailies, and Contests."

    fallback_report = WeeklyVelocityReport(
        velocity_score=score,
        verdict="Steady Execution" if score >= 70 else "Rebalancing Needed",
        headline=f"Completed {len(completed_list)} tasks and solved {len(leetcode_list)} LeetCode problems.",
        tasks_completed_count=len(completed_list),
        tasks_pending_count=total_pend,
        completed_highlights=completed_list[:5],
        learning_progress=subjects_list[:4],
        leetcode_summary=lc_summary_text,
        bottlenecks=overdue_list[:3],
        next_week_priorities=["Advance core research subjects", "Advance NeetCode 250 roadmap", "Clear pending high-priority tasks"],
    )

    client = get_gemini_client()
    model_target = os.getenv("GEMINI_DIGEST_MODEL", os.getenv("GEMINI_MODEL", DEFAULT_GEMINI_MODEL))
    report = generate_structured(
        prompt=prompt,
        schema=WeeklyVelocityReport,
        system_instruction=WEEKLY_DIGEST_SYSTEM_INSTRUCTION,
        fallback_default=fallback_report,
        model=model_target,
        client=client,
    )

    report.tasks_completed_count = len(completed_list)
    report.tasks_pending_count = len(in_progress_list) + len(overdue_list)
    if not report.leetcode_summary and lc_summary_text:
        report.leetcode_summary = lc_summary_text

    # Format clean WhatsApp / Telegram Markdown
    score_emoji = "⚡" if report.velocity_score >= 80 else "📈"
    lines = [
        f"📊 *Ocean Weekly Velocity Digest*",
        f"{score_emoji} *Score:* {report.velocity_score}/100 • *Verdict:* {report.verdict}",
        f"🎯 *Headline:* {clean_math_and_markdown(report.headline, for_whatsapp=True)}\n",
    ]

    if report.completed_highlights:
        lines.append("🏆 *Key Accomplishments:*")
        for h in report.completed_highlights[:4]:
            lines.append(f"• {clean_math_and_markdown(h, for_whatsapp=True)}")
        lines.append("")

    if report.learning_progress:
        lines.append("🏛️ *Research & Learning:*")
        for l in report.learning_progress[:3]:
            lines.append(f"• {clean_math_and_markdown(l, for_whatsapp=True)}")
        lines.append("")

    if report.leetcode_summary:
        lines.append("💻 *LeetCode & Algorithms:*")
        lines.append(f"• {clean_math_and_markdown(report.leetcode_summary, for_whatsapp=True)}\n")

    fin_sum = activity_data.get("finance_summary")
    if fin_sum and fin_sum.get("total_spent_usd", 0) > 0:
        lines.append("💰 *Financial Intelligence:*")
        spent_usd = fin_sum.get("total_spent_usd", 0)
        spent_inr = fin_sum.get("total_spent_inr", 0)
        lines.append(f"• Weekly Spent: ${spent_usd:,.2f} USD (₹{spent_inr:,.2f} INR)")
        cats = fin_sum.get("category_totals", {})
        if cats:
            top_cats = sorted(cats.items(), key=lambda x: x[1], reverse=True)[:3]
            cat_str = ", ".join(f"{c}: ${a:.0f}" for c, a in top_cats)
            lines.append(f"• Top Outlays: {cat_str}")
        lines.append("")

    if report.bottlenecks:
        lines.append("⚠️ *Carried Over / Bottlenecks:*")
        for b in report.bottlenecks[:3]:
            lines.append(f"• {clean_math_and_markdown(b, for_whatsapp=True)}")
        lines.append("")

    if report.next_week_priorities:
        lines.append("🚀 *Strategic Priorities for Next Week:*")
        for p in report.next_week_priorities[:3]:
            lines.append(f"• {clean_math_and_markdown(p, for_whatsapp=True)}")

    report.full_digest_markdown = "\n".join(lines).strip()
    return report


def create_notion_weekly_review_page(
    report: WeeklyVelocityReport,
    notion_client: Optional[NotionAssistantClient] = None,
    leetcode_logs: Optional[List[Dict[str, Any]]] = None,
) -> Tuple[str, str]:
    """Create or update a structured Weekly Review page in Notion. Returns (page_id, page_url)."""
    notion = notion_client or NotionAssistantClient()
    client = notion.client
    if client is None:
        raise RuntimeError("Notion client is not initialized")

    today_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    page_title = f"📈 Weekly Velocity Review — {today_str}"

    parent_id = notion.tasks_db_id or notion.subjects_db_id
    parent_obj = {"database_id": parent_id} if parent_id else {"page_id": parent_id}

    # Search if this review page already exists in Notion to avoid duplicate task rows
    existing_page_id = None
    existing_page_url = None
    if notion.tasks_db_id:
        try:
            query_res = notion._query_database(
                database_id=notion.tasks_db_id,
                filter_obj={"property": "Task name", "title": {"equals": page_title}},
                page_size=1,
            )
            results = query_res.get("results", [])
            if results:
                existing_page_id = results[0].get("id")
                existing_page_url = _extract_page_url(results[0])
        except Exception as q_err:
            logger.debug("Could not query existing weekly review page: %s", q_err)

    blocks: List[Dict[str, Any]] = [
        {
            "object": "block",
            "type": "callout",
            "callout": {
                "icon": {"type": "emoji", "emoji": "⚡"},
                "rich_text": [
                    {
                        "type": "text",
                        "text": {"content": f"Velocity Score: {report.velocity_score}/100 • {report.verdict}\n"},
                        "annotations": {"bold": True},
                    },
                    {
                        "type": "text",
                        "text": {"content": f"{clean_math_and_markdown(report.headline)}\n"},
                    },
                    {
                        "type": "text",
                        "text": {"content": f"Tasks Completed: {report.tasks_completed_count} | Pending/Carried Over: {report.tasks_pending_count}"},
                        "annotations": {"italic": True},
                    },
                ],
            },
        },
        {"object": "block", "type": "divider", "divider": {}},
        {
            "object": "block",
            "type": "heading_2",
            "heading_2": {"rich_text": [{"type": "text", "text": {"content": "🏆 Key Milestones & Accomplishments"}}]},
        },
    ]

    for h in report.completed_highlights:
        blocks.append({
            "object": "block",
            "type": "bulleted_list_item",
            "bulleted_list_item": {"rich_text": [{"type": "text", "text": {"content": clean_math_and_markdown(h)}}]},
        })

    if report.learning_progress:
        blocks.append({
            "object": "block",
            "type": "heading_2",
            "heading_2": {"rich_text": [{"type": "text", "text": {"content": "🏛️ Research & Study Velocity"}}]},
        })
        for l in report.learning_progress:
            blocks.append({
                "object": "block",
                "type": "bulleted_list_item",
                "bulleted_list_item": {"rich_text": [{"type": "text", "text": {"content": clean_math_and_markdown(l)}}]},
            })

    if report.leetcode_summary or leetcode_logs:
        blocks.append({
            "object": "block",
            "type": "heading_2",
            "heading_2": {"rich_text": [{"type": "text", "text": {"content": "💻 Algorithmic Practice & NeetCode Review"}}]},
        })
        if report.leetcode_summary:
            blocks.append({
                "object": "block",
                "type": "paragraph",
                "paragraph": {"rich_text": [{"type": "text", "text": {"content": clean_math_and_markdown(report.leetcode_summary)}}]},
            })
        if leetcode_logs:
            for lc in leetcode_logs[:15]:
                lc_title = lc.get("title", "Problem")
                lc_diff = lc.get("difficulty", "Medium")
                lc_track = lc.get("track", "Practice")
                lc_verdict = lc.get("verdict", "Solved")
                lc_url = lc.get("url")

                rt_elements = [
                    {"type": "text", "text": {"content": f"[{lc_track}] ", "annotations": {"bold": True, "color": "blue"}}},
                ]
                if lc_url:
                    rt_elements.append({"type": "text", "text": {"content": lc_title, "link": {"url": lc_url}}, "annotations": {"bold": True}})
                else:
                    rt_elements.append({"type": "text", "text": {"content": lc_title}, "annotations": {"bold": True}})
                rt_elements.append({"type": "text", "text": {"content": f" • {lc_diff} • {lc_verdict}"}})

                blocks.append({
                    "object": "block",
                    "type": "bulleted_list_item",
                    "bulleted_list_item": {"rich_text": rt_elements},
                })

    fin_data = getattr(report, "finance_summary", None) or {}
    if fin_data and fin_data.get("total_spent_usd", 0) > 0:
        blocks.append({
            "object": "block",
            "type": "heading_2",
            "heading_2": {"rich_text": [{"type": "text", "text": {"content": "💰 Financial Pacing & Outlays"}}]},
        })
        blocks.append({
            "object": "block",
            "type": "paragraph",
            "paragraph": {
                "rich_text": [
                    {
                        "type": "text",
                        "text": {"content": f"Total Spent This Week: ${fin_data.get('total_spent_usd', 0):,.2f} USD (₹{fin_data.get('total_spent_inr', 0):,.2f} INR)"},
                    }
                ]
            },
        })

    if report.bottlenecks:
        blocks.append({
            "object": "block",
            "type": "heading_2",
            "heading_2": {"rich_text": [{"type": "text", "text": {"content": "⚠️ Friction Points & Carryover Items"}}]},
        })
        for b in report.bottlenecks:
            blocks.append({
                "object": "block",
                "type": "bulleted_list_item",
                "bulleted_list_item": {"rich_text": [{"type": "text", "text": {"content": clean_math_and_markdown(b)}}]},
            })

    if report.next_week_priorities:
        blocks.append({
            "object": "block",
            "type": "heading_2",
            "heading_2": {"rich_text": [{"type": "text", "text": {"content": "🚀 Strategic Focus Areas for Next Week"}}]},
        })
        for idx, p in enumerate(report.next_week_priorities, 1):
            blocks.append({
                "object": "block",
                "type": "numbered_list_item",
                "numbered_list_item": {"rich_text": [{"type": "text", "text": {"content": clean_math_and_markdown(p)}}]},
            })

    # If existing page exists, update its content blocks
    if existing_page_id:
        try:
            old_blocks = notion._request_with_retry(client.blocks.children.list, block_id=existing_page_id)
            for b in old_blocks.get("results", []):
                try:
                    notion._request_with_retry(client.blocks.delete, block_id=b["id"])
                except Exception:
                    pass
            notion._request_with_retry(client.blocks.children.append, block_id=existing_page_id, children=blocks)
            return existing_page_id, existing_page_url or f"https://www.notion.so/{existing_page_id.replace('-', '')}"
        except Exception as update_err:
            logger.warning("Failed to update existing weekly review page (%s). Recreating.", update_err)

    # Create page in Tasks DB or generic parent
    try:
        new_page = notion._request_with_retry(
            client.pages.create,
            parent={"database_id": notion.tasks_db_id},
            properties={
                "Task name": {"title": [{"text": {"content": page_title}}]},
                "Tags": {"multi_select": [{"name": "System"}]},
                "Status": {"status": {"name": "Done"}},
            },
            children=blocks,
        )
        page_id = new_page.get("id", "")
        page_url = _extract_page_url(new_page)
        return page_id, page_url
    except Exception as create_err:
        logger.warning("Could not create in Tasks DB (%s). Attempting generic page create.", create_err)
        new_page = notion._request_with_retry(
            client.pages.create,
            parent=parent_obj,
            properties={"title": [{"text": {"content": page_title}}]},
            children=blocks,
        )
        page_id = new_page.get("id", "")
        page_url = _extract_page_url(new_page)
        return page_id, page_url


def execute_weekly_digest_pipeline(
    to_phone: Optional[str] = None,
    chat_id: Optional[str] = None,
    days: int = 7,
    notion_client: Optional[NotionAssistantClient] = None,
    whatsapp_client: Optional[WhatsAppAssistantClient] = None,
    telegram_client: Optional[TelegramAssistantClient] = None,
) -> Dict[str, Any]:
    """Execute complete Sunday velocity digest pipeline, log to Notion, clean up finished tasks, and send messages."""
    notion = notion_client or NotionAssistantClient()
    whatsapp = whatsapp_client or WhatsAppAssistantClient()
    telegram = telegram_client or TelegramAssistantClient()

    # 1. Fetch activity (including LeetCode logs)
    activity = fetch_past_week_workspace_activity(notion_client=notion, days=days)

    # 2. Synthesize with Gemini
    report = synthesize_velocity_digest(activity)

    # 3. Create Notion Weekly Review page
    page_id, page_url = "", ""
    try:
        page_id, page_url = create_notion_weekly_review_page(
            report,
            notion_client=notion,
            leetcode_logs=activity.get("leetcode_logs"),
        )
        report.notion_page_url = page_url
    except Exception as page_err:
        logger.error("Failed to create Notion Weekly Review page (%s)", page_err)

    # 4. Clean up / archive finished LeetCode tasks from Tasks Tracker
    archived_tasks_count = 0
    try:
        archived_tasks_count = notion.archive_completed_leetcode_tasks(days=days)
        logger.info("Weekly digest archived %d finished LeetCode tasks from Tasks Tracker", archived_tasks_count)
    except Exception as arch_err:
        logger.warning("Could not archive finished LeetCode tasks: %s", arch_err)

    # Append Notion link to message if available
    delivery_text = report.full_digest_markdown
    if page_url:
        delivery_text += f"\n\n🔗 *Notion Weekly Review:* {page_url}"

    # 5. Deliver multichannel notifications
    send_notification(
        delivery_text,
        to_phone=to_phone,
        chat_id=chat_id,
        preview_url=bool(page_url),
        whatsapp_client=whatsapp,
        telegram_client=telegram,
    )

    return {
        "status": "ok",
        "velocity_score": report.velocity_score,
        "verdict": report.verdict,
        "headline": report.headline,
        "notion_page_url": page_url,
        "archived_leetcode_tasks": archived_tasks_count,
        "digest_text": delivery_text,
        "report": report,
    }

