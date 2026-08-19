from pydantic import BaseModel
from typing import List

class PatchCandidate(BaseModel):
    patch_id: str
    diff_content: str
    lines_added: int
    lines_removed: int
    files_changed: int
    
class PatchSynthesizer:
    """Generates and ranks patch candidates based on the minimal diff principle."""
    
    def synthesize(self, finding_id: str, root_cause: str) -> List[PatchCandidate]:
        # Synthesize multiple candidates
        candidates = [
            PatchCandidate(patch_id="patch-1", diff_content="...", lines_added=5, lines_removed=2, files_changed=1),
            PatchCandidate(patch_id="patch-2", diff_content="...", lines_added=50, lines_removed=10, files_changed=3)
        ]
        return self._rank_candidates(candidates)
        
    def _rank_candidates(self, candidates: List[PatchCandidate]) -> List[PatchCandidate]:
        """Prefer minimal diff (fewer files and lines changed)."""
        return sorted(candidates, key=lambda c: (c.files_changed, c.lines_added + c.lines_removed))
