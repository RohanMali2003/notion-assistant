# User Guide: Operator Cookbook

Quick reference patterns and battle-tested prompts for operating Ocean.

---

## 1. Tasks & Operations

| Goal | Prompt Pattern | Example |
| :--- | :--- | :--- |
| **Instant Today View** | `today` | `today` |
| **Create Priority Task** | `Add [priority] task: [Title] due [Date] #[Tag]` | `Add high priority task: Submit CICS application due Friday #Schoolwork` |
| **Mark Task Done** | `Mark [Task Name] done` | `Mark CS 677 Lab 2 done` |
| **Batch Due-Date Shift** | `Postpone all [Tag] tasks by [N] days` | `Postpone all UMass Admin tasks by 3 days` |
| **Batch Priority Set** | `Set all [Tag/Query] tasks to [Priority]` | `Set all Leetcode tasks to High priority` |
| **Undo Last Mutation** | `undo` or `revert` | `undo` |

---

## 2. Finances & Runway

| Goal | Prompt Pattern | Example |
| :--- | :--- | :--- |
| **Log Expense** | `spent $[Amount] at [Merchant] on [Category] using [Account]` | `spent $45 at Stop & Shop on groceries using Chase` |
| **Split Bill** | `[Meal/Item] was $[Total] with [Names], I paid with [Card]` | `dinner was $90 with Rehan and Alex, I paid with Discover` |
| **Clear Receivable** | `[Name] paid me back $[Amount]` | `Rehan paid me back $30` |
| **Transfer Funds** | `transferred $[Amount] from [Account A] to [Account B]` | `transferred $500 from Chase to Forex card` |
| **Query Runway** | `Explain my runway` / `How many days of runway do I have?` | `How many days of runway do I have?` |
| **Merchant Analytics** | `How much did I spend at [Merchant] this [Period]?` | `How much did I spend at Costco this year?` |

---

## 3. Strategy & Executive Council

| Goal | Prompt Pattern | Example |
| :--- | :--- | :--- |
| **Convene Council** | `council [Dilemma / Trade-off Proposal]` | `council Should I accept the 20h/wk lab assistantship?` |
| **Run Pre-Mortem** | `pre-mortem [Project / Initiative]` | `pre-mortem MSCS Thesis Project` |
| **Inspect Portfolio** | `portfolio` | `portfolio` |
| **Inspect Capital Vector**| `capital` | `capital` |
| **Inspect Agenda** | `agenda` | `agenda` |
| **Inspect Constitution**| `constitution` | `constitution` |
| **Network Radar** | `Who should I meet?` / `Who should I follow up with?` | `Who should I follow up with?` |

---

## 4. Learning & Second Brain

| Goal | Prompt Pattern | Example |
| :--- | :--- | :--- |
| **Compile Syllabus** | `Build study plan for [Topic]` | `Build study plan for Mixture of Experts architecture` |
| **Review LeetCode** | `Review LeetCode #[Number] [Title]` | `Review LeetCode #206 Reverse Linked List` |
| **Summarize URL** | `[Paste URL]` (e.g. ArXiv / GitHub / Substack) | `https://arxiv.org/abs/2309.00001` |
| **Deep Notion Search** | `Search my second brain for [Keyword / Concept]` | `Search my second brain for memory profiler notes` |
| **Deep Block QA** | `What's in [Page Title]?` | `What's in that Year 1 Budget page?` |

---

## 5. Memory & Governance

| Goal | Prompt Pattern | Example |
| :--- | :--- | :--- |
| **Inspect Memory** | `What do you remember about [Topic / Entity]?` | `What do you remember about UMass CICS?` |
| **Update Entity State** | `Update memory: [New Fact / Situation]` | `Update memory: I started my MSCS at UMass` |
| **Forget Obsolete Info**| `Forget [Topic / Concept]` | `Forget grad school application notes` |
