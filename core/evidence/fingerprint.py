import hashlib

from core.evidence.models import SecurityFinding


def generate_finding_fingerprint(finding: SecurityFinding) -> str:
    """
    Generate a deterministic fingerprint for a finding.
    
    This fingerprint is used for deduplication across different scans.
    It considers stable attributes only (no timestamps or random IDs).
    """
    
    components = [
        str(finding.classification.vulnerability_type),
        str(finding.location.repository or ""),
        str(finding.location.file or ""),
        str(finding.location.line or ""),
        str(finding.location.function or ""),
    ]
    
    raw_str = "|".join(components)
    return hashlib.sha256(raw_str.encode("utf-8")).hexdigest()
