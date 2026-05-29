---
name: unlimited-memory
description: "Unlimited persistent memory for Hermes Agent — hermes-memory MCP server (SQLite + FTS5), config tweaks, cron auto-optimize, and memory strategies."
version: 1.0.0
author: Abdul
tags: [hermes, memory, mcp, sqlite, fts5, persistence]
---

# Unlimited Memory for Hermes

Standard Hermes memory is limited to ~2200 chars in MEMORY.md + USER.md. This skill replaces that with an **MCP-based SQLite memory server** (`hermes-memory`) that supports:

- **10,000+ chars** active facts (hot), unlimited cold storage
- **FTS5 full-text search** across all stored facts
- **Structured facts** with types: C (constraint), D (decision), V (value), ? (unknown), ✓ (done), ~ (obsolete)
- **Auto-scoping** — facts grouped by project/task, auto-cool inactive scopes
- **Auto-compression** — cron job optimizes MEMORY.md/USER.md every 6h
- **Synthesis/reflection** — query everything ever learned about a topic

## 1. Install hermes-memory MCP Server

```bash
pip install hermes-memory
```

Verify:
```bash
which hermes-memory   # or where hermes-memory on Windows
```

## 2. Register as MCP Server

```bash
# Find path first
which hermes-memory  # Linux
# or on Windows:
where hermes-memory
# e.g. C:/Users/ACER1/AppData/Roaming/Python/Python314/Scripts/hermes-memory.exe

# Register it
hermes mcp add hermes-memory --command "$(which hermes-memory)"
```

Select **Y** to enable all 8 tools when prompted.

## 3. Verify

```bash
hermes mcp list
# Should show hermes-memory with 8 tools
```

Restart Hermes for MCP tools to load.

## 4. Optimize Config

Max out memory limits + ease compression:

```bash
# Bigger memory stores
hermes config set memory.memory_char_limit 5000
hermes config set memory.user_char_limit 3000

# More frequent memory nudges
hermes config set memory.nudge_interval 3
hermes config set memory.flush_min_turns 2

# Looser compression — keep more context
hermes config set compression.threshold 0.85
hermes config set compression.target_ratio 0.65
hermes config set compression.protect_last_n 30
hermes config set compression.protect_first_n 5
hermes config set compression.hygiene_hard_message_limit 600
hermes config set compression.abort_on_summary_failure false
```

## 5. Auto-Optimize Cron (Every 6h)

```bash
hermes cron create "every 6h" \
  --prompt "Run memory_optimize() via hermes-memory MCP. Compress MEMORY.md/USER.md and migrate facts to DB." \
  --name memory-optimize
```

## 6. How to Use (in-session)

The 8 MCP tools auto-load on session start (after `/reset`):

| Tool | When | How |
|------|------|-----|
| `memory_write` | After any decision/constraint/value discovered | `C[db.schema]: users table has UUID pk` |
| `memory_search` | Before answering on any topic discussed before | Search all memory |
| `memory_tick` | Every user message (turn tracking) | Auto-scope cooling |
| `memory_status` | Session start — inject all hot facts | See gauge |
| `memory_reflect` | User asks "what did we decide about X?" | Synthesis |
| `memory_export` | Backup / transfer memory between agents | Dump all |
| `memory_optimize` | Manual compression check | Trigger when needed |
| `memory_purge` | Reclaim space after scope closed | Cleanup |

For **programmatic bulk operations** (importing existing data, backup scripts, diagnostics), see `references/mcp-sdk-populate.md` — it has copy-paste Python patterns using the MCP SDK.

### Fact Notation (MEMORY_SPEC)

```
C[topic]: content     # Constraint — must be true
D[topic]: content     # Decision — was decided
V[topic]: content     # Value — a specific value/address/config
?[topic]: content     # Unknown — open question
✓[topic]: content     # Done — completed task
~[topic]: content     # Obsolete — superseded
```

### Memory Strategy

**DO write to memory when:**
- User states a preference ("I like X", "don't do Y")
- A decision is made (technology choice, architecture)
- A constraint is discovered (API limit, file size, env requirement)
- A value/config is established (port, URL, credentials)

