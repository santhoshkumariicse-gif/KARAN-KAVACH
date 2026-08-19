from enum import Enum
from pydantic import BaseModel
from typing import Dict

class AgentRole(str, Enum):
    DISCOVERY = "DISCOVERY"
    ANALYSIS = "ANALYSIS"
    CORRELATION = "CORRELATION"
    ROOT_CAUSE = "ROOT_CAUSE"
    RISK = "RISK"
    REMEDIATION = "REMEDIATION"
    VALIDATION = "VALIDATION"
    ASSURANCE = "ASSURANCE"

class Agent(BaseModel):
    agent_id: str
    role: AgentRole
    version: str = "1.0.0"
    allowed_tools: list[str]
    model: str = "local-llama-3"

class AgentRegistry:
    def __init__(self) -> None:
        self._agents: Dict[str, Agent] = {}
        self._register_defaults()
        
    def _register_defaults(self) -> None:
        self.register(Agent(agent_id="agt_discover_01", role=AgentRole.DISCOVERY, allowed_tools=["SAST", "SCA"]))
        self.register(Agent(agent_id="agt_analyze_01", role=AgentRole.ANALYSIS, allowed_tools=["CODE_READ"]))
        self.register(Agent(agent_id="agt_risk_01", role=AgentRole.RISK, allowed_tools=["CVSS_CALC"]))
        self.register(Agent(agent_id="agt_patch_01", role=AgentRole.REMEDIATION, allowed_tools=["ISOLATED_WORKTREE"]))

    def register(self, agent: Agent) -> None:
        self._agents[agent.role] = agent

    def get_agent(self, role: AgentRole) -> Agent | None:
        return self._agents.get(role)

class InvestigationPlanner:
    """Plans tool execution dynamically based on evidence gaps."""
    
    @staticmethod
    def plan_next_tool(current_tools_run: list[str]) -> str | None:
        # If SAST found something but we lack dynamic proof, run Sandbox
        if "SAST" in current_tools_run and "SANDBOX" not in current_tools_run:
            return "SANDBOX"
        
        # If Sandbox ran, check dependencies
        if "SANDBOX" in current_tools_run and "SCA" not in current_tools_run:
            return "SCA"
            
        return None # No further execution required
