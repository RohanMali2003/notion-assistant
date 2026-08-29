from enum import Enum
from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, Field


# --- Stage 1: Module Classification Schema ---

class ModuleEnum(str, Enum):
    """Supported module categories for Stage 1 classification."""
    TASKS = "TASKS"
    TASK_ACTION = "TASK_ACTION"
    BATCH_TASK_ACTION = "BATCH_TASK_ACTION"
    DOCUMENT_APPEND = "DOCUMENT_APPEND"
    MEMORY_CONTROL = "MEMORY_CONTROL"
    MIND = "MIND"
    LEARNING = "LEARNING"
    LEETCODE = "LEETCODE"
    SEARCH = "SEARCH"
    DIGEST = "DIGEST"
    MOTION = "MOTION"
    EXECUTIVE = "EXECUTIVE"
    ROLLBACK = "ROLLBACK"
    COMPOUND = "COMPOUND"
    FINANCES = "FINANCES"
    CONVERSATION = "CONVERSATION"
    EVIDENCE_ANALYSIS = "EVIDENCE_ANALYSIS"
    REFERENCE_STORAGE = "REFERENCE_STORAGE"


class ModuleClassification(BaseModel):
    """Stage 1: Lightweight classification schema deciding target module."""
    module: Literal[
        "TASKS",
        "TASK_ACTION",
        "BATCH_TASK_ACTION",
        "DOCUMENT_APPEND",
        "MEMORY_CONTROL",
        "MIND",
        "LEARNING",
        "LEETCODE",
        "SEARCH",
        "DIGEST",
        "MOTION",
        "EXECUTIVE",
        "ROLLBACK",
        "COMPOUND",
        "FINANCES",
        "CONVERSATION",
        "EVIDENCE_ANALYSIS",
        "REFERENCE_STORAGE",
    ] = Field(
        ...,
        description="The target module: TASKS, TASK_ACTION, BATCH_TASK_ACTION, DOCUMENT_APPEND, MEMORY_CONTROL, MIND, LEARNING, LEETCODE, SEARCH, DIGEST, MOTION, EXECUTIVE, ROLLBACK, COMPOUND, FINANCES, CONVERSATION, EVIDENCE_ANALYSIS, or REFERENCE_STORAGE."
    )
    raw_text: str = Field(
        default="",
        description="The raw message text passed through."
    )


# --- Stage 2: Module-Specific Schemas ---

class TaskAnalysis(BaseModel):
    """Structured output schema for TASKS module (create/query/update tasks and logs)."""
    intent: Literal["CREATE_TASK", "DAILY_LOG", "QUERY_PENDING", "UPDATE_TASK", "QUERY_TODAY"]
    title: str = ""
    priority: Literal["High", "Medium", "Low"] = "Medium"
    tag: Literal[
        "Finances",
        "UMass Admin",
        "Writing",
        "Personal Site",
        "Substack",
        "Open Source",
        "Learning",
        "Leetcode",
        "Projects",
        "Schoolwork",
        "Miscellaneous",
    ] = "Miscellaneous"
    due_date: Optional[str] = None
    description: Optional[str] = None
    log_content: Optional[str] = None
    target_status: Optional[Literal["In progress", "Done", "Not started"]] = None
    new_due_date: Optional[str] = None
    priority_filter: Optional[Literal["High", "Medium", "Low"]] = None
    tag_filter: Optional[str] = None
    offset: int = 0
    limit: int = Field(
        default=50,
        description="Max number of tasks to return for query intent (default 50 for full/unbounded queries, or specific number requested by user)."
    )
    is_followup: bool = False


# Alias for backward compatibility
AgentAction = TaskAnalysis


class MindEntry(BaseModel):
    """Structured output schema for MIND module (substack drafts, rambling, daily logs)."""
    entry_type: Literal["DRAFT_SUBSTACK", "SUBSTACK_DRAFT", "RAMBLING", "DAILY_LOG"] = Field(
        default="DAILY_LOG",
        description="Type of mind entry: DRAFT_SUBSTACK (or SUBSTACK_DRAFT), RAMBLING, or DAILY_LOG."
    )
    title: Optional[str] = Field(
        default=None,
        description="Optional headline or title for the entry or draft."
    )
    core_thesis: Optional[str] = Field(
        default=None,
        description="One-sentence core thesis extracted from the entry."
    )
    content: str = Field(
        default="",
        description="The main text, thoughts, rambling, or drafted content."
    )
    summary: Optional[str] = Field(
        default=None,
        description="Brief summary or takeaway."
    )
    tags: List[str] = Field(
        default_factory=list,
        description="Tags or topics associated with the entry."
    )

    @property
    def sub_intent(self) -> str:
        """Alias for entry_type normalized to DRAFT_SUBSTACK, RAMBLING, or DAILY_LOG."""
        if self.entry_type == "SUBSTACK_DRAFT":
            return "DRAFT_SUBSTACK"
        return self.entry_type



