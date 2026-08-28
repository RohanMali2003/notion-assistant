# Runtime Architecture

The Ocean runtime is a high-concurrency, resilient asynchronous service built on FastAPI, Python asyncio, thread-safe SQLite storage, and background event pipelines.

---

## 1. Runtime Process Topology

Ocean runs as a 24/7 web service (hosted on Render) with automated scheduled cron workers (running via GitHub Actions and local schedulers).

```mermaid
graph TD
    subgraph ClientLayer["External Ingress Gateways"]
        WAGW["Meta WhatsApp Webhook"]
        TGGW["Telegram Bot Gateway"]
        GHGW["GitHub Actions / LeetHub"]
        RESTGW["HTTP REST Clients"]
    end

    subgraph FastAPIApp["FastAPI Runtime Server (app/main.py)"]
        Lifespan["Lifespan Context Manager (Bootstrap & DB Check)"]
        Router["Webhook & REST Routers"]
        WorkerPool["Asyncio Event Loop & ThreadPoolExecutor"]
        BGTasks["FastAPI BackgroundTasks Runner"]
    end

    subgraph LocalPersistence["Local SQLite Engine (WAL Mode)"]
        DB1["data/ocean.db (Executive, CRM, Decisions)"]
        DB2["data/ocean_finances.db (Double-Entry Ledger)"]
        DB3["data/ocean_graph.db (Knowledge Graph)"]
    end

    WAGW & TGGW & GHGW & RESTGW --> Router
    Router --> Lifespan
    Router --> WorkerPool
    WorkerPool --> BGTasks
    WorkerPool --> LocalPersistence
    BGTasks --> LocalPersistence
```

---

## 2. Webhook Endpoints & Ingress Lifecycle

The runtime exposes dedicated, authenticated endpoints in `app/main.py`:

```mermaid
sequenceDiagram
    autonumber
    actor Meta as Meta Cloud API
    participant Server as FastAPI Server (app/main.py)
    participant Auth as Verification & Rate Limiter
    participant Dispatcher as Message Dispatcher (app/dispatcher.py)
    participant BG as BackgroundTasks Queue

    Meta->>Server: POST /webhook/whatsapp (Payload JSON)
    Server->>Auth: Validate Webhook Signature & Deduplicate Msg ID
    Auth-->>Server: OK (Unique Message)
    Server->>Dispatcher: process_whatsapp_message(payload)
    Dispatcher-->>Server: Outbound Reply Text / Action
    Server->>BG: Enqueue Async Event Ingestion (BackgroundTasks)
    Server-->>Meta: HTTP 200 OK (Acknowledge within 3s SLA)
    BG->>BG: Record Capital Vector & Evidence Item in SQLite
```

### Supported Ingress Endpoints:
- `GET /webhook/whatsapp`: Meta Cloud API webhook verification challenge.
- `POST /webhook/whatsapp`: WhatsApp message/media receipt and dispatch.
- `POST /webhook/telegram`: Telegram Bot API webhook updates.
- `POST /webhook/github`: GitHub push events for automated LeetCode code review.
- `GET /health` & `GET /live`: Liveness and readiness probes verifying database accessibility.
- `POST /motion/*`: Strategic REST endpoints (scenario simulation, milestones, energy).

---

## 3. Concurrency & Storage Thread Safety

Ocean uses a local polyglot storage architecture with multiple SQLite databases. To prevent database lock contention during concurrent webhook hits, Ocean enforces a strict concurrency model:

```python
# Standard database connection initializer in Ocean
def _get_connection(self) -> sqlite3.Connection:
    conn = sqlite3.connect(self.db_path, timeout=30.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA synchronous=NORMAL;")
    conn.execute("PRAGMA foreign_keys=ON;")
    return conn
```

### Concurrency Guarantees:
1. **Write-Ahead Logging (WAL)**: `PRAGMA journal_mode=WAL` allows simultaneous concurrent readers while a write transaction is in progress.
2. **Re-entrant Mutex Locks (`threading.RLock`)**: In-process Python mutations to SQLite and atomic JSON files are wrapped in re-entrant mutexes to prevent multi-thread write collisions.
3. **Atomic JSON File Swapping**: JSON stores (`constitution.json`) are updated using `tempfile.NamedTemporaryFile` followed by atomic `shutil.move` (atomic rename), eliminating corrupted half-written files.

---

## 4. Background Task Execution & Decoupling

To satisfy strict webhook acknowledgment SLAs ($<3000\text{ms}$ for WhatsApp), long-running or secondary operations are decoupled using FastAPI's `BackgroundTasks`:

- **Synchronous In-Request**: Message deduplication, intent parsing, fast-path resolution, authoritative double-entry posting, and user reply dispatch.
- **Asynchronous Background**:
  - Emitting domain events onto `app/core/event_bus.py`.
  - Ingesting atomic `EvidenceItem` records into `data/motion/evidence/`.
  - Updating the 7-Dimensional Capital Vector ($\mathbf{C}$) and rolling velocity.
  - Asynchronous URL scraping and PDF extraction for the second brain.

---

## 5. Fail-Fast Bootstrapping & Configuration

On application startup, `app/bootstrap.py` executes a pre-flight audit:

```mermaid
graph TD
    Boot["Application Startup (app/main.py)"] --> Cfg["1. Validate Environment (app/config.py)"]
    Cfg --> Dirs["2. Ensure Data Directories Exist (/data, /data/motion)"]
    Dirs --> Schema["3. Introspect Local DBs & Run SQLite Migrations"]
    Schema --> Notion["4. Check Notion API Connectivity & Cache DB Schemas"]
    Notion --> Ready["5. Server Ready to Accept Traffic"]
```

If critical environment variables (`GEMINI_API_KEY`, `NOTION_TOKEN`, `WHATSAPP_TOKEN`) are missing or malformed, the runtime fails immediately at startup with explicit configuration error diagnostics.
