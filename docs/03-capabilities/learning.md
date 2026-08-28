# Capability: Learning & Technical Mastery

The Learning & Technical Mastery subsystem compiles grounded research syllabi with live link verification, tracks algorithmic problem-solving via LeetCode/NeetCode, and automatically reviews code pushed to GitHub.

---

## 1. Purpose

Learning complex engineering domains (e.g., Distributed Consensus, Memory Profiling, Mixture-of-Experts) is often undermined by two failure modes:
1. **Hallucinated Curricula**: Generic AI tutors generate reading lists with broken URLs, non-existent papers, or superficial summaries.
2. **Passive Practice**: Solving algorithm problems without structured code review, complexity analysis, or spaced repetition tracking.

Ocean solves this with verified curriculum compilation and an automated code review pipeline integrated with GitHub and LeetCode GraphQL APIs.

---

## 2. Philosophy

- **Optimizes For**:
  - Grounded study plans with 100% verified, live HTTP links (dead links filtered automatically).
  - Automated code review triggered by GitHub pushes via LeetHub.
  - Classification against canonical roadmaps (NeetCode 150/250).
  - Spaced repetition tracking and complexity analysis ($O(N)$ time/space verification).
- **Intentionally Does NOT Optimize For**:
  - Generic interactive chat tutoring (Ocean compiles the curriculum; the operator does the deep work).
  - Superficial summary generation of unread papers.

---

## 3. Responsibilities

### In-Scope
- Compiling structured multi-week study plans and syncing them into Notion's Subjects and Resources databases.
- Performing HTTP liveness checks on all syllabus URLs prior to presentation.
- Ingesting GitHub push webhooks from LeetHub repositories.
- Fetching problem difficulty, pattern categories, and official metadata from the LeetCode GraphQL API.
- Generating time/space complexity analysis and sending proactive WhatsApp review feedback with challenge questions.

### Out-of-Scope
- Writing solution code on behalf of the operator.
- Running live sandboxed code execution environments.

---

## 4. Mental Model

Think of this subsystem as a **Grounded Technical Curriculum Director and Code Reviewer**. You request a study topic, and it builds a structured syllabus with verified academic papers and documentation links. When you solve LeetCode problems, it reviews your code, checks your asymptotic efficiency, and logs your mastery status.

---

## 5. User Experience

- **Curriculum**: `"Build study plan for Mixture of Experts architecture"`
  $\rightarrow$ Compiles a 4-part syllabus with verified ArXiv links and creates resources in Notion.
- **On-Demand Problem Review**: `"Review LeetCode #206 Reverse Linked List"`
  $\rightarrow$ Returns complexity breakdown, common edge cases, and follow-up variation questions.
- **Automated Push Review**: Pushing a solution to GitHub automatically triggers a WhatsApp feedback message within 3 seconds.

---

## 6. Internal Flow

```mermaid
sequenceDiagram
    autonumber
    actor Dev as Operator (LeetHub)
    participant GH as GitHub Push Webhook
    participant Server as Ocean Server (app/main.py)
    participant Lrn as LeetCode Service
    participant LC as LeetCode GraphQL API
    participant WA as WhatsApp Client

    Dev->>GH: git push origin main (ReverseLinkedList.cpp)
    GH->>Server: POST /webhook/github
    Server->>Lrn: process_leethub_push(commit_data)
    Lrn->>LC: Query Problem #206 Details & Topic Tags
    LC-->>Lrn: Metadata (Linked List, Easy, NeetCode 150)
    Lrn->>Lrn: Analyze Complexity & Extract Follow-up
    Lrn->>WA: Send Review Digest to WhatsApp
    WA-->>Dev: "✅ LeetCode #206 Reviewed (O(N) Time, O(1) Space). Challenge: How would you solve this recursively?"
```

---

## 7. Subsystem Relationships

- **Capital Vector**: Problem solutions and completed study milestones increment $C_{\text{Technical}}$ and $C_{\text{Knowledge}}$.
- **Notion Sync**: Study modules sync to Subjects & Resources DB; solutions sync to LeetCode Log DB.
- **Event Bus**: Emits `LEETCODE_PRACTICED` events to update weekly practice streaks.

---

## 8. Data Model

### LeetCode Mastery Entry (Notion LeetCode Log DB)
| Field | Type | Purpose |
| :--- | :--- | :--- |
| `Problem Name` | Title | Problem title and number (e.g. `206. Reverse Linked List`) |
| `Difficulty` | Select | `Easy`, `Medium`, `Hard` |
| `Category` | Select | `Arrays & Hashing`, `Two Pointers`, `Trees`, `Graphs`, `DP` |
| `NeetCode List` | Multi-Select | `NeetCode 150`, `NeetCode 250`, `Blind 75` |
| `Time Complexity` | Text | Asymptotic time complexity ($O(N)$) |
| `Space Complexity`| Text | Auxiliary memory complexity ($O(1)$) |
| `Review Status` | Status | `Mastered`, `Needs Practice`, `Review Scheduled` |

---

## 9. Examples

### Good Example (Curriculum Request)
```
User: "Build study plan for Raft consensus algorithm"
Ocean: "📚 Compiled Grounded Study Plan: Raft Consensus Algorithm
1. Foundation: In Search of an Understandable Consensus Algorithm (Ongaro & Ousterhout) [Verified ArXiv Link]
2. Implementation: Students' Guide to Raft (Jon Gjengset / MIT 6.824) [Verified MIT Link]
3. Edge Cases: Log Compaction & Cluster Membership Changes [Verified Link]

Synced 3 resources to Notion Subjects DB."
```

---

## 10. Tradeoffs

- **Liveness Link Verification vs. Instant Response**: Checking HTTP `HEAD`/`GET` status codes for syllabus links adds ~800ms to curriculum compilation, but completely eliminates hallucinated 404 links.
- **Static Pattern Matching vs. Execution Testing**: Ocean performs static code analysis via Gemini rather than maintaining a heavy Docker sandbox, keeping server footprint at $0\text{ MB}$ extra RAM.

---

## 11. Future Evolution

- **Spaced Repetition Decay Engine**: Automatically querying problems solved 30 days ago and re-adding them to the daily task list when review intervals decay.