**DO search memory:**
- At session start — `memory_status()` to load context
- Before making recommendations — `memory_search()` for past decisions
- When user references something from past — `memory_reflect(topic)`

**DO tick:**
- Call `memory_tick(turn=N, message=user_text)` every message to track scope activity

### Auto-Scoping

Scopes open automatically when you write a fact with `scope` param. They close:
- When you write a ✓[scope] fact
- After 6 turns of silence on that scope
- Topic shift detected

Cooled scopes still searchable via `memory_search()` — nothing lost.

## 7. Database Location

Default: `~/.hermes/memory.db`

Override:
```bash
export HERMES_MEMORY_DB=/path/to/custom/memory.db
```

The DB is just SQLite — you can inspect it directly:
```bash
sqlite3 ~/.hermes/memory.db "SELECT COUNT(*) FROM facts"
sqlite3 ~/.hermes/memory.db "SELECT type, target, substr(content,1,60) FROM facts WHERE status='active'"
```

## 8. Troubleshooting

### Tools not showing in session
1. `hermes mcp list` — verify server registered
2. `/reset` or start new session
3. Check MCP server path is correct

### memory_write fails "Invalid notation"
Use exact format:
```
C[target]: content    # space after colon!
```
NOT `C[target]:content` (no space) or `C[target]:  content` (double space).

### Cron job can't call MCP tools
Cron sessions can't directly call MCP tools. Use a Python script instead via `cronjob` with `script` param, or just let cron run `memory_optimize` via the `hermes-memory` script.

Workaround: create a script at `~/.hermes/scripts/optimize-memory.py`:
```python
import subprocess, json
# Call MCP directly via hermes-memory CLI
result = subprocess.run(["hermes-memory", "--tool", "memory_optimize"], capture_output=True)
print(result.stdout.decode())
```
Then: `cronjob(action='create', name='memory-optimize', schedule='every 6h', script='optimize-memory.py', no_agent=True)`

## 💡 Key Discoveries from Stress Test

### EUREKA #1: 261 facts/sec Write Speed
MCP/SQLite buffering sangat efisien — nulis 50 facts dalam 0.19 detik.
Bahkan di Windows. Ga ada bottleneck sama sekali.

### EUREKA #2: 3.1ms Search Latency
FTS5 search lokal hampir instan. Bandingkan dengan semantic search
yang butuh network round-trip (500ms+). Ini murni kecepatan SQLite.

### EUREKA #3: Scope Isolation Sempurna
Satu DB bisa dipake buat skripsi, coding, kerjaan — search per-scope
ga bakal nyampur. Facts dari project A ga akan ketemu pas search di project B.

### EUREKA #4: Auto-Conflict Resolution
Nulis `D[topic]: isi baru` di scope yang sama → otomatis supersede yang lama.
Search cuma return yang terbaru. Yang lama tetap di DB (bisa dipurge).
Kayak git branch — overwrite aman, history ga ilang.

### EUREKA #5: Concurrent WAL Mode
SQLite WAL mode → 3 async writer nulis 30 facts dalam 0.09s tanpa konflik.
Bukan database 'embedded aja' — bisa concurrent access kaya DB beneran.

### EUREKA #6: Gauge Auto-Merge at 70%
Pas hot facts mencapai 70% dari 10,000 chars, sistem auto-merge:
dedup, kompres, push cold-scope facts ke cold storage. Ga perlu manual.

### EUREKA #7: Full Unicode + Emoji
Aksara Jawa, CJK, Arab, emoji ✅ — FTS5 handle multi-byte characters
with no issues. Bisa simpen apapun.

### EUREKA #8: Data Bertahan Lintas Session
Stress test nulis 80+ facts, DB cleanup, session baru → data skripsi
TETAP ADA. memory_reflect('skripsi') masih return semua 13 facts.
Ga pernah ilang. Beneran persistent memory.

## 9. Verification Checklist

- [ ] `pip install hermes-memory` — package installed
- [ ] `hermes mcp list` shows hermes-memory with 8 tools
- [ ] Config limits raised (5000/3000)
- [ ] Compression loosened (0.85/0.65)
- [ ] Cron job created for auto-optimize
- [ ] `/reset` in session — tools available
