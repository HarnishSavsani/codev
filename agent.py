# agent.py
from adk import AgentApp
from agents.root_agent.agent import RootAgent
from agents.indexer_agent.agent import IndexerAgent
from agents.static_agent.agent import StaticAgent
from agents.security_agent.agent import SecurityAgent
from agents.semantic_agent.agent import SemanticAgent
from agents.evaluator_agent.agent import EvaluatorAgent

def create_app():
    app = AgentApp("codev")

    # Register all agents
    app.register_agent(RootAgent)
    app.register_agent(IndexerAgent)
    app.register_agent(StaticAgent)
    app.register_agent(SecurityAgent)
    app.register_agent(SemanticAgent)
    app.register_agent(EvaluatorAgent)

    return app

APP = create_app()