class LearningRequest(BaseModel):
    """Structured output schema for LEARNING module (new study topic requests)."""
    topic: str = Field(
        default="",
        description="Subject or topic to study (e.g. Distributed Systems, Rust Borrow Checker)."
    )
    category: Optional[str] = Field(
        default=None,
        description="Broader subject domain (e.g. Computer Science, Math, Systems)."
    )
    goal: Optional[str] = Field(
        default=None,
        description="Specific learning objective, subtopic, or questions to answer."
    )
    proficiency_level: Optional[Literal["Beginner", "Intermediate", "Advanced"]] = Field(
        default=None,
        description="Target proficiency or difficulty level."
    )
    resources_requested: Optional[str] = Field(
        default=None,
        description="Requested study materials (e.g. roadmap, books, papers, tutorials)."
    )


# --- Learning Synthesis & Resource Schemas ---

LearningTagLiteral = Literal["Learning"]
LEARNING_TAG: LearningTagLiteral = "Learning"

ResourceTypeLiteral = Literal["Article", "Video", "Docs", "Paper"]


class VerifiedResource(BaseModel):
    """Schema representing a link verified via live HTTP liveness check."""
    name: str = Field(
        default="",
        description="Resource title or concise descriptive name."
    )
    url: str = Field(
        ...,
        description="Live, verified URL."
    )
    resource_type: ResourceTypeLiteral = Field(
        default="Article",
        description="Inferred resource type: Article, Video, Docs, or Paper."
    )
    summary: Optional[str] = Field(
        default=None,
        description="Brief 1-sentence overview of what this resource covers."
    )


class LearningPlanSynthesis(BaseModel):
    """Synthesized learning plan compiled via Gemini with web search grounding."""
    subject_title: str = Field(
        default="",
        description="Subject title (e.g. Distributed Systems Fundamentals)."
    )
    curriculum_topics: List[str] = Field(
        default_factory=list,
        description="Flat continuous numbered list of novice-level topics without headers or groupings."
    )
    starter_tasks: List[str] = Field(
        default_factory=list,
        description="1-3 concrete, immediately actionable first steps to begin studying."
    )
    surfaced_resources: List[Dict[str, str]] = Field(
        default_factory=list,
        description="Surfaced resource links with url and title from grounding."
    )


class LeetcodeReviewRequest(BaseModel):
    """Structured output schema for LEETCODE module (problem review requests)."""
    problem_name: str = Field(
        default="",
        description="Problem name or title (e.g. 'Two Sum', 'Trapping Rain Water')."
    )
    problem_number: Optional[int] = Field(
        default=None,
        description="LeetCode problem number if specified."
    )
    difficulty: Optional[Literal["Easy", "Medium", "Hard"]] = Field(
        default=None,
        description="Problem difficulty rating."
    )
    patterns: List[str] = Field(
        default_factory=list,
        description="Algorithmic patterns (e.g. ['Two Pointers', 'Dynamic Programming'])."
    )
    review_notes: Optional[str] = Field(
        default=None,
        description="Key takeaways, pitfalls, edge cases, time/space complexity or review notes."
    )
    status: Optional[Literal["Solved", "Review Needed", "Failed", "Mastered"]] = Field(
        default=None,
        description="Current mastery status."
    )


class LeetcodeCommitData(BaseModel):
    """Schema representing commit data pulled from LeetHub GitHub repo."""
    commit_sha: str = Field(default="", description="Latest commit SHA hash.")
    commit_message: str = Field(default="", description="Commit message generated by LeetHub.")
    problem_title: str = Field(default="", description="Problem title extracted from commit or README.")
    problem_slug: str = Field(default="", description="LeetCode URL slug for the problem.")
    problem_number: Optional[int] = Field(default=None, description="Problem number if parsed.")
    code: str = Field(default="", description="Extracted solution source code.")
    code_file_name: str = Field(default="", description="Name of the solution file.")
    readme_content: Optional[str] = Field(default=None, description="Extracted README content if present.")


class LeetcodeProblemDetails(BaseModel):
    """Schema representing metadata and constraints fetched from LeetCode GraphQL API."""
    title: str = Field(default="", description="Official LeetCode problem title.")
    title_slug: str = Field(default="", description="Official LeetCode problem slug.")
    difficulty: Optional[str] = Field(default=None, description="Difficulty (Easy, Medium, Hard).")
    constraints: List[str] = Field(default_factory=list, description="Extracted problem constraints list.")
    raw_content_html: Optional[str] = Field(default=None, description="Raw problem description HTML.")
    topic_tags: List[str] = Field(default_factory=list, description="Topic tags/categories.")


class LeetcodeReviewResult(BaseModel):
    """Schema representing the completed Gemini LeetCode code review."""
    problem_title: str = Field(default="", description="Problem title.")
    problem_slug: str = Field(default="", description="Problem slug.")
    problem_number: Optional[int] = Field(default=None, description="Problem number.")
    difficulty: Optional[str] = Field(default=None, description="Difficulty rating.")
    verdict: str = Field(default="Correct", description="Review verdict (e.g. Correct, Incorrect, Suboptimal).")
    time_complexity: Optional[str] = Field(default=None, description="Evaluated Time Complexity.")
    space_complexity: Optional[str] = Field(default=None, description="Evaluated Space Complexity.")
    is_optimal: bool = Field(default=True, description="Whether approach is optimal given constraints.")
    review_summary: str = Field(default="", description="Concise assessment and evaluation breakdown.")
    testing_questions: List[str] = Field(default_factory=list, description="Targeted logic-testing questions.")
    full_review_text: str = Field(default="", description="Full formatted review text for messaging/Notion.")
    fallback_mode: bool = Field(default=False, description="True if constraints were unavailable and reviewed code-only.")
    notion_page_url: Optional[str] = Field(default=None, description="Link to created Notion page.")


