import hashlib
from typing import Dict, List
from pydantic import BaseModel

class CorpusEntry(BaseModel):
    input_id: str
    source: str
    data_format: str
    raw_data: bytes
    coverage_score: float = 0.0
    interestingness: float = 0.0
    crash_status: bool = False
    
    @property
    def hash(self) -> str:
        return hashlib.sha256(self.raw_data).hexdigest()

class CorpusManager:
    """Manages the fuzzing corpus, ensuring deduplication and minimization."""
    def __init__(self):
        self.corpus: Dict[str, CorpusEntry] = {}
        
    def add_input(self, entry: CorpusEntry) -> bool:
        """Add input if it represents a new hash."""
        h = entry.hash
        if h not in self.corpus:
            self.corpus[h] = entry
            return True
        return False
        
    def minimize_corpus(self) -> List[CorpusEntry]:
        """Discards redundant inputs that do not add coverage."""
        # Sort by coverage and keep top highly-interesting ones
        sorted_entries = sorted(self.corpus.values(), key=lambda x: x.coverage_score, reverse=True)
        # Keep top 10% or ones that caused crashes
        minimized = [e for e in sorted_entries if e.crash_status or e.coverage_score > 0.5]
        self.corpus = {e.hash: e for e in minimized}
        return minimized
