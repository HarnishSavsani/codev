# 🧠 Codev — Multi-Agent AI Code Reviewer Powered by Gemini

**Codev** is a **multi-agent AI system** built with the **Agent Development Kit (ADK)** and **Gemini**, designed to automate and enhance code review workflows for GitLab merge requests.

This system uses a team of collaborative agents — each with a clear role — working together to produce **smart, friendly, emoji-powered code reviews**.

---

## 🌟 Key Features

### 🤖 Multi-Agent Distributed Architecture

Codev is made of six specialized agents:

- **Root Agent 🧭** — Coordinates whole review workflow
- **Indexer Agent 📚** — Embeds code into vector DB & KG
- **Static Agent 🔍** — Performs linting & static checks
- **Security Agent 🔐** — Finds secrets & vulnerabilities
- **Semantic Agent 🧠** — Uses Gemini to create review + patches
- **Evaluator Agent 🧪** — Validates patch quality

Each agent receives:

- **name**
- **title**
- **description**
- **instruction**
- **emoji**
  making the system human-friendly & transparent.

---

## ✨ Powered by Gemini (API Key Only)

Codev uses **Gemini Pro** via simple HTTPS API calls — **no Vertex**, **no service account**, **no GCP project**.

Just provide:

```
GOOGLE_API_KEY=your_api_key
```

---

## 🧵 A2A Communication (Agents Talking to Each Other)

Agents collaborate using ADK's `transfer_to_agent()` system:

```
indexer_agent  → root_agent
static_agent   → root_agent
security_agent → root_agent
semantic_agent → evaluator_agent
```

This creates rich multi-agent traces inside ADK Web.

---

## 🧩 Vector DB + KG (Simple but Effective)

- Qdrant stores embeddings of code chunks
- Neo4j stores file relationships
- Semantic agent retrieves from both before generating reviews

---

## 🎨 Emoji-Rich Output

Reviews are friendly and easy to read:

```
🎯 Summary
⚠️ Issues
🔐 Security Risks
🛠️ Suggestions
🩹 Proposed Patch
🔍 Final Verdict
```