# --- Common & Telegram Schemas ---

class ReminderItem(BaseModel):
    """Schema representing a Notion task or reminder item."""
    page_id: str
    title: str
    due_date: Optional[str] = None
    status: Optional[str] = None
    details: Optional[str] = None


class TelegramMessage(BaseModel):
    """Schema representing an incoming Telegram message."""
    message_id: int
    chat_id: int
    text: Optional[str] = None
    sender_name: Optional[str] = None


class TelegramWebhookUpdate(BaseModel):
    """Schema representing a Telegram Webhook Update payload."""
    update_id: int
    message: Optional[Dict[str, Any]] = None


class WebhookResponse(BaseModel):
    """Standard API response for webhooks and health endpoints."""
    status: str = "ok"
    message: Optional[str] = None


# --- Ocean v2.2: Weekly Digest & Second-Brain Search Schemas ---

class WeeklyVelocityReport(BaseModel):
    """Structured output schema for Sunday Weekly Velocity & Momentum Digest."""
    velocity_score: int = Field(default=85, description="Momentum/velocity score out of 100.")
    verdict: str = Field(default="High Momentum", description="Punchy verdict phrase (e.g. High Momentum, Steady Execution, Rebalancing Needed).")
    headline: str = Field(default="", description="1-sentence executive summary headline.")
    tasks_completed_count: int = Field(default=0, description="Count of completed tasks.")
    tasks_pending_count: int = Field(default=0, description="Count of carryover/pending tasks.")
    completed_highlights: List[str] = Field(default_factory=list, description="Top milestones and tasks completed this week.")
    learning_progress: List[str] = Field(default_factory=list, description="Subjects studied, papers digested, and concepts mastered.")
    leetcode_summary: Optional[str] = Field(default=None, description="LeetCode problems and algorithmic patterns practiced.")
    bottlenecks: List[str] = Field(default_factory=list, description="Carryover tasks, blocked items, or areas needing attention.")
    next_week_priorities: List[str] = Field(default_factory=list, description="Top 3 high-leverage focus areas for the upcoming week.")
    full_digest_markdown: str = Field(default="", description="Full clean formatted text for WhatsApp/Telegram delivery.")
    notion_page_url: Optional[str] = Field(default=None, description="Link to created Notion Weekly Review page.")


class SearchQueryAnalysis(BaseModel):
    """Structured output schema for Stage 2 Second-Brain Search parser."""
    query: str = Field(..., description="The core search query or question.")
    target_domain: Optional[str] = Field(default=None, description="Optional domain tag filter (e.g. AI Research, System Design).")
    time_filter: Optional[str] = Field(default=None, description="Optional relative time filter (e.g. yesterday, past week, last month).")
    search_type: Literal["QUESTION", "FIND_NOTES", "LIST_SUBJECTS", "LIST_TASKS", "FOLDER_EXPLORE", "PAGE_INSPECT", "ARCHIVE_SUGGEST"] = Field(
        default="QUESTION",
        description="Type of knowledge inquiry."
    )
    container_name: Optional[str] = Field(default=None, description="Target folder/container if exploring (e.g. Notes, Miscellaneous, Archive, YouTube).")
    page_name: Optional[str] = Field(default=None, description="Specific document/page name if inspecting content (e.g. year one budget, finances for umass fall).")


class SearchResultItem(BaseModel):
    """Represents a retrieved document or page from the Notion second brain."""
    title: str
    url: str
    category: str  # Subject, Resource, Task, Mind, Daily Log, Page, Folder
    domain_tag: Optional[str] = None
    snippet: str = ""
    last_edited_time: Optional[str] = None
    breadcrumb: Optional[str] = None


# --- Ocean v2.3: Dynamic Workspace Hierarchy & Page Explorer Schemas ---

class WorkspacePageNode(BaseModel):
    """Represents a page or container node in the dynamic Notion workspace hierarchy graph."""
    id: str
    title: str
    url: str = ""
    parent_type: str = "workspace"  # workspace, page_id, database_id, block_id
    parent_id: Optional[str] = None
    parent_title: Optional[str] = None
    breadcrumb: str = ""
    is_container: bool = False
    children_pages: List[Dict[str, str]] = Field(default_factory=list)
    last_edited_time: Optional[str] = None


class FolderExploreResult(BaseModel):
    """Result of exploring a Notion container page or folder."""
    status: str = "ok"
    container_title: str
    container_url: str = ""
    breadcrumb: str = ""
    subpages: List[Dict[str, str]] = Field(default_factory=list)  # list of {'title': ..., 'url': ..., 'id': ..., 'type': ...}
    reply_text: str = ""


class PageInspectResult(BaseModel):
    """Result of deeply inspecting and reading a Notion page's block content."""
    status: str = "ok"
    page_title: str
    page_url: str = ""
    breadcrumb: str = ""
    block_count: int = 0
    extracted_text: str = ""
    synthesis: str = ""
    reply_text: str = ""


# --- Ocean v3.0: Task Action & Document Append Schemas ---

