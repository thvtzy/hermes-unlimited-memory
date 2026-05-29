"""
Hermes Unlimited Memory — Initial Fact Populator

Run this to seed your memory database with initial facts.
Edit the FACTS list below with your own data.

Usage: python3 scripts/populate.py
"""
import asyncio, sys, os

# ─── CONFIGURE YOUR FACTS HERE ───────────────────────────────────────────
# Format: ("TYPE[target]: content", "scope-name")
# Types: C=constraint  D=decision  V=value  ?=unknown  ✓=done  ~=obsolete

FACTS = [
    # Replace these examples with your own data:

    # Example: Academic / Thesis
    # ("D[judul]: Your research title here", "thesis"),
    # ("C[pembimbing]: Dr. Advisor Name — pembimbing 1", "thesis"),
    # ("V[file]: D:/path/to/draft.pdf", "thesis"),
    # ("✓[bab1]: Bab 1 Pendahuluan — selesai", "thesis"),

    # Example: Software Project
    # ("D[db]: PostgreSQL with JSONB", "myapp"),
    # ("C[api-rate]: 100 req/min per endpoint", "myapp"),
    # ("✓[deploy]: v1.0 deployed", "myapp"),
]

# ─── DON'T EDIT BELOW ────────────────────────────────────────────────────

MCP_COMMAND = "C:/Users/ACER1/AppData/Roaming/Python/Python314/Scripts/hermes-memory.exe"

sys.path.insert(0, os.path.expanduser('~/AppData/Roaming/Python/Python314/site-packages'))
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def main():
    params = StdioServerParameters(command=MCP_COMMAND)
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            
            if not FACTS:
                print("⚠️  No facts configured. Edit FACTS list in populate.py first.")
                print("   See examples in the file for format reference.")
                return
            
            print(f"📝 Populating {len(FACTS)} facts...\n")
            
            for notation, scope in FACTS:
                r = await session.call_tool("memory_write", {
                    "content": notation,
                    "scope": scope
                })
                text = r.content[0].text
                status = "✅" if "stored" in text else "⏭️"
                print(f"  {status} {notation[:60]}...")

            # Show final status
            r = await session.call_tool("memory_status", {})
            print("\n" + "=" * 50)
            print("📊 FINAL MEMORY STATUS")
            print("=" * 50)
            for line in r.content[0].text.split('\n'):
                if 'MEMORY' in line and '%' in line:
                    print(f"  {line}")
            
            # Show count
            r = await session.call_tool("memory_export", {})
            count = len([l for l in r.content[0].text.split('\n') if l.strip()])
            print(f"  Total facts stored: {count}")

if __name__ == "__main__":
    asyncio.run(main())
