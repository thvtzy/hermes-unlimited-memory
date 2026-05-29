
<p align="center">
  <img src="https://img.shields.io/badge/hermes--memory-v0.3.0-8A2BE2" alt="version">
  <img src="https://img.shields.io/badge/license-MIT-green" alt="license">
  <img src="https://img.shields.io/badge/SQLite-FTS5-blue" alt="sqlite">
  <img src="https://img.shields.io/badge/status-production-ready-success" alt="status">
</p>

<h1 align="center">🧠 Hermes Unlimited Memory</h1>
<p align="center">
  <b>Bypass the 2,200 character limit. Give your AI agent true persistent memory — unlimited, searchable, self-maintaining.</b>
</p>
<br>

> **TL;DR:** Hermes' built-in memory is capped at ~2,200 chars. This repo replaces it with an MCP server backed by SQLite + FTS5 — 10,000+ chars hot storage, unlimited cold, full-text search, auto-scoping, and conflict resolution.

```
┌──────────────────────────────────────────────────┐
│                   YOUR SESSION                    │
│                                                    │
│  "what did we decide about the database?"          │
│           │                                        │
│           ▼                                        │
│  ┌─────────────────┐    ┌──────────────────────┐  │
│  │   Hermes Agent   │───▶│   hermes-memory MCP  │  │
│  │                  │    │    (SQLite + FTS5)   │  │
│  │ memory_status()  │◀───│                      │  │
│  │ memory_search()  │    │  ✅ Auto-inject      │  │
│  │ memory_reflect() │    │  ✅ FTS5 search      │  │
│  │ memory_write()   │    │  ✅ Scope isolation  │  │
│  └─────────────────┘    │  ✅ Conflict resolve  │  │
│                          │  ✅ Auto-maintain    │  │
│                          └──────────────────────┘  │
└──────────────────────────────────────────────────┘
```

---

## ✨ Features

| Feature | Built-in Memory | Unlimited Memory |
|---------|----------------|------------------|
| **Capacity** | 2,200 chars | 10,000+ hot / ∞ cold |
| **Search** | Linear scan | FTS5 full-text (3ms) |
| **Structure** | Free text | Typed: C/D/V/?/✓/~ |
| **Scoping** | ❌ | ✅ Auto-scope & cool |
| **Conflict Resolution** | ❌ | ✅ Auto-supersede |
| **Speed** | — | **261 facts/sec** writes |
| **Concurrency** | — | WAL mode, 3+ parallel |
| **Auto-maintenance** | ❌ | ✅ Cron + gauge merge |
| **Unicode** | ✅ | ✅ (CJK, Arabic, emoji) |

---

## 🚀 Quick Install

```bash
# 1. Install the package
pip install hermes-memory

# 2. Register as MCP server
hermes mcp add hermes-memory --command "$(which hermes-memory)"

# 3. Enable all 8 tools (type Y when prompted)

# 4. Optimize config
hermes config set memory.memory_char_limit 5000
hermes config set memory.user_char_limit 3000
hermes config set compression.threshold 0.85
hermes config set compression.target_ratio 0.65

# 5. Auto-optimize every 6 hours
hermes cron create "every 6h" \
  --prompt "Run memory_optimize() via hermes-memory MCP. Compress MEMORY.md/USER.md and migrate facts to DB." \
  --name memory-optimize

# 6. Restart Hermes
/reset
```

---

## 📝 Memory Notation (MEMORY_SPEC)

```
C[topic]: content     # Constraint — something that must be true
D[topic]: content     # Decision — a choice that was made
V[topic]: content     # Value — config, address, port, setting
?[topic]: content     # Unknown — open question / needs investigation
✓[topic]: content     # Done — completed task
~[topic]: content     # Obsolete — superseded by newer info
```

### Examples

```
D[db]: PostgreSQL with JSONB — decided over MySQL
C[api-rate]: Max 100 req/min per endpoint
V[server]: api.example.com:3005
?[auth]: Should we use JWT or session cookies?
✓[deploy]: v1.0 deployed to production
```

---

## 🛠️ Available Tools

| Tool | Purpose | When to Call |
|------|---------|-------------|
| `memory_status()` | View all hot facts + gauge % + active scopes | **Session start** (auto-inject) |
| `memory_write()` | Store a new fact | After any decision/constraint |
| `memory_search()` | FTS5 full-text search | Before answering on past topics |
| `memory_tick()` | Advance turn counter, auto-cool scopes | Every user message |
| `memory_reflect()` | Synthesize all facts about a topic | "What did we decide about X?" |
| `memory_export()` | Dump all facts as plain text | Backup / transfer |
| `memory_optimize()` | Compress MEMORY.md + migrate facts | On demand (or cron) |
| `memory_purge()` | Delete superseded/archived facts | After scope closure |

