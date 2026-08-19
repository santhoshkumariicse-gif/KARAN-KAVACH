from core.discovery.corpus.manager import CorpusManager
from core.discovery.mutation.strategies import MutationEngine
from core.discovery.triage.analyzer import CrashTriageAnalyzer

class FuzzingBudget:
    max_executions: int = 1000
    timeout_seconds: int = 60

class FuzzingEngine:
    """Orchestrates coverage-guided AI fuzzing loops."""
    
    def __init__(self):
        self.corpus = CorpusManager()
        self.triage = CrashTriageAnalyzer()
        self.mutator = MutationEngine()
        self.executions = 0
        
    def execute_cycle(self, budget: FuzzingBudget):
        """Simulates a fuzzing cycle adhering to strict budgets."""
        while self.executions < budget.max_executions:
            # 1. Select input
            # 2. Mutate
            # 3. Execute
            # 4. Triage Crash
            self.executions += 1
            
        # 5. Minimize corpus to save space for next run
        self.corpus.minimize_corpus()
