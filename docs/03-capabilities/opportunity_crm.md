# Capability: Opportunity CRM

The Opportunity CRM is a venture-capital style relationship and deal pipeline designed to compound high-leverage professional, academic, and technical relationships.

---

## 1. Purpose

High-leverage careers are built on compounding networks of high-trust relationships with professors, researchers, technical founders, and peers. Traditional contact apps are passive address books: they store phone numbers and email addresses without tracking context, strategic upside, or next actions.

The Ocean Opportunity CRM treats relationships as **active strategic assets**. It tracks lifecycle states, enforces touchpoint cadences, and ensures every key contact has an immediate, concrete next move.

---

## 2. Philosophy

- **Optimizes For**:
  - Asymmetric upside tracking (e.g., *“Research RA in Systems Lab”*, *“Tier-1 Recommendation Letter”*).
  - Explicit lifecycle states (`Sleeping`, `Active`, `Blocked`, `Expiring`, `Won`, `Lost`).
  - Enforced "Lead Domino" next actions.
  - Touchpoint recency and decay detection.
- **Intentionally Does NOT Optimize For**:
  - Mass marketing, CRM spam, or cold automated email blasts.
  - Accumulating thousands of superficial LinkedIn contacts.

---

## 3. Responsibilities

### In-Scope
- Managing the `opportunity_crm` table in `data/ocean.db`.
- Extracting contact updates, potential upside, and next moves from ambient user messages.
- Flagging contacts entering the `Expiring` lifecycle state ($>45\text{ days}$ without touchpoints).
- Linking key contacts to specific items in the [Strategic Agenda](file:///c:/Users/rohan/Projects/notion-assistant/docs/03-capabilities/strategic_agenda.md).

### Out-of-Scope
- Sending automated outbound emails on the operator's behalf without confirmation.
- Syncing full address books or phone contacts.

---

## 4. Mental Model

Think of this subsystem as a **Venture Capital Deal Pipeline for Your Career**. Each entry is not just a person, but an active opportunity pipeline with an expected value, a relationship depth (`Cold`, `Warm`, `Trusted`, `Core Collaborator`), and an immediate next move.

```
┌─────────────────────────────────────────────────────────────┐
│                    Opportunity Pipeline                     │
├─────────────┬─────────────┬─────────────┬───────────────────┤
│  Sleeping   │   Active    │  Expiring   │     Won / Lost    │
│ (On Radar)  │ (In Motion) │ (>45d Idle) │ (Outcome Reached) │
└─────────────┴─────────────┴─────────────┴───────────────────┘
```

---

## 5. User Experience

- **Ambient Capture**:
  ```
  User: "Grabbed coffee with Dr. Alex Thorne from Google Brain. He is interested in our memory profiling benchmarks and offered to introduce me to the MLSys team."
  Ocean: "🔍 Opportunity CRM Updated: Dr. Alex Thorne (Google Brain)
  - Potential Upside: MLSys Team Introduction / Research Feedback
  - Relationship Depth: Warm
  - Status: Active

  🎯 Recommended Next Move:
  Send a clean 2-page PDF of your benchmark results by Wednesday with a note of thanks."
  ```
- **Network Radar Query**:
  ```
  User: "Who should I follow up with?"
  Ocean: "🤝 High-Leverage Contacts to Engage:
  1. Dr. Alex Thorne (Google Brain) [Active] — Next: Send benchmark PDF
  2. Prof. Emery Berger (UMass CICS) [Active] — Next: Send Mesh takeaway"
  ```

---

## 6. Internal Flow

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant Dispatcher as Ambient Triage
    participant Exec as Executive Runtime
    participant DB as SQLite (opportunity_crm)

    User->>Dispatcher: "Met with Sarah from Jane Street; discussed C++ low-latency roles"
    Dispatcher->>Exec: Extract OpportunityCRMEntry
    Exec->>DB: Fuzzy match 'Sarah (Jane Street)' -> Insert or Update
    Exec->>DB: Set status = 'Active', last_touchpoint = TODAY
    Exec->>DB: Link to Strategic Agenda #1 (Career Optionality)
    Exec-->>User: "Updated CRM for Sarah (Jane Street). Next move: Send GitHub link."
```

---

## 7. Subsystem Relationships

- **Strategic Agenda**: Opportunities are linked to specific Agenda items to measure strategic alignment.
- **Decision Journal**: Major commitments involving contacts (e.g., agreeing to join a lab) are journaled with predictions.
- **Executive Review**: The Sunday Executive Review audits contacts in `Expiring` status to prevent relationship atrophy.

---

## 8. Data Model (`opportunity_crm`)

```mermaid
classDiagram
    class OpportunityCRMEntry {
        +String id PK
        +String person_or_org
        +String affiliation
        +String potential_upside
        +RelationshipDepth relationship_depth
        +OpportunityCRMStatus status
        +String next_move
        +String mutual_interests
        +String introduced_by
        +ISOString last_touchpoint
        +Integer linked_agenda_item_id
        +String notes
        +ISOString created_at
        +ISOString updated_at
    }
    class OpportunityCRMStatus {
        <<enumeration>>
        Sleeping
        Active
        Blocked
        Expiring
        Won
        Lost
    }
    class RelationshipDepth {
        <<enumeration>>
        Cold
        Warm
        Trusted
        Core Collaborator
    }
    OpportunityCRMEntry --> OpportunityCRMStatus
    OpportunityCRMEntry --> RelationshipDepth
```

---

## 9. Examples

### Good Example (Moving from Expiring to Won)
```
User: "Followed up with Prof. Berger and he officially approved my RA position for the Distributed Systems Lab."
Ocean: "🏆 Opportunity CRM Milestone: Prof. Emery Berger
- Status Transition: Active -> WON
- Outcome: Secured Systems Lab RA Position
- Next Step: Journal this strategic decision ('Accept Berger Lab RA') in the Decision Journal."
```

---

## 10. Tradeoffs

- **Structured Deal Tracking vs. Free-form Notes**: Requires extracting specific upside and next-move fields, but prevents high-value contacts from being lost in unstructured meeting notes.

---

## 11. Future Evolution

- **Calendar Integration**: Automatically updating `last_touchpoint` timestamps by parsing calendar events with recognized CRM contact names.
