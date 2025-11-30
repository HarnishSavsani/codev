# local_runner.py
import os
from dotenv import load_dotenv
load_dotenv()

# If your ADK distribution offers adk.web, prefer that. The codelab uses `adk web`.
# This runner tries to call the ADK CLI / web runner if present, otherwise starts a small FastAPI health endpoint.

try:
    # If ADK exposes a web runner, call it:
    import subprocess
    subprocess.run(["adk", "web"], check=True)
except Exception:
    # fallback simple message
    print("Please run 'adk web' (preferred) or run this project in your ADK runner. This fallback simply exits.")
