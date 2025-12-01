# agent.py
from dotenv import load_dotenv
load_dotenv()
import logging

# import modules to register their Agent objects on import
import agents.root_agent.agent as root_mod
import agents.gitlab_agent.agent as gitlab_mod
import agents.pipeline_agents.agent as pipeline_mod
import agents.indexer_agent.agent as index_mod
import agents.static_agent.agent as static_mod
import agents.security_agent.agent as security_mod
import agents.semantic_agent.agent as semantic_mod
import agents.evaluator_agent.agent as evaluator_mod
import agents.admin_agent.agent as admin_mod

# Configure logging
logging.basicConfig(level=logging.INFO)

# Define the root agent
root_agent = root_mod.AGENT

# Configure sub-agents hierarchy
# root_agent needs to know about gitlab, pipeline, semantic, evaluator, admin
root_agent.sub_agents = [
    gitlab_mod.AGENT,
    pipeline_mod.pipeline_agent,
    index_mod.AGENT,
    semantic_mod.AGENT,
    evaluator_mod.AGENT,
    admin_mod.AGENT,
]

# Configure pipeline sub-agents
pipeline_mod.pipeline_agent.sub_agents = [
    index_mod.AGENT,
    static_mod.AGENT,
    security_mod.AGENT
]

