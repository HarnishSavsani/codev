# tools/gemini_tool.py
import os, requests, json, logging
logger = logging.getLogger("gemini_tool")
logger.setLevel(os.getenv("CODEV_LOG_LEVEL", "INFO"))

class GeminiTool:
    def __init__(self):
        self.api_key = os.getenv("GOOGLE_API_KEY")
        if not self.api_key:
            logger.warning("GOOGLE_API_KEY not set — Gemini disabled (stub).")
        self.endpoint = f"https://generativelanguage.googleapis.com/v1/models/gemini-pro:generateContent?key={self.api_key}"

    def generate(self, prompt: str, max_output_tokens: int = 800, temperature: float = 0.2):
        if not self.api_key:
            # fallback stub for local dev
            return ("[Gemini stub] " + prompt[:512], {"stub": True})
        body = {
            "instances": [{"content": [{"text": prompt}]}],
            "parameters": {"temperature": temperature, "maxOutputTokens": max_output_tokens}
        }
        resp = requests.post(self.endpoint, json=body, timeout=30)
        if resp.status_code != 200:
            logger.error("Gemini generate failed: %s", resp.text)
            return (f"[Gemini error] {resp.status_code}", {"error": resp.text})
        data = resp.json()
        # Try to extract candidate text
        try:
            text = data["candidates"][0]["content"][0]["text"]
        except Exception:
            text = json.dumps(data, indent=2)
        return text, data
