# User Guide: Using WhatsApp

WhatsApp is Ocean's primary ambient interface, providing sub-second mobile capture, multimodal vision analysis, and proactive high-conviction alerts.

---

## 1. Interaction Paradigm

You interact with Ocean on WhatsApp exactly like messaging an executive Chief of Staff. You do not need to memorize rigid syntax or command prefixes; Ocean understands natural language, voice notes, photos, and quick keywords.

```
┌─────────────────────────────────────────────────────────────┐
│                    WhatsApp Conversation                    │
├─────────────────────────────────────────────────────────────┤
│ Operator: "Spent $32 at Trader Joe's on groceries"          │
│ Ocean:    "✅ Recorded $32.00 at Trader Joe's (🥗 Groceries)│
│            Account: Chase Checking. Runway: 141 days."      │
│                                                             │
│ Operator: [Photo of restaurant bill]                        │
│ Ocean:    "📸 Receipt Processed: Blue Wall ($18.50)         │
│            Split 2 ways with Rehan? Reply 'yes' or '1/2'."   │
└─────────────────────────────────────────────────────────────┘
```

---

## 2. Fast-Path Shortcuts (0ms Latency)

For instantaneous responses, use these exact keywords:

| Keyword | Function | Response Time |
| :--- | :--- | :--- |
| `today` | Lists all pending tasks for today with priority tags | $<5\text{ms}$ |
| `undo` / `revert` | Reverts the last state mutation (task, expense, append) | $<5\text{ms}$ |
| `capital` | Displays current 7-Capital Vector reserves and weekly delta | $<5\text{ms}$ |
| `agenda` | Displays active top 5 battle priorities | $<5\text{ms}$ |
| `portfolio` | Shows target vs. actual portfolio allocation and drift alerts | $<5\text{ms}$ |
| `constitution` | Displays the Tier 1 Strategic Constitution and decision rules | $<5\text{ms}$ |

---

## 3. Multimodal Photo Ingress

- **Receipt Photos**: Send a clear photo of any physical receipt. Ocean's Gemini Vision pipeline extracts the merchant, total amount, line items, and date, computing a 64-bit `dHash` to prevent accidental duplicate logging.
- **Whiteboard & Diagram Photos**: Send photos of architecture diagrams, math derivations, or meeting whiteboards. Ocean extracts core concepts and logs them into Notion and the Knowledge Graph.

---

## 4. The Meta 24-Hour Policy & Utility Templates

Meta Cloud API enforces a strict policy: free-form outbound messages can only be sent within 24 hours of your last message.

### How Ocean Manages This Policy:
1. **Within 24 Hours**: All proactive briefings, LeetCode reviews, and alerts are delivered as direct, rich Markdown messages.
2. **Outside 24 Hours**: Ocean automatically falls back to an approved **Meta Utility Template** (e.g., *"Ocean Executive Alert: High-priority briefing available. Tap to view."*).
3. **Restoring the Window**: Replying to any template instantly opens a fresh 24-hour free-form communication window.
