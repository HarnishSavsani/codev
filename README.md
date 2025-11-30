# 🤖 Codev - AI-Powered Code Review Agent

> A sophisticated multi-agent system built with Google ADK for automated, intelligent code review workflows

[![ADK](https://img.shields.io/badge/Google-ADK-blue)](https://github.com/google/adk)
[![Gemini](https://img.shields.io/badge/Gemini-2.0-orange)](https://ai.google.dev/)
[![Python](https://img.shields.io/badge/Python-3.12+-green)](https://www.python.org/)

## 🌟 Features

- **🔄 Multi-Agent Architecture**: Coordinated agents working in parallel for comprehensive code analysis
- **🎯 Static Analysis**: Automated detection of code smells and potential issues
- **🔒 Security Scanning**: Identify hardcoded secrets and security vulnerabilities
- **📊 Semantic Review**: AI-powered contextual code review with actionable suggestions
- **🗄️ Vector Search**: Qdrant-based semantic code search and indexing
- **🕸️ Knowledge Graph**: Neo4j integration for code relationship mapping
- **⚡ Parallel Execution**: Pipeline agents run indexing, static, and security checks concurrently
- **✅ Automated Evaluation**: Intelligent patch application and test validation

## 🏗️ Architecture

```
┌─────────────┐
│ Root Agent  │  Coordinates the entire review workflow
└──────┬──────┘
       │
       ├──► Pipeline Agent (Parallel Execution)
       │     ├──► Indexer Agent    (Vector DB + Knowledge Graph)
       │     ├──► Static Agent     (Code Quality Checks)
       │     └──► Security Agent   (Secret Detection)
       │
       ├──► Semantic Agent          (AI-Powered Review)
       │
       └──► Evaluator Agent         (Patch Testing & Validation)
```

## 🚀 Quick Start

### Prerequisites

- Python 3.12+
- UV package manager
- Google Gemini API key
- Qdrant instance (optional)
- Neo4j instance (optional)

### Installation

1. **Clone the repository**

   ```bash
   git clone <your-repo-url>
   cd codev
   ```

2. **Set up environment**

   ```bash
   # Install UV if not already installed
   curl -LsSf https://astral.sh/uv/install.sh | sh

   # Create virtual environment and install dependencies
   uv sync
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. **Configure environment variables**

   ```bash
   cp .env.sample .env
   # Edit .env with your API keys and configuration
   ```

4. **Launch the ADK Web UI**

   ```bash
   adk web .
   ```

5. **Access the UI**
   Open your browser to http://127.0.0.1:8000

## 📋 Configuration

Edit `.env` to configure:

```env
# Required
GOOGLE_API_KEY=your_gemini_api_key_here

# Optional - Vector Database
QDRANT_URL=your_qdrant_url
QDRANT_API_KEY=your_qdrant_key

# Optional - Knowledge Graph
NEO4J_URI=your_neo4j_uri
NEO4J_USER=neo4j
NEO4J_PASSWORD=your_password
```

## 🎯 Usage

### Basic Review Workflow

1. Start a new session in the ADK Web UI
2. Provide:

   - Repository URL
   - Merge Request ID
   - Changed files list
   - File contents

3. The system will:
   - Initialize a review session
   - Run parallel analysis (indexing, static, security)
   - Generate semantic review with AI
   - Evaluate patches and provide verdict

### Agent Roles

| Agent               | Purpose                                    |
| ------------------- | ------------------------------------------ |
| **Root Agent**      | Orchestrates the review workflow           |
| **Pipeline Agent**  | Manages parallel execution of sub-agents   |
| **Indexer Agent**   | Indexes code in Qdrant vector DB and Neo4j |
| **Static Agent**    | Detects code quality issues                |
| **Security Agent**  | Scans for security vulnerabilities         |
| **Semantic Agent**  | Generates AI-powered code reviews          |
| **Evaluator Agent** | Tests patches and determines acceptance    |
| **Admin Agent**     | Debugging and state inspection             |

## 🛠️ Development

### Project Structure

```
codev/
├── agents/
│   ├── agent.py              # Agent registry
│   ├── root_agent/           # Root coordinator
│   ├── pipeline_agents/      # Parallel execution
│   ├── indexer_agent/        # Code indexing
│   ├── static_agent/         # Static analysis
│   ├── security_agent/       # Security scanning
│   ├── semantic_agent/       # AI review generation
│   ├── evaluator_agent/      # Patch evaluation
│   └── admin_agent/          # Admin utilities
├── tools/
│   ├── append_tools.py       # State manipulation
│   ├── gemini_tool.py        # Gemini API wrapper
│   ├── qdrant_tool.py        # Vector DB operations
│   └── neo4j_tool.py         # Knowledge graph ops
├── utils/
│   ├── aiignore.py           # File filtering
│   └── state.py              # State management
├── .env.sample               # Environment template
├── pyproject.toml            # Project config
└── requirements.txt          # Dependencies
```

### Adding New Agents

1. Create agent directory in `agents/`
2. Implement agent logic with ADK patterns
3. Register in `agents/agent.py`
4. Configure sub-agents if needed

## 🔧 Technical Stack

- **ADK (Agent Development Kit)**: Multi-agent orchestration
- **Gemini 2.0**: AI-powered analysis
- **Qdrant**: Vector similarity search
- **Neo4j**: Code relationship graph
- **SentenceTransformers**: Embedding generation
- **Python 3.12+**: Core runtime

## 📊 Performance

- **Parallel Processing**: Multiple agents run concurrently
- **Streaming Responses**: Real-time AI generation
- **Efficient Indexing**: Optimized vector storage
- **Scalable Architecture**: Handles large codebases

## 🤝 Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- Google ADK team for the agent framework
- Gemini API for AI capabilities
- Qdrant for vector search
- Neo4j for knowledge graphs

## 📞 Support

For issues, questions, or contributions:

- Open an issue on GitHub
- Check the documentation
- Review existing issues

---

**Built with ❤️ using Google ADK and Gemini 2.0**
