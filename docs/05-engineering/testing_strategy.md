# Engineering: Testing Strategy

Ocean's test suite enforces system invariants, double-entry mathematical parity, schema extraction accuracy, and runtime resilience across 350+ automated tests.

---

## 1. Testing Philosophy

In a personal operating system that manages finances, strategic decisions, and career milestones, bugs do not merely cause UI glitches; they cause **data loss and strategic drift**.

Ocean's testing strategy prioritizes **Invariant Verification**:
- Every double-entry transaction must satisfy $\sum \text{Dr} = \sum \text{Cr}$.
- No autonomous routine may mutate the Strategic Constitution without formal human ratification.
- Memory triage must strictly purge working memory after the 14-day TTL.
- Fast-path regex queries must resolve in $<5\text{ms}$ with zero LLM invocations.

```mermaid
graph TD
    Suite["Ocean Test Suite (350+ Tests)"] --> T1["1. Invariant Tests (Constitution & Capital)"]
    Suite --> T2["2. Mathematical Tests (Ledger & Forecast)"]
    Suite --> T3["3. Deliberation Tests (Chief of Staff & Council)"]
    Suite --> T4["4. Schema & Parser Tests (Gemini Extraction)"]
    Suite --> T5["5. Integration Tests (FastAPI Webhooks & Matcher)"]
```

---

## 2. Test Suite Organization

| Test Module | Coverage Area | Primary Invariants Verified |
| :--- | :--- | :--- |
| `tests/test_constitution.py` | Tier 1 Constitution Engine | Immutable mission, formal ratification ceremonies, append-only audit log |
| `tests/test_capital.py` | 7-Dimensional Capital Accounting | Capital delta vector computation ($\Delta \mathbf{C}$), velocity tracking |
| `tests/test_portfolio.py` | Tier 2 Strategic Portfolio | Target vs actual allocation, drift alerting, alignment score ($0–100\%$) |
| `tests/test_executive_staff.py`| Chief of Staff & 4 Advisory Minds | Multi-mind council synthesis, pre-mortems, Decision Journal schemas |
| `tests/test_finance_service.py`| Finances 2.0 Double-Entry Ledger | Debit/Credit balance parity, zero stored balances, discrete runway simulation |
| `tests/test_motion.py` | Motion Strategic Mentorship | Trajectory modeling, energy monitor, critical path DAG calculation |

---

## 3. Mocking & Isolation Strategy

- **Notion API Mocking**: `unittest.mock` and `pytest-mock` intercept `app/notion_client.py` calls to verify block payloads without making external network requests.
- **Gemini Structured Output Harness**: Fixtures return deterministic JSON strings matching Pydantic models, allowing rapid testing of Stage 1 & 2 parsers.
- **In-Memory SQLite Fixtures**: Tests create isolated temporary SQLite databases (`:memory:` or temporary disk files) that are torn down after every test run.

---

## 4. Executing the Test Suite

```bash
# Run complete test suite with verbose output
pytest -v

# Run financial double-entry ledger tests
pytest tests/test_finance_service.py -v

# Run strategic constitution & executive council tests
pytest tests/test_constitution.py tests/test_executive_staff.py -v
```
