from pydantic import BaseModel

class MissionMetrics(BaseModel):
    true_positives: int = 0
    false_positives: int = 0
    false_negatives: int = 0
    
    validation_success_rate: float = 0.0
    patch_success_rate: float = 0.0
    proof_success_rate: float = 0.0
    
    median_time_to_proof: float = 0.0
    resource_cpu_utilization: float = 0.0

class MetricsCalculator:
    """Calculates accuracy, precision, and efficiency across mission events."""
    
    @staticmethod
    def calculate_precision(tp: int, fp: int) -> float:
        if tp + fp == 0:
            return 0.0
        return tp / (tp + fp)

    @staticmethod
    def calculate_recall(tp: int, fn: int) -> float:
        if tp + fn == 0:
            return 0.0
        return tp / (tp + fn)

    @staticmethod
    def calculate_f1(precision: float, recall: float) -> float:
        if precision + recall == 0:
            return 0.0
        return 2 * (precision * recall) / (precision + recall)
        
    @staticmethod
    def calculate_efficiency_score(metrics: MissionMetrics) -> float:
        """Resource consumed per successfully verified remediation."""
        if metrics.proof_success_rate == 0:
            return float('inf')
        return metrics.resource_cpu_utilization / metrics.proof_success_rate