class TaskActionType(str, Enum):
    """Supported task modification actions."""
    MARK_DONE = "MARK_DONE"
    MARK_IN_PROGRESS = "MARK_IN_PROGRESS"
    UPDATE_DUE_DATE = "UPDATE_DUE_DATE"
    DELETE_TASK = "DELETE_TASK"
    SET_PRIORITY = "SET_PRIORITY"


class TaskActionAnalysis(BaseModel):
    """Structured output schema for TASK_ACTION module (updating, rescheduling, completing, archiving tasks)."""
    action: Literal["MARK_DONE", "MARK_IN_PROGRESS", "UPDATE_DUE_DATE", "DELETE_TASK", "SET_PRIORITY"] = Field(
        ...,
        description="The action type to perform on the task."
    )
    task_target_title: str = Field(
        default="",
        description="Target task title or keyword to match against active tasks."
    )
    new_due_date_iso: Optional[str] = Field(
        default=None,
        description="New due date resolved in YYYY-MM-DD format (if action is UPDATE_DUE_DATE)."
    )
    new_status_name: Optional[Literal["Done", "In progress", "Not started"]] = Field(
        default=None,
        description="New status name to set."
    )
    new_priority: Optional[Literal["High", "Medium", "Low"]] = Field(
        default=None,
        description="New priority value to set (High, Medium, or Low). Use with SET_PRIORITY action."
    )
    ordinal_index: Optional[int] = Field(
        default=None,
        description="1-based ordinal index if user referenced a task by position from recent query (e.g., 1 for 'first task', 2 for 'second')."
    )
    confidence: float = Field(
        default=1.0,
        description="Confidence level of intent parsing."
    )


class WorkspaceEntryItem(BaseModel):
    """Single item entry to be added into a document or database."""
    title: str = Field(..., description="Title or core text of the item/book/note.")
    author: Optional[str] = Field(default=None, description="Author name if book/paper/article.")
    details: Optional[str] = Field(default=None, description="Additional notes, summary, or details.")
    status: Optional[str] = Field(default=None, description="Status (e.g. 'Want to Read', 'Reading', 'Read', 'To Do').")


class WorkspaceIngestAnalysis(BaseModel):
    """Structured output schema for DOCUMENT_APPEND and dynamic workspace ingestion (pages and databases like Reading List)."""
    target_name: str = Field(
        default="",
        description="Title of target Notion document or database (e.g. 'Reading List', 'Ideas for projects', 'Year 1 Budget', 'Notes')."
    )
    target_document_title: str = Field(
        default="",
        description="Alias for target_name for backward compatibility."
    )
    items: List[WorkspaceEntryItem] = Field(
        default_factory=list,
        description="List of items/books/bullets to add."
    )
    content_to_append: str = Field(
        default="",
        description="Text content, bullet point, idea, or item text to append if single item."
    )
    block_type: Literal["bulleted_list_item", "to_do", "paragraph", "callout"] = Field(
        default="bulleted_list_item",
        description="Type of block to append if target is a standard page: bulleted_list_item, to_do, paragraph, or callout."
    )
    default_status: Optional[str] = Field(
        default=None,
        description="Default status if target is a database with a Status property (e.g. 'Want to Read')."
    )

    def model_post_init(self, __context: Any) -> None:
        if not self.target_name and self.target_document_title:
            self.target_name = self.target_document_title
        elif not self.target_document_title and self.target_name:
            self.target_document_title = self.target_name
        if not self.items and self.content_to_append:
            self.items = [WorkspaceEntryItem(title=self.content_to_append, status=self.default_status)]
        elif self.items and not self.content_to_append:
            self.content_to_append = "\n".join(i.title for i in self.items)


# Alias for backward compatibility
DocumentAppendAnalysis = WorkspaceIngestAnalysis


class RollbackAnalysis(BaseModel):
    """Structured output schema for ROLLBACK module (undoing previous actions, deleting mistaken items, and compound correction)."""
    command: Literal["ROLLBACK_LAST", "ROLLBACK_SPECIFIC", "CORRECTION_AND_REROUTE"] = Field(
        default="ROLLBACK_LAST",
        description="Type of rollback: ROLLBACK_LAST (undo last action), ROLLBACK_SPECIFIC (undo specific named action), or CORRECTION_AND_REROUTE (undo last mistake and route remainder to new target)."
    )
    target_mutation_id: Optional[str] = Field(
        default=None,
        description="Specific mutation ID or target description if targeting a specific action."
    )
    correction_instruction: Optional[str] = Field(
        default=None,
        description="The follow-up correction command (e.g. 'put it in reading list')."
    )
    new_target_title: Optional[str] = Field(
        default=None,
        description="The target document or database to route into if corrective (e.g. 'Reading List', 'Notes')."
    )
    extracted_items: List[str] = Field(
        default_factory=list,
        description="List of item titles/content extracted from context or message to reroute (e.g. ['The Pragmatic Programmer', 'A Philosophy of Software Design'])."
    )


# --- Ocean v3.1: Memory Governance & Batch Action Schemas ---

