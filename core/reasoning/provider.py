import json
from typing import Protocol, runtime_checkable

from core.evidence.enums import Severity
from core.reasoning.models import ReasoningContext, ReasoningDecision


@runtime_checkable
class LLMProvider(Protocol):
    """Abstract interface for LLM providers."""
    
    @property
    def provider_name(self) -> str:
        ...

    @property
    def model_version(self) -> str:
        ...

    async def generate_decision(
        self,
        system_prompt: str,
        context: ReasoningContext,
    ) -> ReasoningDecision:
        """Generate a structured decision from the LLM."""
        ...


class MockLLMProvider(LLMProvider):
    """Deterministic mock provider for testing and environments without an API key."""
    
    @property
    def provider_name(self) -> str:
        return "mock"

    @property
    def model_version(self) -> str:
        return "mock-v1"

    async def generate_decision(
        self,
        system_prompt: str,
        context: ReasoningContext,
    ) -> ReasoningDecision:
        finding_id = context.finding.get("identity", {}).get("finding_id", "unknown")
        vuln_type = context.finding.get("classification", {}).get("vulnerability_type", "unknown")
        
        # Determine recommended tool based on vulnerability type for the mock
        recommended_tool = "DAST"
        if "secret" in vuln_type.lower() or "leak" in vuln_type.lower():
            recommended_tool = "SECRET"
        elif "sql" in vuln_type.lower() or "xss" in vuln_type.lower():
            recommended_tool = "DAST"
        elif "dependency" in vuln_type.lower():
            recommended_tool = "DEPENDENCY"
            
        return ReasoningDecision(
            finding_id=finding_id,
            vulnerability_type=vuln_type,
            hypothesis=f"Mock hypothesis for {vuln_type}",
            root_cause="Mock root cause",
            attack_surface="Mock attack surface",
            confidence=0.85,
            severity_assessment=Severity.HIGH,
            supporting_evidence=[e.get("evidence_id", "id") for e in context.evidence],
            validation_required=True,
            validation_strategy="LOCAL_HTTP_TEST",
            recommended_tools=[recommended_tool],
            reasoning_summary="This is a deterministic mock reasoning decision."
        )


class OpenAIProvider(LLMProvider):
    """Placeholder for OpenAI provider implementation."""
    
    def __init__(self, api_key: str | None = None, model: str = "gpt-4-turbo") -> None:
        self.api_key = api_key
        self.model = model
        
    @property
    def provider_name(self) -> str:
        return "openai"

    @property
    def model_version(self) -> str:
        return self.model

    async def generate_decision(
        self,
        system_prompt: str,
        context: ReasoningContext,
    ) -> ReasoningDecision:
        if not self.api_key:
            raise ValueError("OpenAI API key not configured")
        
        try:
            from openai import AsyncOpenAI
        except ImportError:
            raise RuntimeError("The 'openai' python package is not installed.")

        client = AsyncOpenAI(api_key=self.api_key)
        
        # Convert context to json
        context_json = context.model_dump_json()
        
        response = await client.beta.chat.completions.parse(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"Analyze the following security finding context:\n\n{context_json}"}
            ],
            response_format=ReasoningDecision,
        )
        
        decision = response.choices[0].message.parsed
        if not decision:
            raise ValueError("LLM failed to return a parsed ReasoningDecision")
            
        return decision
