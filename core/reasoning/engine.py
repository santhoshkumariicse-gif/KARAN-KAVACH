import hashlib
import time
import uuid

import structlog

from core.evidence.enums import FindingStatus
from core.evidence.models import SecurityFinding
from core.evidence.relationships import EvidenceRelationship
from core.evidence.state_machine import FindingStateMachine
from core.reasoning.context_builder import ReasoningContextBuilder
from core.reasoning.models import ReasoningAudit, ReasoningDecision
from core.reasoning.provider import LLMProvider
from core.reasoning.validator import ReasoningDecisionValidator

logger = structlog.get_logger(__name__)


class ReasoningEngine:
    """Coordinates AI reasoning over security findings."""

    def __init__(self, provider: LLMProvider, prompt_path: str) -> None:
        self.provider = provider
        self.context_builder = ReasoningContextBuilder()
        self.validator = ReasoningDecisionValidator()
        self.prompt_version = "v1"
        self._load_prompt(prompt_path)
        self._cache: dict[str, ReasoningDecision] = {}

    def _load_prompt(self, path: str) -> None:
        try:
            with open(path, "r") as f:
                self.system_prompt = f.read()
        except FileNotFoundError:
            logger.warning("Prompt file not found, using default.", path=path)
            self.system_prompt = "Analyze the evidence. Output a structured ReasoningDecision JSON."

    def _generate_cache_key(self, finding: SecurityFinding, relationships: list[EvidenceRelationship]) -> str:
        """Deterministic cache key based on evidence state."""
        evidence_ids = sorted([ev.evidence_id for ev in finding.evidence])
        rel_ids = sorted([r.relationship_id for r in relationships])
        raw_key = f"{finding.identity.fingerprint}|{self.prompt_version}|{self.provider.provider_name}|{self.provider.model_version}|{evidence_ids}|{rel_ids}"
        return hashlib.sha256(raw_key.encode()).hexdigest()

    async def analyze(
        self,
        finding: SecurityFinding,
        relationships: list[EvidenceRelationship]
    ) -> tuple[ReasoningDecision | None, ReasoningAudit]:
        """Analyze a finding and produce a structured decision."""
        start_time = time.perf_counter()
        
        logger.info("REASONING_STARTED", finding_id=finding.identity.finding_id)
        
        cache_key = self._generate_cache_key(finding, relationships)
        if cache_key in self._cache:
            logger.info("REASONING_CACHE_HIT", finding_id=finding.identity.finding_id)
            decision = self._cache[cache_key]
            audit = self._create_audit(finding, decision, start_time, error=None)
            return decision, audit

        context = self.context_builder.build_context(finding, relationships)
        
        decision: ReasoningDecision | None = None
        error_msg: str | None = None
        
        try:
            decision = await self.provider.generate_decision(self.system_prompt, context)
            
            # Validate decision
            is_valid, validation_error = self.validator.validate(decision)
            if not is_valid:
                error_msg = f"Policy Validation Failed: {validation_error}"
                logger.error("REASONING_POLICY_REJECTED", finding_id=finding.identity.finding_id, reason=validation_error)
                decision = None
            else:
                # Update state machine to HYPOTHESIS_CREATED
                if finding.status in [FindingStatus.DISCOVERED, FindingStatus.TRIAGED]:
                    FindingStateMachine.transition_to(finding, FindingStatus.HYPOTHESIS_CREATED)
                    
                self._cache[cache_key] = decision
                logger.info("REASONING_COMPLETED", finding_id=finding.identity.finding_id, confidence=decision.confidence)
                
        except Exception as e:
            error_msg = str(e)
            logger.exception("REASONING_FAILED", finding_id=finding.identity.finding_id, error=error_msg)

        audit = self._create_audit(finding, decision, start_time, error_msg)
        return decision, audit

    def _create_audit(
        self,
        finding: SecurityFinding,
        decision: ReasoningDecision | None,
        start_time: float,
        error: str | None
    ) -> ReasoningAudit:
        duration = time.perf_counter() - start_time
        return ReasoningAudit(
            reasoning_id=decision.decision_id if decision else f"failed-{uuid.uuid4()}",
            finding_id=finding.identity.finding_id,
            model_provider=self.provider.provider_name,
            model_version=self.provider.model_version,
            prompt_version=self.prompt_version,
            input_evidence_ids=[ev.evidence_id for ev in finding.evidence],
            decision=decision,
            error=error,
            duration_seconds=duration,
        )
