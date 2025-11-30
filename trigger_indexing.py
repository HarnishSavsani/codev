import asyncio
import os
from agents.root_agent.agent import RootAgent
# Mocking ADK infrastructure for standalone testing
# In a real ADK app, you'd use the ADK runtime.
# This script manually instantiates the agent and calls the method.

async def main():
    print("🚀 Triggering Codev Indexing...")
    
    # Check env vars
    if not os.getenv("GOOGLE_API_KEY"):
        print("❌ GOOGLE_API_KEY is missing in environment!")
        return

    # Mock payload
    payload = {
        "session_id": "test-session-123",
        "repo_url": "https://github.com/example/repo",
        "changed_files": ["main.py", "utils.py"],
        "file_contents": {
            "main.py": "def main():\n    print('Hello World')",
            "utils.py": "def helper():\n    return True"
        }
    }

    # Instantiate Root Agent
    # Note: In a real ADK run, the agent is managed by the app.
    # Here we are just testing the logic flow if possible.
    # However, RootAgent uses `transfer_to_agent` which relies on the ADK runtime.
    # Without a running ADK app, `transfer_to_agent` might fail or do nothing if not mocked.
    
    print("⚠️  Note: This script simulates the payload but 'transfer_to_agent' requires a running ADK app.")
    print("To properly test, you should run the agent app using `python agent.py` and send a message to it.")
    print("However, since we are in a dev environment, we can try to invoke the Indexer directly.")

    from agents.indexer_agent.agent import IndexerAgent
    indexer = IndexerAgent()
    
    print(f"📚 Indexing {len(payload['changed_files'])} files...")
    try:
        # We call the method directly. Note: @on_message decorators might wrap the function.
        # We need to call the underlying function or the wrapper.
        # Usually `indexer.index(payload)` works if it's an async method.
        result = await indexer.index(payload)
        print("✅ Indexing Result:", result)
    except Exception as e:
        print(f"❌ Error during indexing: {e}")

if __name__ == "__main__":
    asyncio.run(main())
