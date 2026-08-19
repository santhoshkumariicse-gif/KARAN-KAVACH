import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from core.reasoning.provider import OpenAIProvider, ReasoningContext
from core.reasoning.models import ReasoningDecision
from core.evidence.enums import Severity

@pytest.fixture
def mock_context():
    return ReasoningContext(
        finding={"classification": {"vulnerability_type": "sql_injection"}},
        evidence=[{"source": "SAST"}],
        relationships=[],
        metadata={}
    )

@pytest.mark.asyncio
async def test_openai_provider_missing_key():
    provider = OpenAIProvider(api_key=None)
    with pytest.raises(ValueError, match="OpenAI API key not configured"):
        await provider.generate_decision("prompt", ReasoningContext(finding={}, evidence=[], relationships=[], metadata={}))

@pytest.mark.asyncio
@patch("openai.AsyncOpenAI")
async def test_openai_provider_success(mock_openai_class, mock_context):
    mock_client = MagicMock()
    mock_openai_class.return_value = mock_client
    
    mock_response = MagicMock()
    expected_decision = ReasoningDecision(
        finding_id="test-id",
        vulnerability_type="sql_injection",
        hypothesis="Test hypothesis",
        root_cause="Test root cause",
        attack_surface="Test attack surface",
        confidence=0.9,
        severity_assessment=Severity.HIGH,
        supporting_evidence=["ev1"],
        validation_required=True,
        validation_strategy="SQLMAP",
        recommended_tools=["sqlmap"],
        reasoning_summary="Test summary"
    )
    mock_response.choices = [MagicMock(message=MagicMock(parsed=expected_decision))]
    
    mock_client.beta.chat.completions.parse = AsyncMock(return_value=mock_response)
    
    provider = OpenAIProvider(api_key="test-key")
    decision = await provider.generate_decision("system prompt", mock_context)
    
    assert decision == expected_decision
    mock_client.beta.chat.completions.parse.assert_called_once()