class MemoryGovernanceAnalysis(BaseModel):
    """Structured output schema for MEMORY_CONTROL module (forget, update memory, inspect memory)."""
    command: Literal["FORGET", "UPDATE_STATUS", "INSPECT_MEMORY"] = Field(
        ...,
        description="Memory governance action: FORGET (soft-delete entity), UPDATE_STATUS (supersede old status), INSPECT_MEMORY (view active nodes)."
    )
    target_entity: str = Field(
        default="",
        description="Target entity name or keyword to forget, update, or inspect."
    )
    new_state_summary: Optional[str] = Field(
        default=None,
        description="Updated thesis or status summary if updating memory state."
    )


class BatchTaskActionAnalysis(BaseModel):
    """Structured output schema for BATCH_TASK_ACTION module (multi-task actions across tags, priorities, or queries)."""
    action: Literal["MARK_DONE", "MARK_IN_PROGRESS", "UPDATE_DUE_DATE", "DELETE_TASK", "SET_PRIORITY"] = Field(
        ...,
        description="The action type to perform across matching tasks."
    )
    tag_filter: Optional[str] = Field(
        default=None,
        description="Optional tag filter (e.g. 'UMass Admin', 'Leetcode', 'Finances')."
    )
    priority_filter: Optional[Literal["High", "Medium", "Low"]] = Field(
        default=None,
        description="Optional priority filter (High/Medium/Low)."
    )
    target_query: Optional[str] = Field(
        default=None,
        description="Optional title substring query matching multiple tasks."
    )
    new_due_date_iso: Optional[str] = Field(
        default=None,
        description="New due date resolved in YYYY-MM-DD format if action is UPDATE_DUE_DATE."
    )
    new_status_name: Optional[Literal["Done", "In progress", "Not started"]] = Field(
        default=None,
        description="New status name to set."
    )
    new_priority: Optional[Literal["High", "Medium", "Low"]] = Field(
        default=None,
        description="New priority to set (High/Medium/Low) if action is SET_PRIORITY."
    )

# --- Ocean v3.2: Compound Multi-Intent Schemas ---

class CompoundActionType(str, Enum):
    """Atomic action types that can be composed inside a CompoundPlan."""
    BATCH_DELETE    = "BATCH_DELETE"     # Archive all tasks matching target_query
    ARCHIVE_TASK    = "ARCHIVE_TASK"     # Archive a single named task
    TASK_SET_PRIO   = "TASK_SET_PRIO"    # Set priority on a single named task
    BATCH_SET_PRIO  = "BATCH_SET_PRIO"   # Set priority on all tasks matching target_query
    MOVE_TO_LIST    = "MOVE_TO_LIST"     # Add items to a workspace target (e.g. Reading List)
    MARK_DONE       = "MARK_DONE"        # Mark single task done
    BATCH_MARK_DONE = "BATCH_MARK_DONE"  # Mark multiple tasks done
    CREATE_TASK     = "CREATE_TASK"      # Create a new task
    MEMORY_NOTE     = "MEMORY_NOTE"      # Note or preference to save in long-term memory / Knowledge Graph
    UPDATE_MEMORY   = "UPDATE_MEMORY"    # Update status or fact in long-term memory / Knowledge Graph


class CompoundAction(BaseModel):
    """A single atomic step extracted from a compound multi-intent user message."""
    action_type: CompoundActionType = Field(
        ...,
        description="The type of atomic action to perform."
    )
    target_title: Optional[str] = Field(
        default=None,
        description="Exact or approximate title of a single target task (for ARCHIVE_TASK, TASK_SET_PRIO, MARK_DONE, CREATE_TASK)."
    )
    target_query: Optional[str] = Field(
        default=None,
        description="Keyword or tag to match multiple tasks (for BATCH_DELETE, BATCH_SET_PRIO, BATCH_MARK_DONE)."
    )
    priority: Optional[Literal["High", "Medium", "Low"]] = Field(
        default=None,
        description="Priority value to set (High, Medium, Low). Required for TASK_SET_PRIO and BATCH_SET_PRIO."
    )
    dest_target: Optional[str] = Field(
        default=None,
        description="Destination workspace page or database title (e.g. 'Reading List', 'Notes'). Required for MOVE_TO_LIST."
    )
    items: List[str] = Field(
        default_factory=list,
        description="List of item titles to move/add. Required for MOVE_TO_LIST."
    )
    due_date: Optional[str] = Field(
        default=None,
        description="Optional due date in YYYY-MM-DD format if creating or updating task."
    )
    memory_note: Optional[str] = Field(
        default=None,
        description="Fact, preference, or note content to save into Knowledge Graph for MEMORY_NOTE or UPDATE_MEMORY."
    )
    entity_name: Optional[str] = Field(
        default=None,
        description="Entity or topic name for MEMORY_NOTE or UPDATE_MEMORY (e.g. 'task viewing preference')."
    )


class CompoundPlan(BaseModel):
    """Structured multi-step plan extracted from a compound user message."""
    steps: List[CompoundAction] = Field(
        default_factory=list,
        description="Ordered list of atomic actions to execute sequentially."
    )


# --- Ocean v3.3: Finances Operating System Schemas ---

