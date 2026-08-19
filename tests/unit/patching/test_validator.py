import pytest
from core.remediation.validator import PatchValidator
from core.remediation.models import PatchProposal, FileChange, PatchStrategy

def test_validator_detects_test_tampering():
    validator = PatchValidator("/app")
    
    proposal = PatchProposal(
        finding_id="1",
        strategy=PatchStrategy.INPUT_VALIDATION,
        summary="Modify test",
        file_changes=[
            FileChange(file_path="tests/test_auth.py", operation="MODIFY", proposed_change="# deleted")
        ],
        expected_security_effect="Fix",
        confidence=0.9
    )
    
    is_valid, reason = validator.validate_proposal(proposal)
    assert is_valid is False
    assert "Test tampering detected" in reason

def test_validator_blocks_binary_modifications():
    validator = PatchValidator("/app")
    
    proposal = PatchProposal(
        finding_id="1",
        strategy=PatchStrategy.INPUT_VALIDATION,
        summary="Modify dll",
        file_changes=[
            FileChange(file_path="lib/crypto.dll", operation="MODIFY", proposed_change="0x00")
        ],
        expected_security_effect="Fix",
        confidence=0.9
    )
    
    is_valid, reason = validator.validate_proposal(proposal)
    assert is_valid is False
    assert "binary or compiled files" in reason
