# agents/loop_agents/agent.py
# This is a template for LoopAgent usage (e.g. writer + critic)
# For this codelab, we are using a single semantic_agent with max_iterations,
# but here is how you would define a LoopAgent if needed.

from google.adk.agents import LoopAgent, Agent

# Example writer/critic sub-agents
writer = Agent(name="writer", instruction="Write code.")
critic = Agent(name="critic", instruction="Critique code.")

loop_agent = LoopAgent(
    name="loop_agent",
    description="Iterative refinement loop.",
    sub_agents=[writer, critic],
    max_iterations=3
)