class ExpenseCategoryEnum(str, Enum):
    """Canonical expense categories matching Notion Transactions Tracker DB."""
    HOUSING = "🏠 Housing & Rent"
    GROCERIES = "🥗 Groceries & Essentials"
    FOOD_DINING = "☕ Food & Dining"
    TUITION_FEES = "🎓 Tuition & Uni Fees"
    TECH = "💻 Tech & Electronics"
    TRANSPORT = "🚗 Transport & Transit"
    BOOKS_SUPPLIES = "📚 Books & Supplies"
    HEALTH = "💊 Health & Insurance"
    SUBSCRIPTIONS = "🔄 Subscriptions & Utilities"
    TRAVEL_RELOCATION = "✈️ Travel & Relocation"
    INCOME = "💵 Income & Stipend"
    TRANSFER_WIRE = "🔄 Transfer & Wire"
    MISCELLANEOUS = "📦 Miscellaneous"


class CurrencyEnum(str, Enum):
    """Supported transaction currencies."""
    USD = "USD"
    INR = "INR"


class FinanceActionType(str, Enum):
    """Supported finance actions."""
    LOG_EXPENSE = "LOG_EXPENSE"
    LOG_INCOME = "LOG_INCOME"
    LOG_TRANSFER = "LOG_TRANSFER"
    QUERY_SPENDING = "QUERY_SPENDING"
    QUERY_BUDGET = "QUERY_BUDGET"
    QUERY_ACCOUNTS = "QUERY_ACCOUNTS"
    QUERY_BILLS = "QUERY_BILLS"
    MANAGE_SPLIT = "MANAGE_SPLIT"
    SETTLE_SPLIT = "SETTLE_SPLIT"


class FinanceSplitRecord(BaseModel):
    """Details of a bill split with roommates or peers."""
    is_split: bool = Field(default=False, description="True if bill is split with others.")
    split_with: List[str] = Field(default_factory=list, description="Names of roommates/peers (e.g. ['Rehan', 'Alex']).")
    total_people: int = Field(default=1, description="Total number of people splitting (including user).")
    my_share: Optional[float] = Field(default=None, description="User's portion of the amount in transaction currency.")
    their_share_each: Optional[float] = Field(default=None, description="Each roommate's portion of the amount in transaction currency.")
    notes: Optional[str] = Field(default=None, description="Additional split context or settlement notes.")


class FinanceActionAnalysis(BaseModel):
    """Structured output schema for FINANCES module."""
    action: Literal[
        "LOG_EXPENSE",
        "LOG_INCOME",
        "LOG_TRANSFER",
        "QUERY_SPENDING",
        "QUERY_BUDGET",
        "QUERY_ACCOUNTS",
        "QUERY_BILLS",
        "MANAGE_SPLIT",
        "SETTLE_SPLIT",
    ] = Field(
        default="LOG_EXPENSE",
        description="The finance action to perform."
    )
    item_or_merchant: str = Field(
        default="",
        description="Merchant name or expenditure item (e.g. 'Stop & Shop', 'Blue Wall', 'Target', 'Mint Mobile', 'Fall Tuition')."
    )
    amount: Optional[float] = Field(
        default=None,
        description="Numeric transaction amount parsed from user message."
    )
    currency: Literal["USD", "INR"] = Field(
        default="USD",
        description="Currency of the transaction: 'USD' ($) or 'INR' (₹)."
    )
    amount_usd: Optional[float] = Field(
        default=None,
        description="Explicit or computed USD amount."
    )
    amount_inr: Optional[float] = Field(
        default=None,
        description="Explicit or computed INR amount."
    )
    category: Optional[str] = Field(
        default=None,
        description="Inferred or specified category (e.g. '🥗 Groceries & Essentials', '☕ Food & Dining', '🏠 Housing & Rent', etc.)."
    )
    account: Optional[str] = Field(
        default=None,
        description="Payment account or card used (e.g. 'Chase Checking', 'Discover it Credit Card', 'ICICI Forex Card', 'Cash USD', 'HDFC INR')."
    )
    date_iso: Optional[str] = Field(
        default=None,
        description="Transaction date in YYYY-MM-DD format (defaults to current date if not specified)."
    )
    split_details: Optional[FinanceSplitRecord] = Field(
        default=None,
        description="Roommate/peer bill split information if applicable."
    )
    query_period: Optional[Literal["today", "this_week", "this_month", "all_time", "custom"]] = Field(
        default="this_month",
        description="Timeframe for spending/budget queries."
    )
    query_category: Optional[str] = Field(
        default=None,
        description="Category filter for spending queries."
    )
    source_account: Optional[str] = Field(
        default=None,
        description="Source account for transfers or wires (e.g. 'ICICI Bank India')."
    )
    destination_account: Optional[str] = Field(
        default=None,
        description="Destination account for transfers or wires (e.g. 'Chase US Checking')."
    )
    fx_rate: Optional[float] = Field(
        default=None,
        description="Exchange rate (INR per USD) for remittance or currency calculation."
    )
    notes: Optional[str] = Field(
        default=None,
        description="Additional transaction notes, memo, or receipt breakdown."
    )


# --- Ocean vNext: Executive Runtime & Judgment Compounding Schemas ---

class OpportunityCRMStatus(str, Enum):
    """Lifecycle states for Opportunity CRM."""
    SLEEPING = "Sleeping"
    ACTIVE = "Active"
    BLOCKED = "Blocked"
    EXPIRING = "Expiring"
    WON = "Won"
    LOST = "Lost"


