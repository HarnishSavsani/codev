import os, requests, json

class GeminiLLM:
    def __init__(self):
        self.api_key = os.getenv("GOOGLE_API_KEY")
        if not self.api_key:
            raise ValueError("GOOGLE_API_KEY missing")

        self.model = os.getenv("GEMINI_MODEL", "gemini-2.0-flash-exp")
        self.url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent?key={self.api_key}"

    def ask(self, prompt):
        body = {"contents": [{"parts":[{"text": prompt}]}]}
        r = requests.post(self.url, json=body)
        if r.status_code != 200:
            return f"[Gemini Error] {r.text}"
        data = r.json()
        try:
            return data["candidates"][0]["content"]["parts"][0]["text"]
        except:
            return json.dumps(data, indent=2)
