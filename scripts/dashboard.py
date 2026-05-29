"""
Hermes Unlimited Memory — Interactive Dashboard

Browse, search, and manage your memory database from the terminal.

Usage: python3 scripts/dashboard.py
"""
import asyncio, sys, os, textwrap

MCP_COMMAND = "C:/Users/ACER1/AppData/Roaming/Python/Python314/Scripts/hermes-memory.exe"
sys.path.insert(0, os.path.expanduser('~/AppData/Roaming/Python/Python314/site-packages'))
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def show_status():
    params = StdioServerParameters(command=MCP_COMMAND)
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            
            print("╔══════════════════════════════════════╗")
            print("║    🧠 HERMES MEMORY DASHBOARD        ║")
            print("╚══════════════════════════════════════╝")
            
            # Status
            r = await session.call_tool("memory_status", {})
            text = r.content[0].text
            
            for line in text.split('\n'):
                if 'MEMORY' in line and '%' in line:
                    print(f"\n📊 {line.strip()}")
            
            # Scope info
            import sqlite3
            db = os.path.expanduser('~/.hermes/memory.db')
            conn = sqlite3.connect(db)
            conn.row_factory = sqlite3.Row
            
            scopes = conn.execute("SELECT label, status FROM scopes ORDER BY status, label").fetchall()
            print(f"\n📌 Scopes ({len(scopes)}):")
            for s in scopes:
                cnt = conn.execute("""
                    SELECT COUNT(*) as c FROM facts 
                    WHERE scope_id = (SELECT id FROM scopes WHERE label=?)
                """, (s['label'],)).fetchone()
                badge = "🟢" if s['status'] == 'active' else "🔴"
                print(f"   {badge} {s['label']} ({cnt['c']} facts) [{s['status']}]")
            
            # Export summary
            r = await session.call_tool("memory_export", {})
            facts = [l for l in r.content[0].text.split('\n') if l.strip()]
            print(f"\n📄 Total facts: {len(facts)}")
            
            # Breakdown by type
            types = {"C": 0, "D": 0, "V": 0, "?": 0, "✓": 0, "~": 0}
            for f in facts:
                for t in types:
                    if f.startswith(t):
                        types[t] += 1
                        break
            
            print("\n📊 By type:")
            for t, c in types.items():
                labels = {"C": "Constraint", "D": "Decision", "V": "Value", "?": "Unknown", "✓": "Done", "~": "Obsolete"}
                if c > 0:
                    bar = "█" * min(c, 30)
                    print(f"   {t} {labels[t]:12s} {bar} {c}")
            
            # DB file size
            size = os.path.getsize(db)
            print(f"\n💾 Database: {os.path.expanduser('~/.hermes/memory.db')} ({size/1024:.1f} KB)")
            
            conn.close()
            
            # Search option
            print("\n" + "─" * 40)
            q = input("🔍 Search memory (or Enter to exit): ").strip()
            if q:
                r = await session.call_tool("memory_search", {"query": q, "limit": 10})
                text = r.content[0].text
                if "no results" in text:
                    print("   No results found.")
                else:
                    print(f"\n   Results for '{q}':")
                    for line in text.split('\n'):
                        if line.strip():
                            print(f"   {line}")

if __name__ == "__main__":
    asyncio.run(show_status())