class OpportunityCRMEntry(BaseModel):
    """Venture Capitalist style Opportunity & Relationship CRM record."""
    id: Optional[str] = None
    person_or_org: str = Field(..., description="Name of the person, professor, lab, recruiter, or organization.")
    affiliation: Optional[str] = Field(default=None, description="Department, company, or institution (e.g. 'UMass CICS', 'Google').")
    potential_upside: str = Field(..., description="High-leverage strategic upside (e.g. 'Research RA in Systems', 'Tier-1 Rec Letter', 'Internship').")
    relationship_depth: Literal["Cold", "Warm", "Trusted", "Core Collaborator"] = Field(
        default="Warm",
        description="Depth and trust level of the relationship."
    )
    status: OpportunityCRMStatus = Field(
        default=OpportunityCRMStatus.ACTIVE,
        description="Current lifecycle state: Sleeping, Active, Blocked, Expiring, Won, Lost."
    )
    next_move: Optional[str] = Field(
        default=None,
        description="Lowest-friction, highest-leverage concrete next action to take."
    )
    mutual_interests: Optional[str] = Field(
        default=None,
        description="Shared research areas, technologies, or mutual value proposition."
    )
    introduced_by: Optional[str] = Field(
        default=None,
        description="Referrer or context of introduction."
    )
    last_touchpoint: Optional[str] = Field(
        default=None,
        description="ISO date or timestamp of last meaningful interaction."
    )
    linked_agenda_item_id: Optional[int] = Field(
        default=None,
        description="Index or ID of the Strategic Agenda item this opportunity advances."
    )
    notes: Optional[str] = Field(
        default=None,
        description="Additional context, meeting highlights, or key takeaways."
    )


class StrategicAgendaItem(BaseModel):
    """Active battle plan priority."""
    id: int = Field(..., description="Rank or priority index (1-5).")
    title: str = Field(..., description="Title of the battle priority.")
    description: Optional[str] = Field(default=None, description="Scope and success criteria.")
    target_horizon_months: int = Field(default=6, description="Target execution horizon in months.")
    is_active: bool = Field(default=True, description="Whether currently active in the battle plan.")


class CompoundingAsset(BaseModel):
    """Compounding leverage asset."""
    id: Optional[str] = None
    name: str = Field(..., description="Name of the asset (e.g. 'Ocean Core System', 'Faculty Network', 'Runway').")
    category: Literal["Technical", "Reputational", "Financial", "Biological", "Institutional"] = Field(
        ...,
        description="Asset category."
    )
    current_value_summary: str = Field(..., description="Summary of current strength or status.")
    trend: Literal["Compounding", "Stable", "At Risk", "Degrading"] = Field(
        default="Compounding",
        description="Current trajectory trend."
    )
    threats: Optional[str] = Field(default=None, description="Active risks or degradation vectors.")
    maintenance_action: Optional[str] = Field(default=None, description="Required maintenance or compounding action.")


class DecisionJournalEntry(BaseModel):
    """Structured record for compounding personal judgment and prediction calibration."""
    id: Optional[str] = None
    decision: str = Field(..., description="The core decision made (e.g. 'Joined Prof. Berger Lab').")
    strategic_agenda_item: Optional[str] = Field(
        default=None,
        description="Which Strategic Agenda item this decision serves."
    )
    reason: str = Field(..., description="Primary justification and rationale.")
    alternatives_rejected: List[str] = Field(
        default_factory=list,
        description="Key alternatives considered and why they were rejected."
    )
    underlying_assumptions: List[str] = Field(
        default_factory=list,
        description="Hypotheses or conditions upon which this decision is predicated."
    )
    prediction: str = Field(
        ...,
        description="Explicit testable forecast of outcome within review horizon."
    )
    confidence: Literal["HIGH", "MEDIUM", "LOW"] = Field(
        default="HIGH",
        description="Confidence level at the moment of decision."
    )
    created_at: Optional[str] = Field(default=None, description="ISO timestamp of decision.")
    review_date: Optional[str] = Field(
        default=None,
        description="Target date for post-mortem review (typically 3-6 months out)."
    )
    outcome_post_mortem: Optional[str] = Field(
        default=None,
        description="Actual outcome recorded during post-mortem calibration."
    )
    status: Literal["PENDING_REVIEW", "REVIEWED", "CANCELLED"] = Field(
        default="PENDING_REVIEW",
        description="Review status."
    )


class MemoryTriageLevel(str, Enum):
    """Memory & Reality Triage categorization."""
    DISCARD = "DISCARD"              # Ephemeral noise, no reality change
    WORKING_MEMORY = "WORKING_MEMORY" # Ephemeral task context (7-14d rolling)
    WORLD_MODEL = "WORLD_MODEL"       # Strategic/relational state change
    CONSTITUTION = "CONSTITUTION"     # Core invariant/identity update


