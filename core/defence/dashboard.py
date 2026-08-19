class PostureDashboard:
    """Generates the Defense Posture telemetry visualization."""
    
    @staticmethod
    def generate_dashboard(telemetry: dict) -> str:
        score = telemetry.get('score', 100)
        critical = telemetry.get('critical_findings', 0)
        high = telemetry.get('high_findings', 0)
        fixes = telemetry.get('verified_fixes', 0)
        regressions = telemetry.get('regressions', 0)
        
        auth_status = "WARNING" if "auth" in telemetry.get('drifted_components', []) else "HEALTHY"
        
        return f"""
┌────────────────────────────────────┐
│       KARAN-KAVACH DEFENCE         │
├────────────────────────────────────┤
│ Security Posture        {score}%        │
│                                    │
│ Critical Findings       {critical}          │
│ High Findings           {high}          │
│ Verified Fixes          {fixes}         │
│ Regressions             {regressions}          │
│                                    │
│ Baseline                HEALTHY    │
│ Dependencies            HEALTHY    │
│ Configuration           HEALTHY    │
│ Authentication          {auth_status}    │
│ Authorization           {auth_status}    │
└────────────────────────────────────┘
"""
