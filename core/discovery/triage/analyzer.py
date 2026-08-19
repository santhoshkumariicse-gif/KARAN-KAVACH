from pydantic import BaseModel
import hashlib

class CrashReport(BaseModel):
    crash_id: str
    input_hash: str
    stack_signature: str
    severity: str = "UNKNOWN"
    reproducible: bool = False

class CrashTriageAnalyzer:
    """Analyzes, deduplicates, and triages fuzzing crashes."""
    
    def __init__(self):
        self._crashes: dict[str, CrashReport] = {}
        
    def _generate_signature(self, raw_stack_trace: str) -> str:
        # Simplistic stack trace signature generation for deduplication
        lines = [line.strip() for line in raw_stack_trace.split('\n') if "File" in line]
        return hashlib.md5("".join(lines).encode()).hexdigest()
        
    def triage_crash(self, input_hash: str, raw_stack_trace: str) -> CrashReport | None:
        sig = self._generate_signature(raw_stack_trace)
        if sig in self._crashes:
            # Duplicate crash, skip
            return None
            
        report = CrashReport(
            crash_id=f"crash-{sig[:8]}",
            input_hash=input_hash,
            stack_signature=sig,
        )
        self._crashes[sig] = report
        return report