class AmbientTriageAnalysis(BaseModel):
    """Single-pass Ambient Understanding & Ingestion schema."""
    triage_level: MemoryTriageLevel = Field(
        default=MemoryTriageLevel.WORKING_MEMORY,
        description="Triage destination based on reality change."
    )
    reality_changed: bool = Field(
        default=False,
        description="Whether this message introduces a meaningful change in real-world state."
    )
    extracted_crm: Optional[OpportunityCRMEntry] = Field(
        default=None,
        description="Extracted person, professor, recruiter, or high-upside opportunity if mentioned."
    )
    extracted_decision: Optional[DecisionJournalEntry] = Field(
        default=None,
        description="Extracted strategic decision, trade-off, or commitment if mentioned."
    )
    extracted_finance: Optional[FinanceActionAnalysis] = Field(
        default=None,
        description="Extracted financial expenditure, split, or income if mentioned."
    )
    extracted_task_title: Optional[str] = Field(
        default=None,
        description="Extracted concrete task or follow-up action if mentioned."
    )
    requires_interruption: bool = Field(
        default=False,
        description="True if an asymmetric bet or catastrophic regret risk requires urgent pre-drafted intervention."
    )
    intervention_rationale: Optional[str] = Field(
        default=None,
        description="Why an immediate high-conviction intervention is justified."
    )


class ConversationAnalysis(BaseModel):
    """Structured output schema for CONVERSATION module (meta-questions, explanations, clarifications, general QA)."""
    intent: Literal[
        "META_QUESTION",
        "EXPLANATION",
        "CLARIFICATION",
        "GENERAL_QA",
        "REFERENT_CONTINUATION",
    ] = Field(
        default="META_QUESTION",
        description="Type of conversational turn: META_QUESTION (asking why Ocean did something), EXPLANATION (asking to explain a concept/action), CLARIFICATION (user correcting a misunderstanding), GENERAL_QA (general conversation), or REFERENT_CONTINUATION (asking to respond/continue on previous topic)."
    )
    question_topic: Optional[str] = Field(
        default=None,
        description="What the user is asking about (e.g. pagination offset, why items 6-10 were returned, why a task was recommended, why an item is overdue, etc.)."
    )
    clarification_details: Optional[str] = Field(
        default=None,
        description="Additional details or corrected context provided by the user."
    )
    referent_target: Optional[str] = Field(
        default=None,
        description="Referenced previous message or item if resolving referents."
    )


class EvidenceAnalysis(BaseModel):
    """Structured output schema for EVIDENCE_ANALYSIS module (analyzing user-provided text, Reddit threads, papers, data)."""
    evidence_type: Literal[
        "RESEARCH",
        "REDDIT_OR_COMMUNITY",
        "PAPER",
        "RESUME",
        "CODE_OR_LOGS",
        "DATASET",
        "MEETING_NOTES",
        "GENERAL_TEXT",
    ] = Field(
        default="GENERAL_TEXT",
        description="Type of user-provided evidence."
    )
    key_entities_or_topics: List[str] = Field(
        default_factory=list,
        description="Key topics, entities, or concepts identified in evidence."
    )
    user_goal: Optional[str] = Field(
        default="Analyze, extract insights, and discuss implications",
        description="What the user asked to do with the evidence."
    )
    content: str = Field(
        default="",
        description="The raw evidence text to analyze."
    )


class ReferenceStorageAnalysis(BaseModel):
    """Structured output schema for REFERENCE_STORAGE module (long-term reference datasets, benchmarks, notes)."""
    title: str = Field(
        default="Reference Dataset",
        description="Descriptive title for the stored reference document or dataset."
    )
    category: Literal[
        "TRAJECTORY_DATASET",
        "EMPLOYMENT_DATA",
        "RESEARCH_REFERENCE",
        "SYSTEM_DESIGN",
        "IMMIGRATION_OR_POLICY",
        "FINANCIAL_ASSUMPTIONS",
        "GENERAL_REFERENCE",
    ] = Field(
        default="GENERAL_REFERENCE",
        description="Category of reference knowledge or dataset."
    )
    summary: str = Field(
        default="",
        description="Concise summary of the reference content."
    )
    content: str = Field(
        default="",
        description="The structured content, tables, or notes to persist."
    )
    tags: List[str] = Field(
        default_factory=list,
        description="Tags or keywords for retrieval."
    )


class WeeklyVelocityReport(BaseModel):
    """Structured output schema for Sunday Weekly Velocity & Momentum Digest."""
    velocity_score: int = Field(default=85, description="Momentum/velocity score out of 100.")
    verdict: str = Field(default="High Momentum", description="Punchy verdict phrase (e.g. High Momentum, Steady Execution, Rebalancing Needed).")
    headline: str = Field(default="", description="1-sentence executive summary headline.")
    tasks_completed_count: int = Field(default=0, description="Count of completed tasks.")
    tasks_pending_count: int = Field(default=0, description="Count of carryover/pending tasks.")
    completed_highlights: List[str] = Field(default_factory=list, description="Top milestones and tasks completed this week.")
    learning_progress: List[str] = Field(default_factory=list, description="Subjects studied, papers digested, and concepts mastered.")
    leetcode_summary: Optional[str] = Field(default=None, description="LeetCode problems and algorithmic patterns practiced.")
    bottlenecks: List[str] = Field(default_factory=list, description="Carryover tasks, blocked items, or areas needing attention.")
    next_week_priorities: List[str] = Field(default_factory=list, description="Top 3 high-leverage focus areas for the upcoming week.")
    full_digest_markdown: str = Field(default="", description="Full clean formatted text for WhatsApp/Telegram delivery.")
    notion_page_url: Optional[str] = Field(default=None, description="Link to created Notion Weekly Review page.")




