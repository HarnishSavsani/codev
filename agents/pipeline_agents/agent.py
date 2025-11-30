# agents/pipeline_agents/agent.py
from google.adk.agents import Agent, ParallelAgent
from google.adk.tools import transfer_to_agent
from utils.state import emit_event

# We don't need wrappers if we just want to run them.
# But ParallelAgent needs sub_agents.
# In agents/agent.py we set pipeline_agent.sub_agents = [indexer, static, security].
# So we just need to define pipeline_agent here.

pipeline_agent = ParallelAgent(
    name="pipeline_agents",
    description="Runs indexer, static, and security in parallel for a MR.",
    # sub_agents are set in agents/agent.py
)