---

## 💡 8 Discoveries from Stress Testing

### EUREKA #1: 261 facts/sec Write Speed
Writing 50 facts takes 0.19 seconds. MCP buffering + SQLite batch inserts are incredibly efficient, even on Windows.

### EUREKA #2: 3.1ms Search Latency
FTS5 local search is essentially instant. Unlike semantic search (500ms+ network round-trip), this is pure CPU-local SQLite speed.

### EUREKA #3: Perfect Scope Isolation
One database can hold skripsi notes, coding decisions, and work configs. Searching within a scope never leaks into another — facts from project A never appear in project B's results.

### EUREKA #4: Auto-Conflict Resolution
Writing `D[topic]: new content` in the same scope automatically supersedes the old version. Search only returns the latest. The old fact stays in the DB (purgeable later). Like git branches — overwrite is safe, history isn't lost.

### EUREKA #5: Concurrent WAL Mode
3 async writers store 30 facts in 0.09 seconds with zero conflicts. SQLite's Write-Ahead Logging makes this a real concurrent database, not just "embedded".

### EUREKA #6: Gauge Auto-Merge at 70%
When hot facts reach 70% of the 10,000 char limit, the system automatically kicks in: deduplicate, compress abbreviations, push cold-scope facts to cold storage. No manual intervention needed.

### EUREKA #7: Full Unicode & Emoji
Javanese script, CJK, Arabic, emoji ✅ — FTS5 handles multi-byte characters perfectly. Store anything.

### EUREKA #8: Cross-Session Persistence
After stress-testing with 80+ facts, cleanup, and a fresh session — skripsi data was *still there*. `memory_reflect('skripsi')` returned all 13 facts unchanged. **Truly persistent memory.**

---

## 🎯 Use Cases

### Academic: Skripsi / Thesis
```python
memory_write("D[judul]: Drynaria quercifolia bioprospecting")
memory_write("C[dosen]: Dr. H. Supomo, M.Si — pembimbing 1")
memory_write("V[file]: D:/skripsi/bab5/draft.pdf")
memory_search("flavonoid")     # → semua tentang fitokimia
memory_reflect("metodologi")   # → sintesis metode
```

### Software Development
```python
memory_write("D[db]: PostgreSQL with JSONB")
memory_write("C[api-rate]: 100 req/min")
memory_write("✓[deploy]: v1 live at api.example.com")
memory_search("rate limit")    # → langsung ketemu
```

### Research & Knowledge Base
```python
memory_write("V[paper]: arxiv.org/abs/2401.12345")
memory_write("D[findings]: GRPO > PPO for math reasoning")
memory_reflect("RLHF")         # → sintesis semua tentang RLHF
```

---

## 📂 Repository Structure

```
hermes-unlimited-memory/
├── README.md                  # This file
├── SKILL.md                   # Portable Hermes skill (skill_manage ready)
├── config/
│   └── config.yaml            # Optimized config template
├── scripts/
│   ├── populate.py            # Seed your memory with initial facts
│   ├── backup.sh              # Cron-ready memory DB backup
│   ├── stress_test.py         # Run the full stress test suite
│   └── dashboard.py           # Interactive memory browser
└── .gitignore
```

---

## 🔬 Run Your Own Stress Test

```bash
cd scripts/
python3 stress_test.py
```

Expected output: **20+ PASS / 3 FAIL** (the 3 failures are expected behavior — see SKILL.md for details).

---

## 🗄️ Database Details

| Property | Value |
|----------|-------|
| **Engine** | SQLite 3 + WAL mode |
| **Search** | FTS5 full-text |
| **Location** | `~/.hermes/memory.db` |
| **Override** | `export HERMES_MEMORY_DB=/path/to/db` |
| **Hot limit** | 10,000 chars active facts |
| **Cold limit** | Unlimited |
| **Max fact** | 400 chars per fact (truncated if longer) |
| **Size** | ~136 KB for 13 facts |

Inspect directly:
```bash
sqlite3 ~/.hermes/memory.db "SELECT COUNT(*), status FROM facts GROUP BY status"
sqlite3 ~/.hermes/memory.db "SELECT type, target, substr(content,1,60) FROM facts LIMIT 10"
```

---

## 🤝 Contributing

PRs welcome! Areas of interest:
- Semantic search fallback (when FTS5 returns 0 results)
- Multi-DB federation (one DB per project)
- Web UI for browsing memory
- langchain/llamaindex integration

---

<p align="center">
  Made with 🧠 by <a href="https://github.com/thvtzy">Abdul</a><br>
  Built for <a href="https://hermes-agent.nousresearch.com">Hermes Agent</a>
</p>
